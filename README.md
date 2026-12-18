# Mental Bunker

A public, copyright-clean reference for survival and continuity knowledge — field guides in one wing, public-domain classics and U.S. government manuals in the other. Every sheet is a web page paired with a print-ready PDF.

This repository is the site for [mentalbunker.com](https://mentalbunker.com). It is a static [Astro](https://astro.build) project built for **Cloudflare Pages**. Large files can move to Cloudflare R2 later without changing the content.

## Develop

```bash
npm install
npm run dev
```

Search is generated at build time. To try Pagefind locally, build and preview:

```bash
npm run build
npm run preview
```

## Production build

`npm run build` does two things:

1. `astro build` writes the static site to `dist/`.
2. Pagefind indexes `dist/` into `dist/pagefind/`, which the search page loads.

No adapter or extra Pages plugin is required. GitHub Actions runs the production build and the Pages deploy.

### Cloudflare Pages

Pushes to `main` run [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml): `npm ci`, `npm run build`, then `wrangler pages deploy dist` into the Pages project **`mentalbunker`**.

The deploy step runs only on `main`. Pull requests run the same install and build and skip deploy. If `CLOUDFLARE_API_TOKEN` or `CLOUDFLARE_ACCOUNT_ID` is not set on the repository, the workflow logs that and skips deploy without failing the build.

| Secret | Purpose |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | API token with Cloudflare Pages edit permission |
| `CLOUDFLARE_ACCOUNT_ID` | Account that owns the `mentalbunker` Pages project |

You can still attach the repo in the Pages dashboard. If you do, either let GitHub Actions deploy (recommended) or set the dashboard build to the same command and output below — not both, or two builds will race.

| Setting | Value |
| --- | --- |
| Build command | `npm run build` |
| Build output directory | `dist` |
| Node version | 22 (`.node-version` is committed) |
| Root directory | `/` |

Python is **not** required in the Pages build. The print-ready PDFs are committed in `public/pdfs/` and copied into `dist/` with the rest of `public/`.

Optional environment variable, set in the Pages project when downloads move to R2:

```bash
PUBLIC_PDF_BASE_URL=https://downloads.mentalbunker.com
```

Leave it unset (or set `/pdfs`) and every “Download Print-Ready PDF” button points at the file on the same origin. The value is joined to the guide’s `pdfFilename` at **build** time, with no trailing slash required. Changing it means rebuilding the site. See `.env.example`.

## Theme

Visual design lives in [`src/styles/theme.css`](src/styles/theme.css): color, type, borders, the drafting-paper grid, radii, shadows, and spacing, all as CSS custom properties. Screen layout is in `src/styles/global.css` and the print edition is in `scripts/print.css`. Both consume the tokens. Swap or edit `theme.css` to reskin the bunker without touching guides.

Direction C — Workshop Blueprint is the current skin: charcoal masthead `#1C2329`, paper `#F2F3EF`, steel `#245682`, safety amber `#D97706`, and monospace part numbers.

Fonts (Archivo, Barlow Condensed, IBM Plex Sans, IBM Plex Mono) are self-hosted from `src/fonts/` under the SIL Open Font License. License texts are in that folder.

## Content

Guides are MDX files in `src/content/guides/`. The collection schema, callout components, SVG rules, PDF command, and copyright checklist are in [docs/AUTHORING.md](docs/AUTHORING.md). That is the note for adding the next sheet.

Wing 1 categories: First 72 Hours; Food, Water & Wildcraft; Health & First Aid; Craft, Trades & “Vanishing Tech”; Power & Comms; Rebuilding & Civilization.

Wing 2 categories: Literature & Classics; Foundational Science; Philosophy; Historic Documents; Government & Military Manuals; Homestead & Agriculture.

Sheets on the shelf so far:

- **FG-01** — Emergency Water Purification (original). Boiling and bleach doses follow CDC emergency guidance. Filed under Food, Water & Wildcraft.
- **FG-02 through FG-06** — the First 72 Hours starter pack: backup power, no-grid cooking, staying warm or cool, field first aid, and a family communications plan with a fill-in sheet.
- **V-01** — The Declaration of Independence and the U.S. Constitution, from National Archives transcriptions (U.S. government works, public domain), with a short original introduction.

Shop manuals will be original generic sheets. Branded owner’s manuals are not hosted. See [About & copyright](src/pages/about.astro).

## Print-ready PDFs

```bash
pip install -r scripts/requirements.txt
npm run pdfs
```

`scripts/build-pdfs.py` reads `src/content/guides/*.mdx`, applies `scripts/print.css` (US Letter, running header with the guide id and title, “Page X of Y”, and `break-inside: avoid` on steps, cautions, diagrams, and tables), and writes:

- `public/pdfs/<pdfFilename>`
- `public/pdfs/manifest.json` (byte size and page count, shown on the download button)

WeasyPrint needs Pango and Cairo. On Debian or Ubuntu:

```bash
sudo apt-get install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b libcairo2 libgdk-pixbuf-2.0-0 libffi-dev shared-mime-info
```

Commit the regenerated PDFs and the manifest so Cloudflare Pages can serve them. Re-run the script whenever a guide’s body or revision changes.

### GitHub Actions

[`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) builds the site on pull requests and deploys `main` to Cloudflare Pages.

[`.github/workflows/print-pdfs.yml`](.github/workflows/print-pdfs.yml) rebuilds the PDFs on demand (`workflow_dispatch`) and uploads them as an artifact. It does not deploy the site and it does not push commits. Download the artifact and commit `public/pdfs/` when you want the site to pick up the new files. Locally, `npm run pdfs` does the same job.

## Project layout

```
src/content/guides/     MDX sheets and SVG figures
src/content.config.ts   collection schema
docs/AUTHORING.md       how to add a guide
src/styles/theme.css    design tokens
src/pages/              routes, including Pagefind search
public/pdfs/            committed print-ready PDFs
scripts/build-pdfs.py   WeasyPrint pipeline
scripts/print.css       paper stylesheet
```
