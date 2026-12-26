import { getCollection } from 'astro:content';

export type Lang = 'it' | 'en';
export const INSTAGRAM = 'https://www.instagram.com/segnale_digitale/';

const base = import.meta.env.BASE_URL.replace(/\/$/, '');
/** A path of this site, wherever it is published. */
export const url = (path: string) => `${base}${path}`;

export const paths = {
  home: { it: '/', en: '/en/' },
  guide: { it: '/guida/', en: '/en/guide/' },
  kit: { it: '/kit/', en: '/en/kit/' },
  credits: { it: '/crediti/', en: '/en/credits/' },
} as const;

export const zip = { it: '/download/pagina-faceless.zip', en: '/download/faceless-page.zip' };

export async function steps(lang: Lang) {
  const all = await getCollection('guide', (e) => e.id.startsWith(`${lang}/`));
  return all.sort((a, b) => a.data.step - b.data.step);
}

/** [words] = accent colour: the same convention as the slides. */
export const rich = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\[(.+?)\]/g, '<em>$1</em>');
export const plain = (t: string) => t.replace(/[[\]]/g, '');

export const ui = {
  it: {
    skip: 'Vai al contenuto', guide: 'Guida', kit: 'Kit', credits: 'Crediti', other: 'English', menu: 'Navigazione principale',
    copy: 'Copia', copied: 'Copiato', prompt: 'Chiedilo a Claude', done: 'Fatto quando', prev: 'Indietro', next: 'Avanti', step: 'Passo',
    footer: 'Una guida di Segnale, la pagina Instagram sul digitale che conta.', privacy: 'Questo sito non usa cookie e non raccoglie dati.',
    last: 'Scarica il kit', notFound: 'Questa pagina [non c\'è]', back: 'Torna all\'inizio',
  },
  en: {
    skip: 'Skip to content', guide: 'Guide', kit: 'Kit', credits: 'Credits', other: 'Italiano', menu: 'Main navigation',
    copy: 'Copy', copied: 'Copied', prompt: 'Ask Claude', done: 'Done when', prev: 'Back', next: 'Next', step: 'Step',
    footer: 'A guide by Segnale, the Italian Instagram page about the digital news that matters.', privacy: 'This site uses no cookies and collects no data.',
    last: 'Download the kit', notFound: 'This page [isn\'t here]', back: 'Back to the start',
  },
} as const;
