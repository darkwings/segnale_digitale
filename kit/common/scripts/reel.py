#!/usr/bin/env python3
"""Reel engine: reel.json -> reel.mp4 (1080x1920, narrated, subtitles in sync), reel-cover.png, reel.txt.

  python3 reel.py posts/2026-01-31-reel-topic                  # the whole reel, a few minutes
  python3 reel.py posts/2026-01-31-reel-topic --stills 1,6,12  # only the frames at these seconds

Needs Node.js and ffmpeg. The first run installs Remotion in ~/.cache/faceless-kit.
"""
import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

from brand import FONTS, KIT, base_css, camera, chrome, load_brand, mark_html, rich
from voice import ffmpeg, narrate, seconds

WORK = Path.home() / ".cache" / "faceless-kit" / "remotion"
MOTIONS = ("people", "globe", "gauge", "network")
ICONS = ("search", "check", "photo", "globe", "chat", "phone", "coin", "clock", "chart", "lock", "stop", "music")

COVER_CSS = """.cv{position:relative;width:1080px;height:1920px;overflow:hidden;background:var(--ink);color:#fff}
.cv .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cv .plain{background:radial-gradient(ellipse at 50% 30%,color-mix(in srgb,var(--accent) 45%,var(--ink)),var(--ink) 65%)}
.cv .shade{position:absolute;inset:700px 0 0;background:linear-gradient(180deg,rgba(var(--ink-rgb),0),rgba(var(--ink-rgb),.85) 35%,var(--ink) 70%)}
.cv .mark{position:absolute;left:72px;top:260px;width:96px;height:96px}
.cv .txt{position:absolute;left:72px;right:72px;top:860px;height:780px;display:flex;flex-direction:column;justify-content:flex-end;align-items:flex-start}
.cv .tag{background:var(--accent);color:var(--ink);font:800 40px/1 var(--fd);letter-spacing:2px;padding:12px 26px;border-radius:99px;text-transform:uppercase}
.cv h1{font:800 170px/.94 var(--fd);text-transform:uppercase;margin:34px 0 0;width:100%}"""


def check(spec, post):
    err = []
    if not spec.get("scenes"):
        err.append("no scenes")
    if not spec.get("cover", {}).get("title"):
        err.append("cover.title is missing")
    for i, sc in enumerate(spec.get("scenes", []), 1):
        if not sc.get("say"):
            err.append(f"scene {i}: 'say' is missing")
        if sc.get("motion") and sc["motion"].get("kind") not in MOTIONS:
            err.append(f"scene {i}: motion.kind must be one of {', '.join(MOTIONS)}")
        err += [f"scene {i}: unknown icon '{n}' (use {', '.join(ICONS)})" for n, _ in sc.get("icons", []) if n not in ICONS]
        err += [f"scene {i}: file not found: {sc[k]}" for k in ("image", "video") if sc.get(k) and not (post / sc[k]).exists()]
        if (sc.get("image") or sc.get("video")) and not sc.get("credit"):
            print(f"WARNING: scene {i}: photo or clip without a credit")
    if spec.get("cover", {}).get("image") and not (post / spec["cover"]["image"]).exists():
        err.append(f"cover: file not found: {spec['cover']['image']}")
    if err:
        raise SystemExit("\n".join("ERROR: " + e for e in err))


def anchor(scenes, lengths, words):
    """Turns "when the voice says this word" into seconds from the start of the scene."""
    start = 0.0
    for i, sc in enumerate(scenes):
        def at(target, fallback):
            for w in words:
                if w["s"] == i and re.sub(r"\W", "", w["w"].lower()).startswith(re.sub(r"\W", "", target.lower())):
                    return round(w["t"] - start - 0.05, 2)
            print(f"WARNING: scene {i + 1}: the word '{target}' is not in the line")
            return fallback
        if sc.get("on_word"):
            sc["at"] = at(sc["on_word"], 0.6)
        if sc.get("icons"):
            sc["icon_times"] = [at(w, 0.4 + j) for j, (_, w) in enumerate(sc["icons"])]
        start += lengths[i]


def add_image(src, pub):
    """Copies a photo and makes the soft copy used as its far layer."""
    from PIL import Image, ImageFilter, ImageOps
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    im.thumbnail((2400, 2400))
    im.save(pub / f"{src.name}.jpg", quality=90)
    im.resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(7)).resize(im.size).save(pub / f"blur-{src.name}.jpg", quality=85)
    return f"{src.name}.jpg"


def add_clip(src, start, need, out):
    """Cuts a clip to 9:16, without sound, as long as its scene."""
    if seconds(src) - start < need:
        print(f"WARNING: {src.name} is shorter than its scene ({need:.0f} s) and starts again: use a longer clip")
        start = 0
    ffmpeg("-stream_loop", "-1", "-ss", start, "-i", src, "-t", f"{need:.2f}", "-an",
           "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
           "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", out)


def notes(brand, length):
    if brand["lang"] == "it":
        return f"""REEL (reel.mp4, {length:.0f} secondi)

1. Nuovo Reel, carica reel.mp4.
2. Copertina: reel-cover.png dal rullino.
3. Caption: caption.txt.
4. Etichetta AI: attivala. La voce è sintetica e Instagram la chiede per l'audio realistico generato con l'AI.
5. Se aggiungi musica dalla libreria di Instagram, tienila bassa (10-15%) per non coprire la voce.
"""
    return f"""REEL (reel.mp4, {length:.0f} seconds)

1. New Reel, upload reel.mp4.
2. Cover: reel-cover.png from your camera roll.
3. Caption: caption.txt.
4. AI label: turn it on. The voice is synthetic, and Instagram asks for the label on realistic AI-generated audio.
5. If you add music from Instagram's library, keep it low (10-15%) so it does not cover the voice.
"""


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    post = Path(sys.argv[1]).resolve()
    spec = json.loads((post / "reel.json").read_text(encoding="utf-8"))
    brand = load_brand(post)
    check(spec, post)
    for tool in ("node", "npx", "ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} is not installed")

    pub = WORK / "public"
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir(parents=True)
    shutil.copytree(KIT / "remotion", WORK, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules"))
    if not (WORK / "node_modules" / "remotion").exists():
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=WORK, check=True)

    scenes = spec["scenes"]
    with tempfile.TemporaryDirectory() as t:
        lengths, wav, words = narrate(scenes, brand, Path(t))
        shutil.copy(wav, pub / "voice.wav")
    with tempfile.TemporaryDirectory() as t, camera(t) as shot:
        css = base_css(brand)
        shot(mark_html(brand).replace("logo-mark", "logo-mark big-mark"), pub / "mark.png", 480, 480,
             css + ".big-mark{width:480px;height:480px}", transparent=True)
        cover = spec["cover"]
        bg = f'<img class="bg" src="{(post / cover["image"]).as_uri()}" style="object-position:{html.escape(cover.get("image_position", "center"))}">' if cover.get("image") else '<div class="bg plain"></div>'
        body = f'<div class="cv">{bg}<div class="shade"></div>{mark_html(brand)}<div class="txt" data-fit><span class="tag">{html.escape(cover.get("badge", brand["name"]))}</span><h1 data-shrink="110">{rich(cover["title"])}</h1></div></div>'
        if not shot(body, post / "reel-cover.png", 1080, 1920, css + COVER_CSS):
            print("WARNING: the cover title does not fit, shorten it")
    anchor(scenes, lengths, words)
    for i, sc in enumerate(scenes):
        if sc.get("image"):
            sc["image"] = add_image(post / sc["image"], pub)
        if sc.get("video"):
            add_clip(post / sc["video"], float(sc.get("video_start", 0)), lengths[i] + 1, pub / f"clip-{i}.mp4")
    for f in FONTS.glob("*.woff2"):
        shutil.copy(f, pub / f.name)
    (pub / "timeline.json").write_text(json.dumps({
        "scenes": scenes, "tim": lengths, "words": words,
        "brand": {"accent": brand["colors"]["accent"], "ink": brand["colors"]["ink"], "handle": brand["handle"], "lang": brand["lang"]},
    }, ensure_ascii=False), encoding="utf-8")

    common = ["--log=error", *([f"--browser-executable={chrome()}"] if chrome() else [])]
    if "--stills" in sys.argv:
        for s in sys.argv[sys.argv.index("--stills") + 1].split(","):
            out = post / f"still-{float(s):05.1f}s.png"
            subprocess.run(["npx", "remotion", "still", "src/index.ts", "Reel", str(out), f"--frame={int(float(s) * 30)}", *common], cwd=WORK, check=True)
            print(out)
        return
    raw, out = WORK / "raw.mp4", post / "reel.mp4"
    # One frame at a time: with parallel tabs an installed Chrome can return broken frames.
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "Reel", str(raw), "--codec=h264", "--crf=18", "--concurrency=1", *common], cwd=WORK, check=True)
    ffmpeg("-i", raw, "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-pix_fmt", "yuv420p",
           # loudnorm works at 192 kHz: without -ar the sound crackles once Instagram re-encodes it
           "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out)
    (post / "reel.txt").write_text(notes(brand, seconds(out)), encoding="utf-8")
    print(f"{out} ({seconds(out):.0f} s, {out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
