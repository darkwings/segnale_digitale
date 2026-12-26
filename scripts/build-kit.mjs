// Packs kit/common + kit/<lang> into one downloadable skill per language (public/download).
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { zipSync } from 'fflate';

const root = fileURLToPath(new URL('..', import.meta.url));
const out = join(root, 'public', 'download');
const packs = { it: 'pagina-faceless', en: 'faceless-page' };
const skip = new Set(['__pycache__', 'node_modules', '.DS_Store']);

function* files(dir) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    if (skip.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) yield* files(p);
    else yield p;
  }
}

rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
for (const [lang, name] of Object.entries(packs)) {
  const entries = {};
  for (const part of ['common', lang]) {
    const dir = join(root, 'kit', part);
    for (const f of files(dir)) entries[`${name}/${relative(dir, f).split(sep).join('/')}`] = readFileSync(f);
  }
  const zip = zipSync(entries, { level: 9, mtime: new Date('2026-01-01T00:00:00Z') });
  writeFileSync(join(out, `${name}.zip`), zip);
  console.log(`${name}.zip: ${Object.keys(entries).length} files, ${(zip.length / 1e6).toFixed(1)} MB`);
}
