#!/usr/bin/env python3
"""Build print-ready Shakespeare PDFs, four omnibus volumes, and the offline ZIP.

Writes into dist-collections/shakespeare/ (gitignored):

  pdfs/<slug>.pdf
  omnibus/shakespeare-comedies.pdf
  omnibus/shakespeare-histories.pdf
  omnibus/shakespeare-tragedies.pdf
  omnibus/shakespeare-poetry.pdf
  shakespeare-complete.zip
  manifest.json

Also refreshes src/data/collections/shakespeare-manifest.json, which the site
commits so page counts and checksums render without the PDFs present.

The ZIP contains README.txt, manifest.json, and pdfs/. Omnibus volumes stay
separate downloads so the archive is one copy of each work.

  python3 scripts/build-shakespeare.py
  python3 scripts/build-shakespeare.py --only hamlet,the-sonnets
  python3 scripts/build-shakespeare.py --stub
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

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "collections" / "shakespeare"
WORKS = DATA / "works"
INDEX = DATA / "index.json"
SITE_MANIFEST = ROOT / "src" / "data" / "collections" / "shakespeare-manifest.json"
OUT = ROOT / "dist-collections" / "shakespeare"
PDF_DIR = OUT / "pdfs"
OMNI_DIR = OUT / "omnibus"
CSS_PATH = ROOT / "scripts" / "shakespeare-print.css"

VOLUMES = (
    ("comedies", "Comedies", "shakespeare-comedies.pdf", "I", 14),
    ("histories", "Histories", "shakespeare-histories.pdf", "II", 10),
    ("tragedies", "Tragedies", "shakespeare-tragedies.pdf", "III", 13),
    ("poetry", "Poetry & Sonnets", "shakespeare-poetry.pdf", "IV", 6),
)

SOURCE_NOTE = (
    "The text is the U.S. public-domain Complete Works of William Shakespeare "
    "as transcribed in Project Gutenberg eBook #100. The Gutenberg header, footer, "
    "license, and trademark have been removed. No modern copyrighted commentary is included. "
    "Wording, spelling, and punctuation follow that transcription. "
    "Shelf notes and this page design are original Mental Bunker writing."
)

ZIP_NOTE = (
    "README.txt, manifest.json, and pdfs/ — one US Letter PDF for every work. "
    "The four omnibus volumes are separate downloads, not inside this ZIP."
)

SMALL = {"a", "an", "and", "of", "or", "the"}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def inline(text: str) -> str:
    text = esc(text.strip())
    text = re.sub(r"\[_([^_\]]+)_\]", r'<em class="inline-dir">\1</em>', text)
    text = re.sub(r"_([^_]+)_", r"<em>\1</em>", text)
    return text


def pretty_full(full: str, title: str) -> str:
    words = []
    for index, word in enumerate(full.split()):
        core = re.sub(r"[^A-Za-z’']", "", word).lower()
        if index and core in SMALL:
            words.append(word.lower())
        else:
            words.append(word[:1].upper() + word[1:].lower())
    pretty = " ".join(words)
    return "" if pretty.lower() == title.lower() else pretty


def header(title: str, part: str | None, volume: str | None) -> str:
    bits = ["V-06"]
    if volume:
        bits.append(volume)
    bits.append(title)
    if part:
        bits.append(part)
    return "  ·  ".join(bits)


def run_head(title: str, part: str | None, volume: str | None) -> str:
    return f'<span class="run-head">{esc(header(title, part, volume))}</span>'


def line_html(line: str) -> str:
    indent = " indent" if line.startswith("  ") else ""
    return f'<p class="line{indent}">{inline(line)}</p>'


def blocks_html(blocks: list[dict]) -> str:
    chunks: list[str] = []
    for block in blocks:
        kind = block.get("type")
        if kind == "direction":
            chunks.append(f'<p class="direction">{esc(block.get("text", ""))}</p>')
        elif kind == "speech":
            klass = "speech italic" if block.get("italic") else "speech"
            lines = "".join(line_html(line) for line in block.get("lines", []))
            chunks.append(
                f'<div class="{klass}"><p class="speaker">{esc(block.get("speaker", ""))}</p>{lines}</div>'
            )
        elif kind == "verse":
            klass = "stanza italic" if block.get("italic") else "stanza"
            lines = "".join(line_html(line) for line in block.get("lines", []))
            chunks.append(f'<div class="{klass}">{lines}</div>')
        elif kind == "prose":
            for paragraph in block.get("paragraphs", []):
                chunks.append(f'<p class="prose">{inline(paragraph)}</p>')
        elif kind == "heading":
            chunks.append(f'<h3>{inline(block.get("text", ""))}</h3>')
    return "".join(chunks)


def title_block(work: dict) -> str:
    subtitle = pretty_full(work.get("fullTitle", ""), work["title"])
    sub = f'<p class="sub">{esc(subtitle)}</p>' if subtitle else ""
    return (
        '<header class="title-block">'
        '<p class="kicker">Mental Bunker · V-06 · The Vault</p>'
        f'<h1 id="{esc(work["slug"])}">{esc(work["title"])}</h1>'
        f"{sub}"
        '<p class="by">William Shakespeare · U.S. public domain, pre-1931</p>'
        "</header>"
    )


def colophon() -> str:
    return (
        '<footer class="colophon"><h2>Provenance</h2>'
        f"<p>{esc(SOURCE_NOTE)}</p></footer>"
    )


def render_play(work: dict, volume: str | None) -> str:
    parts = [run_head(work["title"], None, volume), title_block(work)]
    persons = work.get("persons") or []
    if persons:
        items = "".join(f"<li>{esc(person)}</li>" for person in persons)
        locale = work.get("locale") or ""
        locale_html = f'<p class="locale">Scene: {esc(locale)}</p>' if locale else ""
        parts.append(f"<h2>Dramatis personae</h2>{locale_html}<ul class=\"persons\">{items}</ul>")
    for index, act in enumerate(work.get("acts") or []):
        klass = "act first" if index == 0 else "act"
        scenes = []
        for scene in act.get("scenes") or []:
            lone = len(act.get("scenes") or []) == 1 and scene.get("label") == act.get("label")
            heading = "" if lone else f'<h3>{esc(scene.get("label", ""))}</h3>'
            setting = scene.get("setting") or ""
            setting_html = f'<p class="setting">{esc(setting)}</p>' if setting else ""
            scenes.append(
                f'<section id="{esc(scene.get("id", ""))}">{heading}{setting_html}{blocks_html(scene.get("blocks") or [])}</section>'
            )
        parts.append(
            f'<section class="{klass}" id="{esc(act.get("id", ""))}">'
            f'{run_head(work["title"], act.get("label"), volume)}'
            f'<h2>{esc(act.get("label", ""))}</h2>'
            f'{"".join(scenes)}</section>'
        )
    parts.append(colophon())
    return "".join(parts)


def render_sonnets(work: dict, volume: str | None) -> str:
    parts = [run_head(work["title"], None, volume), title_block(work)]
    for sonnet in work.get("sonnets") or []:
        number = sonnet["n"]
        lines = "".join(line_html(line) for line in sonnet.get("lines") or [])
        parts.append(
            f'<article class="sonnet" id="sonnet-{number}">'
            f'{run_head(work["title"], f"Sonnet {number}", volume)}'
            f'<p class="num">Sonnet {number}</p>{lines}</article>'
        )
    parts.append(colophon())
    return "".join(parts)


def render_poem(work: dict, volume: str | None) -> str:
    parts = [run_head(work["title"], None, volume), title_block(work)]
    for index, section in enumerate(work.get("sections") or []):
        klass = "poem-section first" if index == 0 else "poem-section"
        label = section.get("label") or ""
        heading = "" if label == work["title"] else f"<h2>{esc(label)}</h2>"
        parts.append(
            f'<section class="{klass}" id="{esc(section.get("id", ""))}">'
            f'{run_head(work["title"], label, volume)}'
            f"{heading}"
            f'{blocks_html(section.get("blocks") or [])}</section>'
        )
    parts.append(colophon())
    return "".join(parts)


def render_work(work: dict, volume: str | None = None) -> str:
    kind = work.get("kind")
    if kind == "play":
        return render_play(work, volume)
    if kind == "sonnets":
        return render_sonnets(work, volume)
    return render_poem(work, volume)


def shell(title: str, body: str) -> str:
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        f"<title>{esc(title)}</title>"
        '<meta name="author" content="William Shakespeare">'
        '<meta name="dcterms.created" content="2026-12-18T00:00:00+00:00">'
        '<meta name="dcterms.modified" content="2026-12-18T00:00:00+00:00">'
        '<meta name="description" content="Mental Bunker V-06. U.S. public domain, pre-1931.">'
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
        "collectionId": "v-06",
        "slug": "v-06-complete-works-of-shakespeare",
        "title": "The Complete Works of William Shakespeare",
        "generated": generated,
        "workCount": len(works),
        "zip": {
            "filename": "shakespeare-complete.zip",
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
                "works": count,
            }
            for shelf, title, filename, _roman, count in VOLUMES
        ],
        "works": [empty_record(work) for work in works],
    }


def write_manifest(payload: dict) -> None:
    text = json.dumps(payload, indent=2) + "\n"
    SITE_MANIFEST.write_text(text, encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(text, encoding="utf-8")


def readme(generated: str, work_count: int) -> str:
    return "\n".join(
        [
            "MENTAL BUNKER",
            "V-06 — The Complete Works of William Shakespeare",
            f"Built {generated}",
            "",
            f"This archive holds {work_count} print-ready US Letter PDFs:",
            "14 comedies, 10 histories, 13 tragedies (the First Folio twelve, Cymbeline",
            "included, plus Pericles), and 6 works of poetry. The Sonnets are one work",
            "of 154 poems. The Two Noble Kinsmen is not included.",
            "",
            "Files",
            "  README.txt       this note",
            "  manifest.json    byte size and SHA-256 for each PDF",
            "  pdfs/<slug>.pdf  one play or poem",
            "",
            "The four omnibus volumes (Comedies, Histories, Tragedies, Poetry & Sonnets)",
            "are separate downloads. They are not in this ZIP, so the plays are stored once.",
            "",
            SOURCE_NOTE,
            "",
            "A file cannot contain its own checksum. The ZIP’s SHA-256 is on the website",
            "and in the bucket manifest, beside this archive.",
            "",
        ]
    )


def build_zip(readme_text: str, manifest_text: str) -> tuple[int, str]:
    dest = OUT / "shakespeare-complete.zip"
    with zipfile.ZipFile(dest, "w") as archive:
        def add(name: str, data: bytes) -> None:
            info = zipfile.ZipInfo(f"shakespeare-complete/{name}", (2026, 12, 18, 0, 0, 0))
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
        f'<p class="kicker">V-06 · Volume {esc(roman)} of IV</p>'
        f"<h1>{esc(title)}</h1>"
        f"<p>{count} works · William Shakespeare · U.S. public domain, pre-1931</p>"
        "</section>"
    )


def contents(works: list[dict], title: str) -> str:
    items = "".join(
        f'<li><a href="#{esc(work["slug"])}">{esc(work["title"])}</a></li>' for work in works
    )
    return (
        '<nav class="toc">'
        f'<p class="toc-kicker">V-06 · {esc(title)}</p>'
        "<h2>Contents</h2>"
        f"<ol>{items}</ol></nav>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Shakespeare collection PDFs and ZIP.")
    parser.add_argument("--only", default="", help="Comma-separated slugs. Skips omnibus, ZIP, and the manifest.")
    parser.add_argument("--stub", action="store_true", help="Write a zeroed manifest and stop.")
    parser.add_argument("--skip-omnibus", action="store_true")
    parser.add_argument("--skip-zip", action="store_true")
    args = parser.parse_args()

    index = load_index()
    generated = "2026-12-18"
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
        print(f"[{number:02d}/{len(selected)}] {slug:32} {pages:4} pp  {size/1024:7.0f} KB  {time.time()-tick:5.1f}s")

    if wanted:
        print(f"partial run, {time.time()-started:.0f}s. Manifest left unchanged.")
        return

    payload = manifest_skeleton(index, generated)
    payload["works"] = [records[work["slug"]] for work in index]

    if not args.skip_omnibus:
        for shelf, title, filename, roman, count in VOLUMES:
            tick = time.time()
            group = [work for work in index if work["shelf"] == shelf]
            chunks = [divider(title, roman, len(group)), contents(group, title)]
            for index_in_volume, meta in enumerate(group):
                work = load_work(meta["slug"])
                klass = "work first" if index_in_volume == 0 else "work"
                chunks.append(f'<article class="{klass}">{render_work(work, title)}</article>')
            html = shell(f"{title} — Shakespeare", "".join(chunks))
            pages, size, digest = render_pdf(html, OMNI_DIR / filename, styles)
            for volume in payload["omnibus"]:
                if volume["id"] == shelf:
                    volume["pages"] = pages
                    volume["bytes"] = size
                    volume["sha256"] = digest
                    volume["works"] = len(group)
            print(f"[omnibus] {filename:32} {pages:4} pp  {size/1024/1024:5.1f} MB  {time.time()-tick:5.1f}s")

    manifest_text = json.dumps(payload, indent=2) + "\n"
    if not args.skip_zip:
        zip_bytes, zip_sha = build_zip(readme(generated, len(index)), manifest_text)
        payload["zip"]["bytes"] = zip_bytes
        payload["zip"]["sha256"] = zip_sha
        print(f"[zip] shakespeare-complete.zip  {zip_bytes/1024/1024:.1f} MB  {zip_sha[:16]}")

    write_manifest(payload)
    print(f"done in {time.time()-started:.0f}s")


if __name__ == "__main__":
    main()
