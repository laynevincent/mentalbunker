#!/usr/bin/env python3
"""Build print-ready V-09 & V-10 World History PDFs, offline ZIPs, and manifests.

Writes into dist-collections/<prefix>/:
  pdfs/<slug>.pdf
  <prefix>-complete.zip
  manifest.json

Also refreshes src/data/collections/<prefix>-manifest.json.
"""

from __future__ import annotations

import concurrent.futures
import datetime
import hashlib
import json
import os
import time
import zipfile
from pathlib import Path

from pypdf import PdfReader
from weasyprint import CSS, HTML

BASE = Path("/workspace/mental-bunker/world-history")
REPO_FILES = BASE / "repo-files"
FONTS_DIR = BASE / "fonts"
DIST_BASE = BASE / "dist-collections"
CSS_SRC = REPO_FILES / "scripts" / "world-history-print.css"

TARGETS = ["world-history-standard", "world-history-alternate"]


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_inline(text: str) -> str:
    import re
    s = esc(text)
    s = re.sub(r"_([^_]+)_", r"<em>\1</em>", s)
    return s


def build_work_html(col: dict, work: dict) -> str:
    guide_id = col["guideId"]
    subtitle = work.get("fullTitle") or ""
    sub = f'<p class="sub">{esc(subtitle)}</p>' if subtitle and subtitle != work["title"] else ""
    byline = work.get("byline") or ""
    by = f'<p class="by">{esc(byline)}</p>' if byline else ""

    why_ps = "".join(f"<p>{esc(p)}</p>" for p in (work.get("why") or []))
    why_block = f'<section class="why"><h2>Why this still matters</h2>{why_ps}</section>' if why_ps else ""

    sec_chunks = []
    for sec in work.get("sections") or []:
        b_chunks = []
        for b in sec.get("blocks") or []:
            kind = b.get("type")
            if kind == "heading":
                b_chunks.append(f'<h3>{esc(b.get("text", ""))}</h3>')
            elif kind == "prose":
                for p in b.get("paragraphs") or []:
                    b_chunks.append(f'<p class="prose">{render_inline(p)}</p>')
        sec_chunks.append(
            f'<section class="section" id="{esc(sec["id"])}">'
            f'<h2>{esc(sec["label"])}</h2>'
            f'{"".join(b_chunks)}'
            f"</section>"
        )

    source_note = work.get("sourceNote") or col.get("sourceNote") or ""
    colophon = (
        '<footer class="colophon">'
        "<h2>Edition &amp; Provenance</h2>"
        f"<p>{esc(source_note)}</p>"
        f'<p>Mental Bunker · {esc(guide_id)} · {esc(col["title"])} · https://mentalbunker.com/vault/{esc(col["slug"])}/{esc(work["slug"])}/</p>'
        "</footer>"
    )

    run_head = f'<span class="run-head">{esc(guide_id)}  ·  {esc(work["title"])}</span>'

    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{esc(work['title'])} — Mental Bunker {esc(guide_id)}</title>"
        "</head><body>"
        f"{run_head}"
        '<header class="title-block">'
        f'<p class="kicker">Mental Bunker · {esc(guide_id)} · {esc(col["title"])}</p>'
        f'<h1>{esc(work["title"])}</h1>'
        f"{sub}{by}"
        "</header>"
        f"{why_block}"
        f'{"".join(sec_chunks)}'
        f"{colophon}"
        "</body></html>"
    )


def render_one_pdf(args: tuple[str, str, str, str]) -> dict:
    col_json_path, work_json_path, pdf_out_path, css_text = args
    t0 = time.time()
    col = json.loads(Path(col_json_path).read_text(encoding="utf-8"))
    work = json.loads(Path(work_json_path).read_text(encoding="utf-8"))
    html_str = build_work_html(col, work)
    out = Path(pdf_out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html_str, base_url=str(FONTS_DIR)).write_pdf(
        str(out),
        stylesheets=[CSS(string=css_text, base_url=str(FONTS_DIR))],
    )
    data = out.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    pages = len(PdfReader(str(out)).pages)
    dt = time.time() - t0
    return {
        "slug": work["slug"],
        "title": work["title"],
        "shelf": work["shelf"],
        "filename": out.name,
        "bytes": len(data),
        "pages": pages,
        "sha256": sha,
        "seconds": round(dt, 1),
    }


def main() -> None:
    css_text = CSS_SRC.read_text(encoding="utf-8").replace("../src/fonts/", "./")
    today = datetime.date.today().isoformat()

    for prefix in TARGETS:
        data_dir = REPO_FILES / "src" / "data" / "collections" / prefix
        col = json.loads((data_dir / "collection.json").read_text(encoding="utf-8"))
        idx = json.loads((data_dir / "index.json").read_text(encoding="utf-8"))
        out_dir = DIST_BASE / prefix
        pdf_dir = out_dir / "pdfs"
        pdf_dir.mkdir(parents=True, exist_ok=True)

        tasks = []
        for w in idx["works"]:
            tasks.append((
                str(data_dir / "collection.json"),
                str(data_dir / "works" / f"{w['slug']}.json"),
                str(pdf_dir / f"{w['slug']}.pdf"),
                css_text,
            ))

        print(f"=== Building {col['guideId']} ({prefix}): {len(tasks)} PDFs ===")
        results_by_slug: dict[str, dict] = {}
        with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
            for r in pool.map(render_one_pdf, tasks):
                results_by_slug[r["slug"]] = r
                print(f"  OK {r['filename']:48s} | {r['pages']:4d} pp | {r['bytes']/1024/1024:5.2f} MB | {r['seconds']:5.1f}s")

        manifest_works = []
        for w in idx["works"]:
            r = results_by_slug[w["slug"]]
            manifest_works.append({
                "slug": r["slug"],
                "title": r["title"],
                "shelf": r["shelf"],
                "filename": r["filename"],
                "bytes": r["bytes"],
                "pages": r["pages"],
                "sha256": r["sha256"],
            })

        # Build README.txt + collection ZIP
        readme_lines = [
            f"Mental Bunker — {col['guideId']}: {col['title']}",
            "=" * 64,
            "",
            col["summary"],
            "",
            f"Works included: {len(manifest_works)} print-ready US Letter PDFs",
            f"Generated: {today}",
            f"Web edition: https://mentalbunker.com/vault/{col['slug']}/",
            "",
            "Provenance: " + col["sourceNote"],
            "",
            "Files:",
        ]
        for mw in manifest_works:
            readme_lines.append(f"  - pdfs/{mw['filename']} ({mw['pages']} pages, {mw['bytes']:,} bytes)")
        readme_text = "\n".join(readme_lines) + "\n"

        zip_name = col["files"]["zip"]
        zip_path = out_dir / zip_name

        # Build manifest (placeholder zip first, then finalize after zip)
        manifest = {
            "collectionId": col["id"],
            "slug": col["slug"],
            "title": col["title"],
            "generated": today,
            "workCount": len(manifest_works),
            "zip": {
                "filename": zip_name,
                "bytes": 0,
                "sha256": "",
                "contents": f"README.txt, manifest.json, and pdfs/ — {len(manifest_works)} print-ready US Letter PDFs.",
            },
            "omnibus": [],
            "works": manifest_works,
        }

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.writestr("README.txt", readme_text)
            zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
            for mw in manifest_works:
                zf.write(pdf_dir / mw["filename"], arcname=f"pdfs/{mw['filename']}")

        zip_bytes = zip_path.read_bytes()
        zip_sha = hashlib.sha256(zip_bytes).hexdigest()
        manifest["zip"]["bytes"] = len(zip_bytes)
        manifest["zip"]["sha256"] = zip_sha

        manifest_json = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
        (out_dir / "manifest.json").write_text(manifest_json, encoding="utf-8")
        (REPO_FILES / "src" / "data" / "collections" / f"{prefix}-manifest.json").write_text(manifest_json, encoding="utf-8")

        total_pdf_bytes = sum(m["bytes"] for m in manifest_works)
        print(
            f"==> {col['guideId']} DONE: {len(manifest_works)} PDFs ({total_pdf_bytes/1024/1024:.2f} MB), "
            f"ZIP {len(zip_bytes)/1024/1024:.2f} MB, SHA-256={zip_sha}\n"
        )


if __name__ == "__main__":
    main()
