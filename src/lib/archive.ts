import manifest from '../data/archive-manifest.json';

/** Live R2 object. Used when PUBLIC_ARCHIVE_URL is unset, including local dev. */
export const DEFAULT_ARCHIVE_URL =
  'https://downloads.mentalbunker.com/archives/mental-bunker-whole-bunker-latest.zip';

export interface ArchiveFile {
  guideId: string;
  wing: 'field-guides' | 'vault';
  title: string;
  filename: string;
  bytes: number;
  pages: number;
  sha256: string;
}

export interface ArchiveManifest {
  version: string;
  buildDate: string;
  fieldGuideCount: number;
  vaultCount: number;
  pdfCount: number;
  totalPdfBytes: number;
  zipBytes: number;
  zipSha256: string;
  files: ArchiveFile[];
}

export function archiveManifest(): ArchiveManifest {
  return manifest as ArchiveManifest;
}

export function archiveUrl(): string {
  const raw = import.meta.env.PUBLIC_ARCHIVE_URL || DEFAULT_ARCHIVE_URL;
  return String(raw).trim();
}
