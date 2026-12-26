import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, spring,
  staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {T, accent, mix, setTheme, type Brand} from './theme';


export type Word = {t: number; e: number; w: string; s: number};
type Motion = {kind: string; n?: number; every?: number; value?: number; suf?: string};
export type Scene = {say: string; image?: string; image_position?: string; video?: string; credit?: string; dim?: boolean;
  value?: number; suf?: string; icons?: [string, string][]; icon_times?: number[]; motion?: Motion; at?: number; end?: boolean};
export type Timeline = {scenes: Scene[]; tim: number[]; words: Word[]; brand: Brand};

const D = '"Barlow Condensed", sans-serif';
const XF = 18; // crossfade frames between scenes (plain dissolve, calm)
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const smooth = (frame: number, fps: number, d = 200) => spring({frame, fps, config: {damping: d, mass: 0.9, stiffness: 90}});

const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    const faces = [
      new FontFace('Barlow Condensed', `url(${staticFile('BarlowCondensed-800-latin.woff2')})`, {weight: '800'}),
      new FontFace('Barlow Condensed', `url(${staticFile('BarlowCondensed-800-latin-ext.woff2')})`, {weight: '800', unicodeRange: 'U+0100-024F'}),
      new FontFace('Inter', `url(${staticFile('Inter-500-latin.woff2')})`, {weight: '500'}),
    ];
    Promise.all(faces.map((f) => f.load())).then((l) => { l.forEach((f) => document.fonts.add(f)); continueRender(h); });
  }, [h]);
};

// organic camera drift (handheld feel), same for every layer, scaled per depth
const useDrift = (amp: number, seed = 'cam') => {
  const f = useCurrentFrame();
  return {x: noise2D(seed + 'x', f / 90, 0) * amp, y: noise2D(seed + 'y', 0, f / 90) * amp, r: noise2D(seed + 'r', f / 120, 1) * amp * 0.02};
};

// ---------- atmosphere ----------
const Vignette: React.FC = () => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,.75) 100%)'}} />
);

const LightLeak: React.FC<{seed: string; strength?: number}> = ({seed, strength = 0.5}) => {
  const f = useCurrentFrame();
  const x = 50 + noise2D(seed, f / 260, 0) * 30, y = 30 + noise2D(seed + 'y', 0, f / 300) * 15;
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: strength,
    background: `radial-gradient(circle at ${x}% ${y}%, ${accent(0.5)} 0%, ${accent(0.12)} 28%, rgba(0,0,0,0) 55%)`}} />;
};

const Bokeh: React.FC<{n?: number}> = ({n = 18}) => {
  const f = useCurrentFrame();
  return (<AbsoluteFill style={{mixBlendMode: 'screen'}}>{Array.from({length: n}).map((_, i) => {
    const depth = 0.3 + random(`d${i}`) * 0.7, size = 30 + depth * 140;
    const x = (random(`x${i}`) * 1300 - 110 + f * (0.15 + depth * 0.35) * (random(`v${i}`) > 0.5 ? 1 : -1)) % 1300;
    const y = random(`y${i}`) * 1920 - f * depth * 0.3;
    return <div key={i} style={{position: 'absolute', left: x, top: ((y % 1920) + 1920) % 1920, width: size, height: size, borderRadius: '50%',
      background: `radial-gradient(circle, ${accent(0.35 * depth)} 0%, ${accent(0)} 70%)`}} />;
  })}</AbsoluteFill>);
};

// ---------- 2.5D photo: blurred backdrop + sharp plate with depth parallax ----------
const DepthPhoto: React.FC<{src: string; pos?: string; dur: number; dim: number; dir: number}> = ({src, pos = 'center', dur, dim, dir}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, dur], [0, 1], clamp);
  const cam = useDrift(6, src);
  const push = interpolate(p, [0, 1], [1.05, 1.13], {easing: Easing.inOut(Easing.sin)});
  const pan = interpolate(p, [0, 1], [-14, 14]) * dir;
  const common: React.CSSProperties = {position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos};
  return (
    <AbsoluteFill>
      {/* far layer: soft, moves less */}
      <Img src={staticFile(`blur-${src}`)} style={{...common, transform: `translate(${pan * 0.4 + cam.x * 0.4}px, ${cam.y * 0.4}px) scale(${push + 0.25})`}} />
      {/* near layer: sharp, feathered, moves more -> parallax */}
      <Img src={staticFile(src)} style={{...common, transform: `translate(${pan + cam.x}px, ${cam.y}px) scale(${push})`,
        WebkitMaskImage: 'radial-gradient(ellipse 75% 60% at 50% 42%, #000 55%, transparent 100%)'}} />
      <AbsoluteFill style={{background: `rgba(11,11,12,${dim})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,11,12,.6) 0%, rgba(11,11,12,0) 22%, rgba(11,11,12,0) 55%, rgba(11,11,12,.85) 100%)'}} />
    </AbsoluteFill>
  );
};

// ---------- moving footage (e.g. Pexels): clip-<scene>.mp4 is already cut to 1080x1920 by remotion_reel.py ----------
const Footage: React.FC<{i: number; dim: number}> = ({i, dim}) => (
  <AbsoluteFill>
    <OffthreadVideo muted src={staticFile(`clip-${i}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{background: `rgba(11,11,12,${dim})`}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,11,12,.6) 0%, rgba(11,11,12,0) 22%, rgba(11,11,12,0) 55%, rgba(11,11,12,.85) 100%)'}} />
  </AbsoluteFill>
);

// dark studio background with slow light
const Studio: React.FC<{seed: string}> = ({seed}) => {
  const f = useCurrentFrame();
  const a = 40 + noise2D(seed, f / 200, 0) * 10;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% ${a}%, ${mix(T.ink, T.accent, 0.14)} 0%, ${mix(T.ink, T.accent, 0.05)} 35%, ${T.ink} 70%)`}}>
      <Bokeh />
      <LightLeak seed={seed} strength={0.2} />
    </AbsoluteFill>
  );
};

// ---------- line icons, drawn when the voice says their word (100x100 viewBox) ----------
const ICONS: Record<string, string[]> = {
  search: ['M18 44 a26 26 0 1 0 52 0 a26 26 0 1 0 -52 0', 'M63 63 L84 84'],
  check: ['M14 50 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0', 'M33 51 L46 64 L69 38'],
  photo: ['M14 22 H86 V78 H14 Z', 'M14 68 L38 46 L54 62 L66 52 L86 70', 'M60 36 a6 6 0 1 0 12 0 a6 6 0 1 0 -12 0'],
  globe: ['M14 50 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0', 'M14 50 H86', 'M50 14 C30 30 30 70 50 86', 'M50 14 C70 30 70 70 50 86'],
  chat: ['M16 24 H84 V64 H44 L28 80 V64 H16 Z'],
  phone: ['M30 12 H70 V88 H30 Z', 'M45 78 H55'],
  coin: ['M14 50 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0', 'M62 36 C52 28 36 34 36 50 C36 66 52 72 62 64', 'M30 46 H54', 'M30 55 H52'],
  clock: ['M14 50 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0', 'M50 28 V50 L66 60'],
  chart: ['M16 16 V84 H86', 'M28 70 L44 52 L58 60 L82 30'],
  lock: ['M24 46 H76 V84 H24 Z', 'M34 46 V34 a16 16 0 0 1 32 0 V46', 'M50 60 V70'],
  stop: ['M14 50 a36 36 0 1 0 72 0 a36 36 0 1 0 -72 0', 'M25 25 L75 75'],
  music: ['M28 76 a10 10 0 1 0 20 0 a10 10 0 1 0 -20 0', 'M48 76 V22 l26 -6 V62', 'M54 62 a10 10 0 1 0 20 0 a10 10 0 1 0 -20 0'],
};

const DrawIcon: React.FC<{e: string; at: number; x: number; y: number; size?: number}> = ({e, at, x, y, size = 250}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = smooth(f - at * fps, fps, 18);
  const draw = interpolate(f - at * fps, [0, 22], [1, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  const glow = interpolate(f - at * fps, [10, 30], [0, 1], clamp);
  const paths = ICONS[e];
  if (!paths) return null;
  return (
    <div style={{position: 'absolute', left: x - size / 2, top: y - size / 2, width: size, height: size,
      opacity: interpolate(s, [0, 0.2], [0, 1], clamp), transform: `translateY(${(1 - s) * 40}px) scale(${0.85 + 0.15 * s})`}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: '50%', background: `radial-gradient(circle, ${accent(0.28)} 0%, ${accent(0)} 65%)`, opacity: glow}} />
      <svg viewBox="0 0 100 100" width={size} height={size} style={{overflow: 'visible'}}>
        {paths.map((d, k) => <path key={k} d={d} pathLength={1} fill="none" stroke={T.accent} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round"
          strokeDasharray={1} strokeDashoffset={Math.min(1, draw + k * 0.12)} />)}
      </svg>
    </div>
  );
};

const Counter: React.FC<{value: number; at: number; suf?: string}> = ({value, at, suf = ''}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = interpolate(f, [at * fps, at * fps + 40], [0, 1], {...clamp, easing: Easing.out(Easing.exp)});
  const inS = smooth(f - at * fps + 6, fps, 20);
  const sweep = interpolate(f, [at * fps + 38, at * fps + 58], [-30, 130], clamp);
  const n = Math.round(value * p).toLocaleString(T.lang);
  return (
    <div style={{position: 'absolute', top: 300, width: '100%', textAlign: 'center', opacity: inS,
      transform: `translateY(${(1 - inS) * 60}px)`}}>
      <span style={{fontFamily: D, fontWeight: 800, fontSize: 330, letterSpacing: -4, fontVariantNumeric: 'tabular-nums',
        backgroundImage: `linear-gradient(100deg, ${T.accent} ${sweep - 20}%, ${mix(T.accent, '#ffffff', 0.7)} ${sweep}%, ${T.accent} ${sweep + 20}%)`,
        WebkitBackgroundClip: 'text', color: 'transparent'}}>{n}{suf}</span>
    </div>
  );
};


// ---------- drawn scenes, for reels without photos: the key beat starts at `at` seconds ----------
const DIM = 'rgba(255,255,255,.28)';
const ease = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});

const Person: React.FC<{x: number; y: number; s: number; fill: number; op: number}> = ({x, y, s, fill, op}) => {
  const c = mix('#ffffff', T.accent, fill);
  return <g transform={`translate(${x} ${y}) scale(${s})`} opacity={op}>
    <circle cx={0} cy={-34} r={20} fill={fill > 0.02 ? c : 'none'} stroke={fill > 0.02 ? c : DIM} strokeWidth={5} fillOpacity={fill} />
    <path d="M-34 40 Q-34 -6 0 -6 Q34 -6 34 40 Z" fill={fill > 0.02 ? c : 'none'} stroke={fill > 0.02 ? c : DIM} strokeWidth={5} fillOpacity={fill} strokeLinejoin="round" />
  </g>;
};

const People: React.FC<{m: Motion; at: number}> = ({m, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = m.n ?? 12, every = m.every ?? 3, cols = n <= 9 ? 3 : 4;
  const rows = Math.ceil(n / cols), gx = 210, gy = 230;
  const x0 = 540 - ((cols - 1) * gx) / 2, y0 = 620 - ((rows - 1) * gy) / 2;
  return <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    {Array.from({length: n}).map((_, k) => {
      const r = Math.floor(k / cols), c = k % cols;
      const app = ease(f, 4 + k * 3, 22 + k * 3);
      const hit = (k + 1) % every === 0;
      const fill = hit ? ease(f, at * fps + (k / every) * 4, at * fps + 14 + (k / every) * 4) : 0;
      const breathe = 1 + 0.015 * Math.sin((f + k * 7) / 18);
      return <Person key={k} x={x0 + c * gx} y={y0 + r * gy + (1 - app) * 14} s={1.5 * breathe} fill={fill} op={app * (hit ? 1 : 1 - 0.35 * ease(f, at * fps, at * fps + 14))} />;
    })}
  </svg>;
};

const Globe: React.FC<{m: Motion; at: number}> = ({m, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const R = 330, cx = 540, cy = 640, rot = f / 240;
  const app = ease(f, 0, 24);
  const n = m.n ?? 39;
  const dots = Array.from({length: n}).map((_, k) => {
    const lat = (random(`la${k}`) - 0.5) * 2.4, lon = random(`lo${k}`) * Math.PI * 2;
    const x = Math.cos(lat) * Math.sin(lon + rot), z = Math.cos(lat) * Math.cos(lon + rot), y = Math.sin(lat);
    return {x: cx + R * x, y: cy - R * y, z, t: at * fps + k * 2.2};
  });
  return <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}} opacity={app}>
    <circle cx={cx} cy={cy} r={R + 40} fill="url(#gl)" />
    <defs><radialGradient id="gl"><stop offset="0%" stopColor={accent(0.18)} /><stop offset="100%" stopColor={accent(0)} /></radialGradient></defs>
    <circle cx={cx} cy={cy} r={R} fill="none" stroke={DIM} strokeWidth={3} />
    {[-50, -25, 0, 25, 50].map((la) => { const a = (la * Math.PI) / 180; return <ellipse key={la} cx={cx} cy={cy - R * Math.sin(a)} rx={R * Math.cos(a)} ry={R * Math.cos(a) * 0.12} fill="none" stroke={DIM} strokeWidth={2} />; })}
    {Array.from({length: 6}).map((_, k) => { const ph = rot + (k * Math.PI) / 6; return <ellipse key={k} cx={cx} cy={cy} rx={Math.abs(R * Math.sin(ph))} ry={R} fill="none" stroke={DIM} strokeWidth={2} />; })}
    {dots.map((d, k) => d.z > 0 ? <g key={k} opacity={ease(f, d.t, d.t + 10) * (0.4 + 0.6 * d.z)}>
      <circle cx={d.x} cy={d.y} r={9} fill={T.accent} />
      <circle cx={d.x} cy={d.y} r={9 + 20 * ease(f, d.t, d.t + 30)} fill="none" stroke={T.accent} strokeWidth={2} opacity={1 - ease(f, d.t, d.t + 30)} />
    </g> : null)}
  </svg>;
};

const Gauge: React.FC<{m: Motion; at: number}> = ({m, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const v = m.value ?? 50, R = 300, cx = 540, cy = 620;
  const p = interpolate(f, [at * fps, at * fps + 45], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const app = ease(f, 0, 20);
  const C = 2 * Math.PI * R;
  return <>
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}} opacity={app}>
      <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(255,255,255,.12)" strokeWidth={36} />
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={T.accent} strokeWidth={36} strokeLinecap="round"
        strokeDasharray={`${(C * v * p) / 100} ${C}`} transform={`rotate(-90 ${cx} ${cy})`} />
    </svg>
    <div style={{position: 'absolute', top: cy - 150, width: '100%', textAlign: 'center', opacity: app,
      fontFamily: D, fontWeight: 800, fontSize: 250, color: '#fff', fontVariantNumeric: 'tabular-nums', lineHeight: 1.2}}>
      {Math.round(v * p)}<span style={{color: T.accent}}>{m.suf ?? '%'}</span></div>
  </>;
};

const Network: React.FC<{m: Motion; at: number}> = ({m, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const n = m.n ?? 25, cx = 540, cy = 640, rot = f / 400;
  const app = ease(f, 0, 20);
  const nodes = Array.from({length: n}).map((_, k) => {
    const ring = k % 2 ? 380 : 240, a = (k / n) * Math.PI * 2 + rot * (k % 2 ? 1 : -1);
    return {x: cx + ring * Math.cos(a), y: cy + ring * Math.sin(a) * 0.95, t: at * fps + k * 2.5};
  });
  return <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}} opacity={app}>
    {nodes.map((d, k) => { const e = ease(f, d.t, d.t + 16); const pulse = ((f - d.t) % 60) / 60;
      return <g key={k} opacity={e}>
        <line x1={cx} y1={cy} x2={cx + (d.x - cx) * e} y2={cy + (d.y - cy) * e} stroke={accent(0.35)} strokeWidth={2.5} />
        {f > d.t + 16 ? <circle cx={cx + (d.x - cx) * pulse} cy={cy + (d.y - cy) * pulse} r={5} fill={mix(T.accent, '#ffffff', 0.5)} opacity={0.8} /> : null}
        <circle cx={d.x} cy={d.y} r={16} fill={T.ink} stroke={T.accent} strokeWidth={5} />
      </g>; })}
    <circle cx={cx} cy={cy} r={80} fill={T.ink} stroke="#fff" strokeWidth={6} />
    <Person x={cx} y={cy + 8} s={1.05} fill={1} op={1} />
  </svg>;
};

const MotionGfx: React.FC<{m: Motion; at: number}> = ({m, at}) => {
  const C = ({people: People, globe: Globe, gauge: Gauge, network: Network} as Record<string, React.FC<{m: Motion; at: number}>>)[m.kind];
  return C ? <C m={m} at={at} /> : null;
};

// ---------- captions ----------
// Calm, readable even without sound: a whole phrase (max 2 lines, ~7 words) stays still on screen
// for as long as it is spoken; only the colour of the word being said changes (white -> accent).
// No pops, no bouncing, no pill. Phrases change with a short fade; short gaps keep the phrase up.
const MAXW = 8, MAXC = 44;
const phrases = (words: Word[]) => {
  // 1) clauses: break at . ! ? : ; always, at a comma when the clause already has 3+ words, and at scene changes
  const cl: Word[][] = [];
  words.forEach((w) => {
    const L = cl[cl.length - 1];
    const prev = L ? L[L.length - 1].w : '';
    if (!L || L[0].s !== w.s || /[.!?:;]$/.test(prev) || (/,$/.test(prev) && L.length >= 3)) cl.push([w]); else L.push(w);
  });
  // 2) a clause too long for two lines is cut into balanced parts (never a lonely word)
  const out: Word[][] = [];
  cl.forEach((c) => {
    const chars = c.map((x) => x.w).join(' ').length;
    const k = Math.max(Math.ceil(c.length / MAXW), Math.ceil(chars / MAXC));
    if (k <= 1) { out.push(c); return; }
    let i = 0;
    for (let part = 0; part < k; part++) {
      const take = Math.round((c.length - i) / (k - part));
      out.push(c.slice(i, i + take));
      i += take;
    }
  });
  return out;
};

const Captions: React.FC<{words: Word[]}> = ({words}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const ph = React.useMemo(() => phrases(words), [words]);
  let pi = -1;
  ph.forEach((p, i) => { if (t >= p[0].t - 0.12) pi = i; });
  if (pi < 0) return null;
  const p = ph[pi];
  const start = p[0].t - 0.12;
  const next = ph[pi + 1];
  // stay until the next phrase starts (if it comes within 1.2 s), else 0.6 s after the last word
  const end = next && next[0].t - 0.12 - p[p.length - 1].e < 1.2 ? next[0].t - 0.12 : p[p.length - 1].e + 0.6;
  const fade = 0.15;
  const op = Math.min(interpolate(t, [start, start + fade], [0, 1], clamp), interpolate(t, [end - fade, end], [1, 0], clamp));
  if (op <= 0) return null;
  const n = p.map((w) => w.w).join(' ').length;
  const fs = n > 30 ? 88 : n > 20 ? 96 : 106;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 1130, height: 300, display: 'flex',
      alignItems: 'center', justifyContent: 'center', opacity: op}}>
      <div style={{textAlign: 'center', fontFamily: D, fontWeight: 800, fontSize: fs, lineHeight: 1.12, letterSpacing: 0.5,
        padding: '18px 30px', borderRadius: 22, background: 'rgba(11,11,12,.55)', maxWidth: 940}}>
        {p.map((w, j) => {
          // colour eases in over 4 frames when the word starts, back to white when the next one starts
          const on = interpolate(t, [w.t - 0.04, w.t + 0.09], [0, 1], clamp);
          const nx = p[j + 1] ? p[j + 1].t : w.e + 0.25;
          const off = interpolate(t, [nx - 0.04, nx + 0.09], [0, 1], clamp);
          const a = on * (1 - off);
          const said = on > 0.5;
          return <span key={j} style={{color: mix('#ffffff', T.accent, a), opacity: said ? 1 : 0.92,
            textShadow: '0 3px 0 rgba(11,11,12,.85)'}}>{w.w}{j < p.length - 1 ? ' ' : ''}</span>;
        })}
      </div>
    </div>
  );
};

// ---------- scene ----------
const SceneBody: React.FC<{sc: Scene; i: number; dur: number; last: boolean}> = ({sc, i, dur, last}) => {
  const f = useCurrentFrame();
  const inP = interpolate(f, [0, XF], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  const outP = last ? 0 : interpolate(f, [dur, dur + XF], [0, 1], {...clamp, easing: Easing.inOut(Easing.sin)});
  const icons = sc.icons || [], times = sc.icon_times || [];
  const xs = icons.length === 1 ? [540] : icons.length === 2 ? [360, 720] : [230, 540, 850];
  const drawn = sc.value !== undefined || icons.length > 0 || Boolean(sc.motion);
  const dim = drawn || sc.dim ? 0.62 : 0.1;
  return (
    <AbsoluteFill style={{opacity: (i === 0 ? 1 : inP) * (1 - outP)}}>
      {sc.video ? <Footage i={i} dim={dim} /> : sc.image ? <DepthPhoto src={sc.image} pos={sc.image_position} dur={dur} dim={dim} dir={i % 2 ? -1 : 1} />
        : <Studio seed={`s${i}`} />}
      {sc.motion ? <MotionGfx m={sc.motion} at={sc.at ?? 0.6} /> : null}
      {sc.value !== undefined ? <Counter value={sc.value} at={sc.at ?? 0.2} suf={sc.suf} /> : null}
      {icons.map(([name], j) => <DrawIcon key={j} e={name} at={times[j] ?? 0.4 + j} x={xs[j]} y={520} size={icons.length === 3 ? 230 : 280} />)}
      {sc.end ? <End /> : null}
      {sc.credit ? <div style={{position: 'absolute', left: 72, right: 150, top: 1580, fontFamily: 'Inter', fontSize: 24,
        color: 'rgba(255,255,255,.75)', opacity: interpolate(f, [10, 25], [0, 1], clamp)}}>{sc.credit}</div> : null}
    </AbsoluteFill>
  );
};

const End: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = smooth(f - 4, fps, 16);
  const reveal = interpolate(f, [4, 26], [0, 100], {...clamp, easing: Easing.out(Easing.cubic)});
  const b = smooth(f - 14, fps, 18);
  return (<>
    <div style={{position: 'absolute', left: 420, top: 430, width: 240, height: 240, transform: `scale(${0.9 + 0.1 * s})`,
      clipPath: `circle(${reveal}% at 50% 50%)`}}>
      <Img src={staticFile('mark.png')} style={{width: 240, height: 240}} />
    </div>
    <div style={{position: 'absolute', top: 1470, width: '100%', textAlign: 'center', opacity: b, transform: `translateY(${(1 - b) * 30}px)`}}>
      <span style={{fontFamily: D, fontWeight: 800, fontSize: 56, letterSpacing: 3, color: '#fff', 
        borderBottom: `6px solid ${T.accent}`, paddingBottom: 8}}>{T.handle}</span></div>
  </>);
};

export const Reel: React.FC<{timeline: Timeline}> = ({timeline}) => {
  setTheme(timeline.brand);
  useFonts();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const starts = timeline.tim.map((_, i) => timeline.tim.slice(0, i).reduce((a, b) => a + b, 0));
  const n = timeline.scenes.length;
  return (
    <AbsoluteFill style={{background: T.ink, overflow: 'hidden'}}>
      <Audio src={staticFile('voice.wav')} />
      {timeline.scenes.map((sc, i) => {
        const from = Math.round(starts[i] * fps), dur = Math.round(timeline.tim[i] * fps);
        return <Sequence key={i} from={from} durationInFrames={dur + (i < n - 1 ? XF : 0)}>
          <SceneBody sc={sc} i={i} dur={dur} last={i === n - 1} /></Sequence>;
      })}
      <Vignette />
      <Captions words={timeline.words} />
      <div style={{position: 'absolute', left: 0, top: 0, height: 8, width: `${(100 * f) / durationInFrames}%`, background: T.accent,
        boxShadow: `0 0 20px ${accent(0.7)}`}} />
      <Img src={staticFile('mark.png')} style={{position: 'absolute', left: 72, top: 150, width: 72, height: 72, opacity: 0.95}} />
    </AbsoluteFill>
  );
};
