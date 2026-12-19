import fs from 'node:fs';
import path from 'node:path';

export interface PdfRecord {
  bytes: number;
  pages: number;
  guideId: string;
  title: string;
}

export function pdfBaseUrl(): string {
  const raw = import.meta.env.PUBLIC_PDF_BASE_URL || '/pdfs';
  return raw.replace(/\/$/, '');
}

export function pdfHref(filename: string): string {
  return `${pdfBaseUrl()}/${filename}`;
}

export function readManifest(): Record<string, PdfRecord> {
  const file = path.join(process.cwd(), 'public/pdfs/manifest.json');
  if (!fs.existsSync(file)) return {};
  return JSON.parse(fs.readFileSync(file, 'utf8')) as Record<string, PdfRecord>;
}

/** User-facing sizes use decimal KB and MB, never MiB. */
export function formatBytes(bytes: number): string {
  if (bytes < 1000) return `${bytes} B`;
  if (bytes < 1000 * 1000) return `${Math.max(1, Math.round(bytes / 1000))} KB`;
  const mb = bytes / (1000 * 1000);
  return `${mb >= 10 ? Math.round(mb) : mb.toFixed(1)} MB`;
}

export function formatDate(date: Date): string {
  return date.toISOString().slice(0, 10);
}
