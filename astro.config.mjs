import { satteri } from '@astrojs/markdown-satteri';
import { defineConfig } from 'astro/config';

// SITE_URL: the public address, e.g. https://example.com (adds canonical, hreflang and share previews).
// BASE_PATH: only when the site lives in a subfolder, e.g. /segnale_digitale on GitHub Pages.
export default defineConfig({
  site: process.env.SITE_URL || undefined,
  base: process.env.BASE_PATH || '/',
  trailingSlash: 'always',
  markdown: { processor: satteri({ features: { smartPunctuation: false } }), shikiConfig: { theme: 'vesper', wrap: false } },
});
