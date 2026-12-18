/// <reference types="astro/client" />

interface ImportMetaEnv {
  /** Base URL for print-ready PDFs, no trailing slash. Defaults to `/pdfs`. Production sets the R2 host. */
  readonly PUBLIC_PDF_BASE_URL?: string;
  /** Whole-bunker ZIP. Defaults to the live downloads host when unset. */
  readonly PUBLIC_ARCHIVE_URL?: string;
  /** Vault collection files (PDFs and ZIPs). Defaults to the live downloads host. */
  readonly PUBLIC_COLLECTIONS_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
