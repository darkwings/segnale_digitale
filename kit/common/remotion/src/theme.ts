// The page's brand. Reel sets it once, before anything is drawn; one bundle renders one brand.
export type Brand = {accent: string; ink: string; handle: string; lang: string};
export const T: Brand = {accent: '#3DDC97', ink: '#0B0B0C', handle: '', lang: 'it'};
export const setTheme = (b: Brand) => { Object.assign(T, b); };

const rgb = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
export const accent = (alpha: number) => `rgba(${rgb(T.accent).join(',')},${alpha})`;
export const mix = (a: string, b: string, t: number) => {
  const A = rgb(a), B = rgb(b);
  return `rgb(${A.map((x, i) => Math.round(x + (B[i] - x) * t)).join(',')})`;
};
