// Field schema for guide sheets. Authoring rules: docs/AUTHORING.md.
import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { categorySlugs } from './data/taxonomy';

const guides = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/guides' }),
  schema: z.object({
    title: z.string().min(1),
    subtitle: z.string().optional(),
    crumb: z.string().optional(),
    printLabel: z.string().optional(),
    guideId: z.string().regex(/^(FG|V)-\d{2,}$/, 'Use FG-01 or V-01 style ids'),
    wing: z.enum(['field-guides', 'vault']),
    category: z.enum(categorySlugs),
    summary: z.string().min(1),
    copyrightProvenance: z.enum([
      'original',
      'us-public-domain-pre-1931',
      'us-gov-public-domain',
      'open-license',
    ]),
    sourceNote: z.string().min(1),
    revision: z.string().min(1),
    updatedDate: z.coerce.date(),
    tools: z.array(z.string().min(1)).min(1),
    timeEstimate: z.string().min(1),
    skill: z.string().optional(),
    people: z.string().optional(),
    specs: z
      .array(
        z.object({
          label: z.string(),
          value: z.string(),
        }),
      )
      .optional(),
    pdfFilename: z.string().regex(/^[a-z0-9-]+\.pdf$/),
  }),
});

export const collections = { guides };
