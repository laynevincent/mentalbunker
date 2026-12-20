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

Optional environment variables, read at **build** time. Leave them unset for local preview: PDF buttons stay on `/pdfs`, and the whole-bunker button still points at the live ZIP.

```bash
PUBLIC_PDF_BASE_URL=https://downloads.mentalbunker.com/pdfs
PUBLIC_ARCHIVE_URL=https://downloads.mentalbunker.com/archives/mental-bunker-whole-bunker-latest.zip
PUBLIC_COLLECTIONS_BASE_URL=https://downloads.mentalbunker.com/collections
```

`.github/workflows/deploy.yml` sets these for the production build. `PUBLIC_PDF_BASE_URL` is joined to each guide’s `pdfFilename`, with no trailing slash required. `PUBLIC_ARCHIVE_URL` and `PUBLIC_COLLECTIONS_BASE_URL` default in code to the live downloads host when unset. Changing them means rebuilding the site. See `.env.example`.

The offline bundle itself is built with `npm run build:archive` (after `npm run pdfs`) and is not committed. The small summary at `src/data/archive-manifest.json` is committed so the Downloads Hub at `/downloads` can show counts, sizes, and SHA-256 checksums without a runtime fetch. `/archive` redirects there so older bookmarks keep working. Upload `dist-archive/mental-bunker-whole-bunker-latest.zip` to the `archives/` key and `dist-archive/manifest.json` to the bucket root when you refresh R2.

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
- **FG-07** — Rainwater Harvesting, Storage & Well Backup (original). Catchment yield, first-flush, and the health limits of roof water follow the Texas Water Development Board and CDC guidance. Filed under Food, Water & Wildcraft.
- **FG-08** — High-Yield Backyard Gardening & Seed Saving (original). Seed-saving steps follow land-grant extension practice. Filed under Food, Water & Wildcraft.
- **FG-09** — Food Preservation Without a Freezer (original). Fermentation salt and temperatures follow the USDA canning guide; canning procedures stay on V-02. Filed under Food, Water & Wildcraft.
- **FG-10** — Hunting, Fishing, Trapping & Field Dressing Basics (original). Legal-first field care and cooling. Filed under Food, Water & Wildcraft.
- **FG-11** — Backyard Chickens, Rabbits & Small Livestock (original). Predator mesh and flock basics follow extension guidance. Filed under Food, Water & Wildcraft.
- **FG-12** — Emergency Sanitation, Hygiene & Waste Disposal (original). Two-bucket toilets, 200-foot latrine setback, and surface bleach mixes follow CDC hygiene guidance and a conservative household setback. Filed under Health & First Aid.
- **FG-13** — Wound Care, Infections & Improvised Splinting (original). Irrigation, closure limits, and splinting principles align with FG-05 and FM 4-25.11 (V-04). Filed under Health & First Aid.
- **FG-14** — Dental, Eye & Everyday Care When Clinics Are Closed (original). Avulsed-tooth handling, eye irrigation, and the homemade rehydration mix follow public ADA, ophthalmology, and CDC guidance. Filed under Health & First Aid.
- **FG-15** — Small 2-Stroke & 4-Stroke Engine Repair (original). Generic fuel, spark, and compression diagnostics. No branded owner’s manual. Filed under Craft, Trades & “Vanishing Tech.”
- **FG-16** — Portable Generators: Sizing, Maintenance & Troubleshooting (original). CDC and CPSC placement rules, the same backfeed ban as FG-02. Filed under Craft, Trades & “Vanishing Tech.”
- **FG-87 through FG-95** — Start and run a farm or ranch, Batch 1: felling and milling timber, no-supply-chain foundations, timber-frame/log/stick houses, roofs and dry-in, house systems, barns and outbuildings, fencing and palisades, handcarts, and wagons. Hand-tool, local-material, and salvage methods. Master roadmap at `/field-guides/homestead-construction`. Filed under Craft, Trades & “Vanishing Tech.”
- **FG-96 through FG-105** — Start and run a farm or ranch, Batch 2: beef and dairy cattle, hogs, goats and sheep, draft horses/mules/oxen, farm-scale poultry and waterfowl, pasture and haymaking, breeding and birthing, hooves and tack, field livestock care, and year-round farm operations. No-supply-chain husbandry. Master roadmap at `/field-guides/farm-and-ranch`. Filed under Food, Water & Wildcraft.
- **V-01** — The Declaration of Independence and the U.S. Constitution, from National Archives transcriptions (U.S. government works, public domain), with a short original introduction.
- **V-02** — USDA Complete Guide to Home Canning, 2015 revision, core reference (U.S. government work).
- **V-03** — U.S. Army Survival Manual, FM 21-76 (1992), core field edition (U.S. government work).
- **V-04** — U.S. Army First Aid, FM 4-25.11 (2002), core field edition (U.S. government work).
- **V-05** — Sun Tzŭ, *The Art of War*, the 1910 Lionel Giles translation (U.S. public domain, pre-1931).
- **V-06** — The Complete Works of William Shakespeare, a Vault collection: 37 plays (the First Folio plus Pericles), the 154 Sonnets, and the narrative poems. Text from Project Gutenberg eBook #100 with the Gutenberg header, footer, license, and trademark removed. Web pages are generated from per-work JSON. The PDFs and ZIP are built locally and are not committed.
- **V-07** — U.S. Foundational Documents, a Vault collection: the Declaration, the Constitution with the Bill of Rights and Amendments XI–XXVII, the Articles of Confederation, the Mayflower Compact, Magna Carta, all 85 Federalist Papers, three Anti-Federalist counterpoints, Washington’s Farewell Address, the Emancipation Proclamation, and the Gettysburg Address (Bliss copy). Web pages are generated from per-work JSON. The PDFs and ZIP are built locally and are not committed.
- **V-08** — Sacred Texts & Non-Canonical Scriptures, a Vault collection: the complete King James Bible (66 books), the JPS 1917 Torah, Pickthall’s 1930 Quran in twelve parts, the 1611 King James Apocrypha, 1 Enoch, Jubilees, 2 Enoch, six early Christian writings, and an original companion on the Gospel of Judas and the Nag Hammadi library. Web pages are generated from per-work JSON. The PDFs and ZIP are built locally and are not committed.
- **Maps & Atlases** — Vault shelf at `/vault/maps`. Interactive 3D World Globe at `/vault/maps/world` from the worldwide zoom 0–10 PMTiles archive on R2 (`https://downloads.mentalbunker.com/maps/world/world-z0-10.pmtiles`). Inside Texas the globe stacks `texas.pmtiles` at zoom 11–14 and `texas-cities-maxzoom.pmtiles` at zoom 15 for 11 metros, with viewer zoom out to 18. Six live state packs: Texas (`/vault/maps/texas`), Oklahoma, Arkansas, Louisiana, New Mexico, and Colorado. Each pack is a printable atlas PDF, a statewide PMTiles street archive, and a starter USGS 1:24,000 topo pack, hosted on R2 under `https://downloads.mentalbunker.com/maps/<state>/`.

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

Commit the regenerated PDFs and the manifest so a local preview can serve them. Re-run the script whenever a guide’s body or revision changes, then:

```bash
npm run build:archive
```

Commit `src/data/archive-manifest.json` with the PDFs. The ZIP under `dist-archive/` stays out of git. Production PDF links point at R2; the Pages build does not upload the bucket.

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
src/data/archive-manifest.json   counts, sizes, SHA-256 for the site
scripts/build-pdfs.py   WeasyPrint pipeline
scripts/build-archive.py  offline ZIP and manifests
scripts/build-shakespeare.py  collection PDFs, omnibus volumes, ZIP
scripts/build-foundational.py  V-07 collection PDFs, omnibus volumes, ZIP
scripts/build-sacred-texts.py  V-08 collection PDFs, omnibus volumes, ZIP
scripts/print.css       paper stylesheet
dist-collections/       gitignored collection PDFs and ZIPs
```
