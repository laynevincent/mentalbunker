# Authoring a Mental Bunker sheet

One MDX file feeds the web page and the US Letter PDF. Write the guide once. Do not keep a second copy for print.

## File

Put the sheet at `src/content/guides/<slug>.mdx`. The slug is the URL (`/guides/<slug>`) and should match the PDF name without `.pdf`.

```
fg-02-power-outages-and-backup-power.mdx
pdfFilename: fg-02-power-outages-and-backup-power.pdf
```

Original drawings go in `src/content/guides/figures/<slug>-<short-name>.svg`.

## Frontmatter

Every field below is required unless marked optional. The schema is `src/content.config.ts`.

| Field | What to put |
| --- | --- |
| `title` | Sheet title. Sentence case. |
| `subtitle` | Optional second line under the title. |
| `crumb` | Optional short breadcrumb. Defaults to the title. |
| `printLabel` | Optional running header. Defaults to `FG-02  ·  Title`. |
| `guideId` | `FG-02` or `V-01`. Pattern: `FG-` or `V-` plus at least two digits. |
| `wing` | `field-guides` or `vault`. |
| `category` | A slug from `src/data/taxonomy.ts` (the category must belong to that wing). |
| `summary` | One or two sentences. Shows on indexes and in search. |
| `copyrightProvenance` | `original`, `us-public-domain-pre-1931`, `us-gov-public-domain`, or `open-license`. |
| `sourceNote` | Where the facts or the text came from, in our words. Name the public guidance you followed. |
| `revision` | `A`, then `B`. Bump it when the body changes. |
| `updatedDate` | `YYYY-MM-DD`. |
| `tools` | Short list. At least one item. This is the spec-bar line, so keep each item brief. |
| `timeEstimate` | Short, like `~45 min`. |
| `skill` | Optional. `Beginner` is the usual field-guide value. |
| `people` | Optional. `1` or `Household`. |
| `specs` | Optional extra spec-bar cells: `{ label, value }`. Two is enough. The bar gets cramped past six cells total. |
| `pdfFilename` | Lowercase kebab-case ending in `.pdf`. |

Wing 1 field guides use `copyrightProvenance: original`. Vault texts use a public-domain or open-license value and still get an original introduction.

## Components

Import only what the sheet uses. Paths are relative to `src/content/guides/`:

```mdx
import Procedure from '../../components/Procedure.astro';
import Step from '../../components/Step.astro';
import Caution from '../../components/Caution.astro';
import Warning from '../../components/Warning.astro';
import Tip from '../../components/Tip.astro';
import QuickRef from '../../components/QuickRef.astro';
import Checklist from '../../components/Checklist.astro';
import Schematic from '../../components/Schematic.astro';
import Lede from '../../components/Lede.astro';
import Why from '../../components/Why.astro';
import Document from '../../components/Document.astro';
```

The PDF builder recognizes those same tags. A new component needs a matching branch in `scripts/build-pdfs.py` or it will not appear on paper.

| Component | Use it for |
| --- | --- |
| `Procedure` + `Step` | Numbered work. `id` is the short code (`PROC 01`). `title` on each step is the verb. The body is one or two sentences. |
| `Caution` | A mistake that ruins the result. Amber, one tight paragraph. |
| `Warning` | A safety warning. Injury, carbon monoxide, fire, medical limits. `title` is the rule. The body is the reason. |
| `Tip` | A practical aside. Steel, short. |
| `QuickRef` | The numbers someone needs with cold hands. A short table or a few lines. |
| `Checklist` | Materials, tools, or a kit. Markdown list. Prints with an empty box on each line. `title` defaults to "Materials and tools". |
| `Schematic` | An inline SVG. See below. |
| `Lede` | Optional two-column opener. Put the figure in `<Schematic slot="figure" ... />`. Leave this off when the drawing needs the full text width. |
| `Why` | Vault only. The short “why this still matters” note. |
| `Document` | Vault only. Wraps the public-domain text. |

Write the list at the left margin inside `Checklist`. Four spaces of indent turns it into a code block.

```mdx
<Warning title="Never in the garage.">
  A cracked door is still indoors. Carbon monoxide does not announce itself.
</Warning>

<Checklist title="On the bench">

- Outdoor-rated 12 AWG cord
- Carbon monoxide alarm with a battery backup

</Checklist>
```

### Tables

Use a real table for doses, gauges, and comparisons. Wrap it so a phone can scroll sideways, and give it `class="data"` (or `class="dose"` for a numeric dose chart).

```html
<div class="table-scroll">
<table class="data">
  <caption>What the caption should remind you of.</caption>
  <thead>
    <tr><th>Item</th><th>Figure</th></tr>
  </thead>
  <tbody>
    <tr><td>Example</td><td>Keep the cell short</td></tr>
  </tbody>
</table>
</div>
```

Keep a table to a handful of rows so it stays on one page. The print stylesheet avoids breaking inside a table, a step, a callout, a checklist, and a diagram.

### Fill-in sheets

A pen sheet is ordinary HTML with the `plan` classes (`plan`, `plan-hd`, `plan-block`, `plan-row`, `plan-k`, `plan-line`). Put a `&nbsp;` in each `plan-line` so the rule does not collapse. The print stylesheet starts a `plan` on a new page. FG-06 is the pattern.

## SVG diagrams

Drawings are original and inline. No downloaded art, no icon fonts, no photos.

- One file per figure, in `figures/`, referenced by `src` on `Schematic`.
- `viewBox` holds every mark and every label. Leave a margin inside the viewBox. Nothing important sits on the edge.
- Palette: ink `#1C2329`, steel `#245682`, amber `#D97706`, muted `#4B5560`, paper `#FFFFFF`. Same colors as `src/styles/theme.css`.
- Type is `IBM Plex Mono, monospace`. Those faces are already loaded. Do not reference a font file from the SVG.
- Prefix every `id` (`marker`, `pattern`, gradient) with the guide id, lowercase: `fg02-arrow`. Duplicate ids collide when two drawings share a page.
- Paths, basic shapes, text, markers, and simple patterns are enough. Skip filters, masks, and embedded images. WeasyPrint has to draw this too.
- Labels live in the drawing and again in the `caption`, so the rule is still there if a label is small on paper.
- `sheetId` looks like `FG-02-S1`. `title` is the bar at the top of the frame.

```mdx
<Schematic src="fg-02-generator-setback.svg" sheetId="FG-02-S1" title="Schematic · Fig. 1 · Generator setback and load budget" caption="Fig. 1 — Twenty feet from openings, exhaust pointed away, garage marked never. The watt bars are an example. Read the nameplate." />
```

Prefer a full-width schematic when the drawing has small type. A side-column figure (`slot="figure"` inside `Lede`) suits a simple rig, as on FG-01.

## PDF

From the repo root, with Pango and Cairo installed:

```bash
pip install -r scripts/requirements.txt
npm run pdfs
```

That writes `public/pdfs/<pdfFilename>` and refreshes `public/pdfs/manifest.json` (byte size and page count for the download button). Commit both. Cloudflare Pages does not run Python. `PUBLIC_PDF_BASE_URL` only changes the link, not where this script writes. Leave it at `/pdfs` until the files move to R2. See `.env.example`.

On Debian or Ubuntu the libraries are:

```bash
sudo apt-get install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b libcairo2 libgdk-pixbuf-2.0-0 libffi-dev shared-mime-info
```

Check a render before you commit. `pdftoppm -png -r 120 public/pdfs/your-file.pdf /tmp/sheet` and look at every page: no clipped drawing, no heading stranded at the bottom, no callout sliced in half. US Letter, half-inch-class margins, running header, “Page X of Y”. The running footer carries the guide id and the provenance label. The source note is repeated at the end of the PDF.

After the PDFs change, rebuild the offline bundle and commit the summary (not the ZIP):

```bash
npm run build:archive
```

That writes `dist-archive/mental-bunker-whole-bunker-latest.zip` (gitignored), `dist-archive/manifest.json` (the R2 bucket manifest), and `src/data/archive-manifest.json` (counts, sizes, and SHA-256 for the site). The Downloads Hub at `/downloads` reads the committed summary. It does not fetch the ZIP to learn how big it is. `/archive` redirects to `/downloads`.

[`.github/workflows/print-pdfs.yml`](../.github/workflows/print-pdfs.yml) rebuilds the PDFs on demand and uploads an artifact. It does not commit them.

## Copyright checklist

Before a sheet is done, all of these are true:

- The prose is original. Public facts are rewritten. A dose or a frequency can be stated; a paragraph from someone else’s manual cannot.
- The source note names the public guidance you actually used (CDC, USDA, NOAA, FCC, Ready.gov, and so on).
- Diagrams and other figures are original SVG drawn for this repo. No third-party images, screenshots, scanned pages, or traced art.
- No song lyrics, no poems, no long quotations, no branded owner’s manuals.
- Vault text is U.S. public domain or an open license, and the license credit is in the source note in the form the license asks for.
- If it does not fit `original`, public domain, or an open license, it does not go in the file.

## Vault collections

A Vault collection is a multi-volume public-domain work that is too large for one MDX sheet. V-06, the Complete Works of William Shakespeare, is the pattern. V-07, U.S. Foundational Documents, and V-08, Sacred Texts & Non-Canonical Scriptures, use the same files, routes, and R2 layout. Field guides and the single-volume Vault editions (V-01 through V-05) stay MDX. A collection does not.

### Files

| Path | What it is |
| --- | --- |
| `src/data/collections/<name>/collection.json` | Title, shelf blurbs, the original “why this still matters” note, provenance, and the R2 file names. |
| `src/data/collections/<name>/works/<slug>.json` | One work. Plays keep acts, scenes, speeches, and stage directions. Poems keep sections. Never one giant MDX file. |
| `src/data/collections/<name>/index.json` | The ordered shelf list: titles, counts, word counts. No body text. |
| `src/data/collections/<name>-manifest.json` | Page counts, byte sizes, and SHA-256. The site reads this. The PDFs are not in git. |
| `src/lib/collections.ts` | The registry. Add the next collection here and the hub, the archive, and the homepage pick it up. |
| `src/pages/vault/<collection-slug>/` | A thin route that renders the shared hub and work reader. |

The route is a real folder, not a `[collection]` param, because `/vault/<category>` is already the category index. A new collection is a new folder of two short pages plus a registry entry.

### Text

Use a U.S. public-domain source from before 1931, or a U.S. government work. Strip any Project Gutenberg header, footer, license, and trademark. Do not carry modern footnotes or a copyrighted introduction. The “why this still matters” note is original Mental Bunker writing. Say, in the collection record, exactly which works are included and which nearby works were left out.

### Print

PDFs and the ZIP go to `dist-collections/` (gitignored), then to R2 under `PUBLIC_COLLECTIONS_BASE_URL` (default `https://downloads.mentalbunker.com/collections`).

```bash
pip install -r scripts/requirements.txt
npm run build:shakespeare
npm run build:foundational
npm run build:sacred-texts
```

`build:shakespeare` writes individual US Letter PDFs, four omnibus volumes, `shakespeare-complete.zip`, and refreshes the committed manifest. `build:foundational` does the same for V-07: 96 individual PDFs, three omnibus volumes, and `us-foundational-documents-complete.zip`. `build:sacred-texts` does the same for V-08: 105 individual PDFs, five omnibus volumes, and `sacred-texts-complete.zip`. The ZIP holds the individual PDFs, a README, and a manifest. Omnibus volumes stay separate downloads so the archive is one copy of each work. Check a few pages with `pdftoppm` before you trust a manifest: running header, no clipped line, provenance footer.

### Search

Wing 1 pages carry `data-pagefind-filter="wing:Field Guides"`. Wing 2 pages, including every collection page, carry `data-pagefind-filter="wing:The Vault"`. The body of a long collection work is `data-pagefind-weight="0.25"`. Titles stay at the normal weight, and field-guide sheets stay higher, so a search for “water” or “fire” still surfaces the practical sheets.

## Voice

Direct, practical, and accurate, with a light dry wit. Useful when the power is out. Fine to read on a normal Tuesday. Safety warnings stay plain. Do not dress up a hazard as a joke, and do not write as if the week is already over.
