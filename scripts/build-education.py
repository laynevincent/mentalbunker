#!/usr/bin/env python3
"""Build print-ready Education & Curriculum PDFs, three omnibus volumes, and the offline ZIP.

Writes into dist-collections/education-curriculum/ (gitignored):

  pdfs/<slug>.pdf
  omnibus/education-vol-1-foundations.pdf
  omnibus/education-vol-2-intermediate.pdf
  omnibus/education-vol-3-advanced.pdf
  education-curriculum-complete.zip
  manifest.json

Also refreshes src/data/collections/education-curriculum-manifest.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import zipfile
from pathlib import Path

from weasyprint import CSS, HTML

from education_notes import (
    COLLECTION_DATA_DIR,
    COLLECTION_GUIDE_ID,
    COLLECTION_ID,
    COLLECTION_SLUG,
    COLLECTION_TITLE,
    COLLECTION_ZIP,
    UPDATED,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "collections" / COLLECTION_DATA_DIR
WORKS = DATA / "works"
INDEX = DATA / "index.json"
COLLECTION = DATA / "collection.json"
SITE_MANIFEST = ROOT / "src" / "data" / "collections" / f"{COLLECTION_DATA_DIR}-manifest.json"
OUT = ROOT / "dist-collections" / COLLECTION_DATA_DIR
PDF_DIR = OUT / "pdfs"
OMNI_DIR = OUT / "omnibus"
CSS_PATH = ROOT / "scripts" / "education-print.css"

VOLUMES = (
    ("foundations", "Volume I: Roadmap & Foundations", "education-vol-1-foundations.pdf", "I", ("roadmap", "foundations")),
    ("intermediate", "Volume II: Intermediate Curriculum", "education-vol-2-intermediate.pdf", "II", ("intermediate",)),
    ("advanced", "Volume III: Advanced Curriculum", "education-vol-3-advanced.pdf", "III", ("advanced",)),
)

ZIP_NOTE = (
    "README.txt, manifest.json, and pdfs/ — one US Letter PDF for every work. "
    "The three omnibus volumes are separate downloads, not inside this ZIP."
)


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def inline(text: str) -> str:
    escaped = esc(text)
    return re.sub(r"_([^_]+)_", r"<em>\1</em>", escaped)


def run_head(title: str, section: str | None = None, volume: str | None = None) -> str:
    parts = [COLLECTION_GUIDE_ID]
    if volume:
        parts.append(volume)
    parts.append(title)
    if section and section != title:
        parts.append(section)
    return f'<div class="run-head">{esc(" · ".join(parts))}</div>'


def why_html(work: dict) -> str:
    paras = work.get("why") or []
    if not paras:
        return ""
    body = "".join(f"<p>{inline(p)}</p>" for p in paras)
    return f'<aside class="why"><p class="why-k">Why This Still Matters</p>{body}</aside>'


def blocks_html(blocks: list[dict]) -> str:
    out: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            out.append(f"<h3>{inline(block['text'])}</h3>")
        elif kind == "note":
            out.append(f'<p class="amend-note">{inline(block["text"])}</p>')
        elif kind == "meta":
            out.append(f'<p class="amend-meta">{inline(block["text"])}</p>')
        elif kind == "prose":
            for p in block.get("paragraphs") or []:
                out.append(f"<p>{inline(p)}</p>")
        elif kind == "verse":
            lines = "".join(f'<p class="line">{inline(ln.strip())}</p>' for ln in block.get("lines") or [])
            out.append(f'<div class="stanza">{lines}</div>')
    return "".join(out)


def title_block(work: dict) -> str:
    subtitle = work.get("fullTitle") or ""
    sub = f'<p class="sub">{esc(subtitle)}</p>' if subtitle and subtitle != work["title"] else ""
    byline = work.get("byline") or ""
    by = f'<p class="by">{esc(byline)}</p>' if byline else ""
    return (
        '<header class="title-block">'
        f'<p class="kicker">Mental Bunker · {esc(COLLECTION_GUIDE_ID)} · The Vault</p>'
        f'<h1 id="{esc(work["slug"])}">{esc(work["title"])}</h1>'
        f"{sub}{by}"
        "</header>"
    )


def colophon(work: dict) -> str:
    note = work.get("sourceNote") or ""
    return f'<footer class="colophon"><h2>Provenance</h2><p>{esc(note)}</p></footer>'


def render_work(work: dict, volume: str | None = None) -> str:
    parts = [run_head(work["title"], None, volume), title_block(work), why_html(work)]
    for section in work.get("sections") or []:
        label = section.get("label") or ""
        blocks = list(section.get("blocks") or [])
        heading = "" if label == work["title"] else f"<h2>{esc(label)}</h2>"
        parts.append(
            f'<section class="section" id="{esc(section.get("id", ""))}">'
            f'{run_head(work["title"], label, volume)}'
            f"{heading}{blocks_html(blocks)}</section>"
        )
    parts.append(colophon(work))
    return "".join(parts)


def shell_html(title: str, body: str, original: bool = False) -> str:
    extra = '<style>@page { @bottom-left { content: "ORIGINAL WRITING"; } }</style>' if original else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{esc(title)}</title>"
        '<meta name="author" content="Mental Bunker">'
        f'<meta name="dcterms.created" content="{UPDATED}T00:00:00+00:00">'
        f'<meta name="description" content="Mental Bunker {esc(COLLECTION_GUIDE_ID)}. U.S. public domain and original writing.">'
        f"{extra}</head><body>{body}</body></html>"
    )


def load_index() -> list[dict]:
    return json.loads(INDEX.read_text(encoding="utf-8"))["works"]


def load_work(slug: str) -> dict:
    return json.loads((WORKS / f"{slug}.json").read_text(encoding="utf-8"))


def render_pdf(html: str, dest: Path, styles: CSS) -> tuple[int, int, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    document = HTML(string=html, base_url=str(ROOT)).render(stylesheets=[styles])
    pages = len(document.pages)
    blob = document.write_pdf()
    dest.write_bytes(blob)
    return pages, len(blob), hashlib.sha256(blob).hexdigest()


def empty_record(work: dict) -> dict:
    return {
        "slug": work["slug"],
        "title": work["title"],
        "shelf": work["shelf"],
        "filename": f"{work['slug']}.pdf",
        "bytes": 0,
        "pages": 0,
        "sha256": "",
    }


def manifest_skeleton(works: list[dict], generated: str) -> dict:
    return {
        "collectionId": COLLECTION_ID,
        "slug": COLLECTION_SLUG,
        "title": COLLECTION_TITLE,
        "generated": generated,
        "workCount": len(works),
        "zip": {
            "filename": COLLECTION_ZIP,
            "bytes": 0,
            "sha256": "",
            "contents": ZIP_NOTE,
        },
        "omnibus": [
            {
                "id": shelf,
                "title": title,
                "filename": filename,
                "bytes": 0,
                "pages": 0,
                "sha256": "",
                "works": len([w for w in works if w["shelf"] in shelves]),
            }
            for shelf, title, filename, _roman, shelves in VOLUMES
        ],
        "works": [empty_record(work) for work in works],
    }


def write_manifest(payload: dict) -> None:
    text = json.dumps(payload, indent=2) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(text, encoding="utf-8")
    SITE_MANIFEST.write_text(text, encoding="utf-8")


def readme_text(generated: str, count: int, source_note: str) -> str:
    return (
        f"Mental Bunker — {COLLECTION_GUIDE_ID}: {COLLECTION_TITLE}\n"
        f"Generated: {generated}\n"
        f"Works: {count} (1 original curriculum roadmap + {count - 1} pre-1931 U.S. public-domain works)\n\n"
        f"Contents:\n"
        f"- README.txt (this file)\n"
        f"- manifest.json (page counts, byte sizes, and SHA-256 checksums)\n"
        f"- pdfs/ (one US Letter print-ready PDF per work)\n\n"
        f"Three omnibus volume PDFs (Foundations, Intermediate, Advanced) are hosted alongside this ZIP.\n\n"
        f"Provenance:\n{source_note}\n"
    )


def build_zip(readme_str: str, manifest_str: str) -> tuple[int, str]:
    dest = OUT / COLLECTION_ZIP
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        def add(arcname: str, data: bytes) -> None:
            info = zipfile.ZipInfo(arcname, date_time=(2026, 12, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)

        add("README.txt", readme_str.encode("utf-8"))
        add("manifest.json", manifest_str.encode("utf-8"))
        for pdf in sorted(PDF_DIR.glob("*.pdf")):
            add(f"pdfs/{pdf.name}", pdf.read_bytes())
        bad = archive.testzip()
        if bad:
            raise SystemExit(f"ZIP failed integrity check on {bad}")
    blob = dest.read_bytes()
    return len(blob), hashlib.sha256(blob).hexdigest()


def divider(title: str, roman: str, count: int) -> str:
    return (
        '<section class="divider">'
        f'<p class="kicker">{esc(COLLECTION_GUIDE_ID)} · Volume {esc(roman)} of III</p>'
        f"<h1>{esc(title)}</h1>"
        f"<p>{count} works · Education &amp; Curriculum · Public domain &amp; original</p>"
        "</section>"
    )


def contents(works: list[dict], title: str) -> str:
    items = "".join(
        f'<li><a href="#{esc(work["slug"])}">{esc(work["title"])}</a></li>' for work in works
    )
    return (
        '<nav class="toc">'
        f'<p class="toc-kicker">{esc(COLLECTION_GUIDE_ID)} · {esc(title)}</p>'
        "<h2>Contents</h2>"
        f"<ol>{items}</ol></nav>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Education & Curriculum PDFs and ZIP.")
    parser.add_argument("--only", default="", help="Comma-separated slugs.")
    parser.add_argument("--stub", action="store_true")
    parser.add_argument("--skip-omnibus", action="store_true")
    parser.add_argument("--skip-zip", action="store_true")
    args = parser.parse_args()

    index = load_index()
    source_note = json.loads(COLLECTION.read_text(encoding="utf-8"))["sourceNote"]
    if args.stub:
        write_manifest(manifest_skeleton(index, UPDATED))
        print(f"wrote stub manifest ({len(index)} works)")
        return

    styles = CSS(filename=str(CSS_PATH))
    wanted = {slug.strip() for slug in args.only.split(",") if slug.strip()}
    selected = [work for work in index if not wanted or work["slug"] in wanted]
    missing = wanted - {work["slug"] for work in selected}
    if missing:
        raise SystemExit(f"Unknown slug(s): {', '.join(sorted(missing))}")

    records: dict[str, dict] = {}
    started = time.time()
    for number, meta in enumerate(selected, start=1):
        slug = meta["slug"]
        tick = time.time()
        work = load_work(slug)
        html = shell_html(work["title"], render_work(work), work.get("provenance") == "original")
        pages, size, digest = render_pdf(html, PDF_DIR / f"{slug}.pdf", styles)
        records[slug] = {
            "slug": slug,
            "title": work["title"],
            "shelf": work["shelf"],
            "filename": f"{slug}.pdf",
            "bytes": size,
            "pages": pages,
            "sha256": digest,
        }
        print(f"[{number:02d}/{len(selected)}] {slug:38s} {pages:4d} pp  {size/1000:7.0f} KB  {time.time()-tick:5.1f}s")

    if wanted:
        return

    payload = manifest_skeleton(index, UPDATED)
    payload["works"] = [records[work["slug"]] for work in index]

    if not args.skip_omnibus:
        for shelf, title, filename, roman, shelves in VOLUMES:
            tick = time.time()
            group = [w for w in index if w["shelf"] in shelves]
            chunks = [divider(title, roman, len(group)), contents(group, title)]
            for idx_in_vol, meta in enumerate(group):
                work = load_work(meta["slug"])
                klass = "work first" if idx_in_vol == 0 else "work"
                chunks.append(f'<article class="{klass}">{render_work(work, title)}</article>')
            html = shell_html(f"{title} — Education & Curriculum", "".join(chunks))
            pages, size, digest = render_pdf(html, OMNI_DIR / filename, styles)
            for volume in payload["omnibus"]:
                if volume["id"] == shelf:
                    volume["pages"] = pages
                    volume["bytes"] = size
                    volume["sha256"] = digest
                    volume["works"] = len(group)
            print(f"[omnibus] {filename:42s} {pages:4d} pp  {size/1000/1000:5.1f} MB  {time.time()-tick:5.1f}s")

    manifest_text = json.dumps(payload, indent=2) + "\n"
    if not args.skip_zip:
        zip_bytes, zip_sha = build_zip(readme_text(UPDATED, len(index), source_note), manifest_text)
        payload["zip"]["bytes"] = zip_bytes
        payload["zip"]["sha256"] = zip_sha
        print(f"[zip] {COLLECTION_ZIP}  {zip_bytes/1000/1000:.2f} MB  {zip_sha[:16]}")

    write_manifest(payload)
    print(f"done in {time.time()-started:.0f}s")


if __name__ == "__main__":
    main()
