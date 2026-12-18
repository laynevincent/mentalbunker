/// <reference types="astro/client" />

interface ImportMetaEnv {
  /** Base URL for print-ready PDFs. Defaults to `/pdfs`. Set to an R2 host later, e.g. `https://downloads.mentalbunker.com`. */
  readonly PUBLIC_PDF_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
