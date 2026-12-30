import fs from 'node:fs';
import path from 'node:path';
import collectionMeta from '../data/collections/shakespeare/collection.json';
import collectionIndex from '../data/collections/shakespeare/index.json';
import collectionManifest from '../data/collections/shakespeare-manifest.json';
import foundationalMeta from '../data/collections/us-foundational-documents/collection.json';
import foundationalIndex from '../data/collections/us-foundational-documents/index.json';
import foundationalManifest from '../data/collections/us-foundational-documents-manifest.json';
import sacredMeta from '../data/collections/sacred-texts/collection.json';
import sacredIndex from '../data/collections/sacred-texts/index.json';
import sacredManifest from '../data/collections/sacred-texts-manifest.json';
import worldHistoryStdMeta from '../data/collections/world-history-standard/collection.json';
import worldHistoryStdIndex from '../data/collections/world-history-standard/index.json';
import worldHistoryStdManifest from '../data/collections/world-history-standard-manifest.json';
import worldHistoryAltMeta from '../data/collections/world-history-alternate/collection.json';
import worldHistoryAltIndex from '../data/collections/world-history-alternate/index.json';
import worldHistoryAltManifest from '../data/collections/world-history-alternate-manifest.json';
import educationMeta from '../data/collections/education-curriculum/collection.json';
import educationIndex from '../data/collections/education-curriculum/index.json';
import educationManifest from '../data/collections/education-curriculum-manifest.json';
import usdaLivestockMeta from '../data/collections/usda-livestock/collection.json';
import usdaLivestockIndex from '../data/collections/usda-livestock/index.json';
import usdaLivestockManifest from '../data/collections/usda-livestock-manifest.json';

export interface ShelfMeta {
  id: string;
  title: string;
  blurb: string;
}

export interface CollectionFiles {
  prefix: string;
  zip: string;
  omnibus: Record<string, string>;
}

export interface IndexWork {
  slug: string;
  title: string;
  fullTitle: string;
  kind: 'play' | 'sonnets' | 'poem' | 'document' | 'essay';
  shelf: string;
  order: number;
  words: number;
  acts?: number;
  parts?: string[];
  scenes?: number;
  sonnets?: number;
  sections?: string[];
  author?: string;
  date?: string;
}

export interface ManifestFile {
  slug?: string;
  id?: string;
  title: string;
  shelf?: string;
  filename: string;
  bytes: number;
  pages: number;
  sha256: string;
  works?: number;
}

export interface CollectionManifest {
  collectionId: string;
  slug: string;
  title: string;
  generated: string;
  workCount: number;
  zip: {
    filename: string;
    bytes: number;
    sha256: string;
    contents: string;
  };
  omnibus: ManifestFile[];
  works: ManifestFile[];
}

export interface CollectionRecord {
  id: string;
  slug: string;
  guideId: string;
  title: string;
  wing: 'vault';
  category: string;
  dataDir: string;
  summary: string;
  why: string[];
  canonNote: string;
  sourceNote: string;
  provenance: string;
  updated: string;
  hubSubtitle?: string;
  zipLabel?: string;
  zipNote?: string;
  files: CollectionFiles;
  shelves: ShelfMeta[];
  works: IndexWork[];
  manifest: CollectionManifest;
  workCount: number;
}

export interface SpeechBlock {
  type: 'speech';
  speaker: string;
  lines: string[];
  italic?: boolean;
}

export interface DirectionBlock {
  type: 'direction';
  text: string;
}

export interface VerseBlock {
  type: 'verse';
  lines: string[];
  italic?: boolean;
}

export interface ProseBlock {
  type: 'prose';
  paragraphs: string[];
}

export interface HeadingBlock {
  type: 'heading';
  text: string;
}

export interface NoteBlock {
  type: 'note' | 'meta';
  text: string;
}

export interface SignersBlock {
  type: 'signers';
  groups: { label: string; names: string[] }[];
}

export type DramaBlock = SpeechBlock | DirectionBlock | VerseBlock | ProseBlock | HeadingBlock | NoteBlock | SignersBlock;

export interface DramaScene {
  id: string;
  label: string;
  setting?: string;
  blocks: DramaBlock[];
}

export interface DramaAct {
  id: string;
  label: string;
  scenes: DramaScene[];
}

export interface DramaSection {
  id: string;
  label: string;
  blocks: DramaBlock[];
}

export interface WorkDocument {
  slug: string;
  title: string;
  fullTitle: string;
  kind: 'play' | 'sonnets' | 'poem' | 'document' | 'essay';
  shelf: string;
  order: number;
  locale?: string;
  persons?: string[];
  acts?: DramaAct[];
  sonnets?: { n: number; lines: string[] }[];
  sections?: DramaSection[];
  author?: string;
  date?: string;
  byline?: string;
  why?: string[];
  sourceNote?: string;
  provenance?: string;
  searchAliases?: string[];
}

const shakespeare: CollectionRecord = {
  ...(collectionMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: collectionIndex.works as IndexWork[],
  manifest: collectionManifest as CollectionManifest,
  workCount: collectionIndex.workCount,
};

/** Add the next multi-volume Vault work here. Pages and the archive read this list. */
const foundational: CollectionRecord = {
  ...(foundationalMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: foundationalIndex.works as IndexWork[],
  manifest: foundationalManifest as CollectionManifest,
  workCount: foundationalIndex.workCount,
};

const sacredTexts: CollectionRecord = {
  ...(sacredMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: sacredIndex.works as IndexWork[],
  manifest: sacredManifest as CollectionManifest,
  workCount: sacredIndex.workCount,
};

/** Add the next multi-volume Vault work here. Pages and the archive read this list. */
const worldHistoryStandard: CollectionRecord = {
  ...(worldHistoryStdMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: worldHistoryStdIndex.works as IndexWork[],
  manifest: worldHistoryStdManifest as CollectionManifest,
  workCount: worldHistoryStdIndex.workCount,
};

const worldHistoryAlternate: CollectionRecord = {
  ...(worldHistoryAltMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: worldHistoryAltIndex.works as IndexWork[],
  manifest: worldHistoryAltManifest as CollectionManifest,
  workCount: worldHistoryAltIndex.workCount,
};

const educationCurriculum: CollectionRecord = {
  ...(educationMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: educationIndex.works as IndexWork[],
  manifest: educationManifest as CollectionManifest,
  workCount: educationIndex.workCount,
};

const usdaLivestock: CollectionRecord = {
  ...(usdaLivestockMeta as Omit<CollectionRecord, 'works' | 'manifest' | 'workCount'>),
  wing: 'vault',
  works: usdaLivestockIndex.works as IndexWork[],
  manifest: usdaLivestockManifest as CollectionManifest,
  workCount: usdaLivestockIndex.workCount,
};

const COLLECTIONS: CollectionRecord[] = [
  shakespeare,
  foundational,
  sacredTexts,
  worldHistoryStandard,
  worldHistoryAlternate,
  educationCurriculum,
  usdaLivestock,
];

export function allCollections(): CollectionRecord[] {
  return COLLECTIONS;
}

export function collectionsFor(wing?: string, category?: string): CollectionRecord[] {
  return COLLECTIONS.filter((item) => (!wing || item.wing === wing) && (!category || item.category === category));
}

export function collectionBySlug(slug: string): CollectionRecord | undefined {
  return COLLECTIONS.find((item) => item.slug === slug);
}

export function collectionHref(item: CollectionRecord): string {
  return `/vault/${item.slug}`;
}

export function workHref(item: CollectionRecord, slug: string): string {
  return `/vault/${item.slug}/${slug}`;
}

export function collectionsBaseUrl(): string {
  const raw = import.meta.env.PUBLIC_COLLECTIONS_BASE_URL || 'https://downloads.mentalbunker.com/collections';
  return String(raw).replace(/\/$/, '');
}

export function workPdfHref(item: CollectionRecord, slug: string): string {
  return `${collectionsBaseUrl()}/${item.files.prefix}/pdfs/${slug}.pdf`;
}

export function omnibusHref(item: CollectionRecord, filename: string): string {
  return `${collectionsBaseUrl()}/${item.files.prefix}/omnibus/${filename}`;
}

export function collectionZipHref(item: CollectionRecord): string {
  return `${collectionsBaseUrl()}/${item.files.prefix}/${item.files.zip}`;
}

export function manifestWork(item: CollectionRecord, slug: string): ManifestFile | undefined {
  return item.manifest.works.find((work) => work.slug === slug);
}

export function readWork(item: CollectionRecord, slug: string): WorkDocument {
  const file = path.join(process.cwd(), 'src/data/collections', item.dataDir, 'works', `${slug}.json`);
  return JSON.parse(fs.readFileSync(file, 'utf8')) as WorkDocument;
}

export function workNeighbors(item: CollectionRecord, slug: string): {
  prev?: IndexWork;
  next?: IndexWork;
  index: number;
} {
  const index = item.works.findIndex((work) => work.slug === slug);
  return {
    prev: index > 0 ? item.works[index - 1] : undefined,
    next: index >= 0 && index < item.works.length - 1 ? item.works[index + 1] : undefined,
    index,
  };
}

export function prettyFullTitle(full: string, title: string): string {
  if (full !== full.toUpperCase()) return full.toLowerCase() === title.toLowerCase() ? '' : full;
  const small = new Set(['a', 'an', 'and', 'of', 'or', 'the']);
  const pretty = full
    .split(/\s+/)
    .map((word, index) => {
      const core = word.replace(/[^A-Za-z’']/g, '').toLowerCase();
      if (index > 0 && small.has(core)) return word.toLowerCase();
      return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(' ');
  return pretty.toLowerCase() === title.toLowerCase() ? '' : pretty;
}

export function workStat(work: IndexWork): string {
  if (work.kind === 'play') return `${work.acts ?? 0} acts · ${work.scenes ?? 0} scenes`;
  if (work.kind === 'sonnets') return `${work.sonnets ?? 0} sonnets`;
  if (work.kind === 'document' || work.kind === 'essay') {
    return [work.date, work.author].filter(Boolean).join(' · ') || (work.kind === 'essay' ? 'Essay' : 'Document');
  }
  return 'Poem';
}

/** Escape text, then restore the edition’s underscore italics and bracketed stage directions. */
export function renderInline(text: string): string {
  const escaped = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
  return escaped
    .replace(/\[_([^_\]]+)_\]/g, '<em class="inline-dir">$1</em>')
    .replace(/_([^_]+)_/g, '<em>$1</em>');
}

const ROMAN_TO_N: Record<string, number> = {
  I: 1, II: 2, III: 3, IV: 4, V: 5, VI: 6, VII: 7, VIII: 8, IX: 9, X: 10,
  XI: 11, XII: 12, XIII: 13, XIV: 14, XV: 15,
};

export function sceneJumpLabel(actLabel: string, sceneLabel: string): string {
  if (!/^scene\s+/i.test(sceneLabel)) return sceneLabel;
  const act = actLabel.replace(/^act\s+/i, '');
  const scene = sceneLabel.replace(/^scene\s+/i, '').replace(/\.$/, '').toUpperCase();
  const number = ROMAN_TO_N[scene];
  return number ? `${act}.${number}` : `${act}.${scene}`;
}
