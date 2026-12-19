#!/usr/bin/env python3
"""Build print-ready V-07 PDFs, three omnibus volumes, and the offline ZIP.

Writes into dist-collections/us-foundational-documents/ (gitignored):

  pdfs/<slug>.pdf
  omnibus/us-foundational-charters.pdf
  omnibus/us-foundational-federalist.pdf
  omnibus/us-foundational-anti-federalist.pdf
  us-foundational-documents-complete.zip
  manifest.json

Also refreshes src/data/collections/us-foundational-documents-manifest.json.

  python3 scripts/build-foundational.py
  python3 scripts/build-foundational.py --only declaration-of-independence,federalist-51
  python3 scripts/build-foundational.py --stub
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
import zipfile
from pathlib import Path

from weasyprint import CSS, HTML

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "collections" / "us-foundational-documents"
WORKS = DATA / "works"
INDEX = DATA / "index.json"
COLLECTION = DATA / "collection.json"
SITE_MANIFEST = ROOT / "src" / "data" / "collections" / "us-foundational-documents-manifest.json"
OUT = ROOT / "dist-collections" / "us-foundational-documents"
PDF_DIR = OUT / "pdfs"
OMNI_DIR = OUT / "omnibus"
CSS_PATH = ROOT / "scripts" / "foundational-print.css"

VOLUMES = (
    ("charters", "Core Charters & Addresses", "us-foundational-charters.pdf", "I", ("charters", "addresses")),
    ("federalist", "The Federalist Papers", "us-foundational-federalist.pdf", "II", ("federalist",)),
    ("anti-federalist", "Anti-Federalist Counterpoints", "us-foundational-anti-federalist.pdf", "III", ("anti-federalist",)),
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


def header(title: str, part: str | None, volume: str | None) -> str:
    bits = ["V-07"]
    if volume:
        bits.append(volume)
    bits.append(title)
    if part:
        bits.append(part)
    return "  ·  ".join(bits)


def run_head(title: str, part: str | None, volume: str | None) -> str:
    return f'<span class="run-head">{esc(header(title, part, volume))}</span>'


def blocks_html(blocks: list[dict]) -> str:
    chunks: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            chunks.append(f'<h3>{esc(block.get("text", ""))}</h3>')
        elif kind == "note":
            chunks.append(f'<p class="note">{esc(block.get("text", ""))}</p>')
        elif kind == "meta":
            chunks.append(f'<p class="meta">{esc(block.get("text", ""))}</p>')
        elif kind == "prose":
            for paragraph in block.get("paragraphs") or []:
                chunks.append(f'<p class="prose">{esc(paragraph)}</p>')
        elif kind == "signers":
            groups = []
            for group in block.get("groups") or []:
                names = "<br>".join(esc(name) for name in group.get("names") or [])
                groups.append(f'<div class="sign-group"><h4>{esc(group.get("label", ""))}</h4><p>{names}</p></div>')
            chunks.append(f'<div class="signers">{"".join(groups)}</div>')
    return "".join(chunks)


def why_html(work: dict) -> str:
    paragraphs = "".join(f"<p>{esc(text)}</p>" for text in work.get("why") or [])
    if not paragraphs:
        return ""
    return f'<section class="why"><h2>Why this still matters</h2>{paragraphs}</section>'


def title_block(work: dict) -> str:
    subtitle = work.get("fullTitle") or ""
    sub = f'<p class="sub">{esc(subtitle)}</p>' if subtitle and subtitle != work["title"] else ""
    byline = work.get("byline") or ""
    by = f'<p class="by">{esc(byline)}</p>' if byline else ""
    return (
        '<header class="title-block">'
        '<p class="kicker">Mental Bunker · V-07 · The Vault</p>'
        f'<h1 id="{esc(work["slug"])}">{esc(work["title"])}</h1>'
        f"{sub}{by}"
        "</header>"
    )


def colophon(work: dict) -> str:
    note = work.get("sourceNote") or ""
    return f'<footer class="colophon"><h2>Provenance</h2><p>{esc(note)}</p></footer>'


def render_work(work: dict, volume: str | None = None) -> str:
    parts = [run_head(work["title"], None, volume), title_block(work), why_html(work)]
    sections = work.get("sections") or []
    for index, section in enumerate(sections):
        label = section.get("label") or ""
        blocks = list(section.get("blocks") or [])
        if blocks and blocks[0].get("type") == "heading" and blocks[0].get("text", "").rstrip(".") == label.rstrip("."):
            blocks = blocks[1:]
        heading = "" if label == work["title"] else f"<h2>{esc(label)}</h2>"
        klass = "section break" if index and work.get("kind") == "document" and label in {"Bill of Rights", "Amendments XI–XXVII"} else "section"
        parts.append(
            f'<section class="{klass}" id="{esc(section.get("id", ""))}">'
            f'{run_head(work["title"], label, volume)}'
            f"{heading}{blocks_html(blocks)}</section>"
        )
    parts.append(colophon(work))
    return "".join(parts)


def shell(title: str, body: str) -> str:
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{esc(title)}</title>"
        '<meta name="author" content="Mental Bunker">'
        '<meta name="dcterms.created" content="2026-12-19T00:00:00+00:00">'
        '<meta name="description" content="Mental Bunker V-07. U.S. public domain.">'
        f"</head><body>{body}</body></html>"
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
        "collectionId": "v-07",
        "slug": "v-07-us-foundational-documents",
        "title": "U.S. Foundational Documents",
        "generated": generated,
        "workCount": len(works),
        "zip": {
            "filename": "us-foundational-documents-complete.zip",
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
                "works": 0,
            }
            for shelf, title, filename, _roman, _shelves in VOLUMES
        ],
        "works": [empty_record(work) for work in works],
    }


def write_manifest(payload: dict) -> None:
    text = json.dumps(payload, indent=2) + "\n"
    SITE_MANIFEST.write_text(text, encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(text, encoding="utf-8")


def readme(generated: str, work_count: int, source_note: str) -> str:
    return "\n".join(
        [
            "MENTAL BUNKER",
            "V-07 — U.S. Foundational Documents",
            f"Built {generated}",
            "",
            f"This archive holds {work_count} print-ready US Letter PDFs:",
            "5 charters, 85 Federalist essays, 3 Anti-Federalist counterpoints,",
            "and 3 addresses. The Constitution PDF includes the Bill of Rights",
            "and Amendments XI-XXVII.",
            "",
            "Files",
            "  README.txt       this note",
            "  manifest.json    byte size and SHA-256 for each PDF",
            "  pdfs/<slug>.pdf  one document or essay",
            "",
            "The three omnibus volumes (Core Charters & Addresses, The Federalist",
            "Papers, Anti-Federalist Counterpoints) are separate downloads.",
            "They are not in this ZIP, so each work is stored once.",
            "",
            source_note,
            "",
            "A file cannot contain its own checksum. The ZIP’s SHA-256 is on the website",
            "and in the bucket manifest, beside this archive.",
            "",
        ]
    )


def build_zip(readme_text: str, manifest_text: str) -> tuple[int, str]:
    dest = OUT / "us-foundational-documents-complete.zip"
    with zipfile.ZipFile(dest, "w") as archive:
        def add(name: str, data: bytes) -> None:
            info = zipfile.ZipInfo(f"us-foundational-documents-complete/{name}", (2026, 12, 19, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)

        add("README.txt", readme_text.encode("utf-8"))
        add("manifest.json", manifest_text.encode("utf-8"))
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
        f'<p class="kicker">V-07 · Volume {esc(roman)} of III</p>'
        f"<h1>{esc(title)}</h1>"
        f"<p>{count} works · U.S. Foundational Documents · Public domain</p>"
        "</section>"
    )


def contents(works: list[dict], title: str) -> str:
    items = "".join(
        f'<li><a href="#{esc(work["slug"])}">{esc(work["title"])}</a></li>' for work in works
    )
    return (
        '<nav class="toc">'
        f'<p class="toc-kicker">V-07 · {esc(title)}</p>'
        "<h2>Contents</h2>"
        f"<ol>{items}</ol></nav>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the V-07 foundational documents PDFs and ZIP.")
    parser.add_argument("--only", default="", help="Comma-separated slugs. Skips omnibus, ZIP, and the manifest.")
    parser.add_argument("--stub", action="store_true", help="Write a zeroed manifest and stop.")
    parser.add_argument("--skip-omnibus", action="store_true")
    parser.add_argument("--skip-zip", action="store_true")
    args = parser.parse_args()

    index = load_index()
    generated = "2026-12-19"
    source_note = json.loads(COLLECTION.read_text(encoding="utf-8"))["sourceNote"]
    if args.stub:
        write_manifest(manifest_skeleton(index, generated))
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
        html = shell(work["title"], render_work(work))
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
        print(f"[{number:02d}/{len(selected)}] {slug:36} {pages:4} pp  {size/1000:7.0f} KB  {time.time()-tick:5.1f}s")

    if wanted:
        print(f"partial run, {time.time()-started:.0f}s. Manifest left unchanged.")
        return

    payload = manifest_skeleton(index, generated)
    payload["works"] = [records[work["slug"]] for work in index]

    if not args.skip_omnibus:
        for shelf, title, filename, roman, shelves in VOLUMES:
            tick = time.time()
            group = [work for work in index if work["shelf"] in shelves]
            chunks = [divider(title, roman, len(group)), contents(group, title)]
            for index_in_volume, meta in enumerate(group):
                work = load_work(meta["slug"])
                klass = "work first" if index_in_volume == 0 else "work"
                chunks.append(f'<article class="{klass}">{render_work(work, title)}</article>')
            html = shell(f"{title} — U.S. Foundational Documents", "".join(chunks))
            pages, size, digest = render_pdf(html, OMNI_DIR / filename, styles)
            for volume in payload["omnibus"]:
                if volume["id"] == shelf:
                    volume["pages"] = pages
                    volume["bytes"] = size
                    volume["sha256"] = digest
                    volume["works"] = len(group)
            print(f"[omnibus] {filename:42} {pages:4} pp  {size/1000/1000:5.1f} MB  {time.time()-tick:5.1f}s")

    manifest_text = json.dumps(payload, indent=2) + "\n"
    if not args.skip_zip:
        zip_bytes, zip_sha = build_zip(readme(generated, len(index), source_note), manifest_text)
        payload["zip"]["bytes"] = zip_bytes
        payload["zip"]["sha256"] = zip_sha
        print(f"[zip] us-foundational-documents-complete.zip  {zip_bytes/1000/1000:.1f} MB  {zip_sha[:16]}")

    write_manifest(payload)
    print(f"done in {time.time()-started:.0f}s")


if __name__ == "__main__":
    main()
