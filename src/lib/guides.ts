import { getCollection, type CollectionEntry } from 'astro:content';
import { categories, type Category } from '../data/taxonomy';

export type GuideEntry = CollectionEntry<'guides'>;

export async function allGuides(): Promise<GuideEntry[]> {
  const guides = await getCollection('guides');
  return guides.sort((a, b) => a.data.guideId.localeCompare(b.data.guideId));
}

export function categoryOf(entry: GuideEntry): Category {
  const found = categories.find((c) => c.slug === entry.data.category && c.wing === entry.data.wing);
  if (!found) {
    throw new Error(`Guide ${entry.data.guideId} points at unknown category ${entry.data.category}`);
  }
  return found;
}

export function guidesIn(all: GuideEntry[], wing: string, slug?: string): GuideEntry[] {
  return all.filter((g) => g.data.wing === wing && (!slug || g.data.category === slug));
}

export function guideHref(entry: GuideEntry): string {
  return `/guides/${entry.id}`;
}

export interface SpecCell {
  label: string;
  value: string;
}

export function specCells(entry: GuideEntry): SpecCell[] {
  const cells: SpecCell[] = [
    { label: 'Tools', value: entry.data.tools.join(', ') },
    { label: 'Time', value: entry.data.timeEstimate },
  ];
  if (entry.data.skill) cells.push({ label: 'Skill', value: entry.data.skill });
  if (entry.data.people) cells.push({ label: 'People', value: entry.data.people });
  for (const spec of entry.data.specs ?? []) cells.push(spec);
  return cells;
}
