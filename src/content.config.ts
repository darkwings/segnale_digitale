import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// One file per step and language: src/content/guide/<lang>/<n>-<name>.md. `step` links the two translations.
const guide = defineCollection({
  loader: glob({ pattern: '*/*.md', base: './src/content/guide', generateId: ({ entry }) => entry.replace(/\.md$/, '') }),
  schema: z.object({
    step: z.number(),
    slug: z.string(),
    title: z.string(),
    short: z.string(),
    lead: z.string(),
    done: z.array(z.string()),
    prompt: z.string(),
  }),
});

export const collections = { guide };
