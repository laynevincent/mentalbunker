#!/usr/bin/env python3
"""Build print-ready Mental Bunker PDFs with WeasyPrint.

Reads MDX guides from src/content/guides, renders the same components the
site uses (Procedure, Step, Caution, Warning, Tip, QuickRef, Checklist,
Schematic, Lede, Why, Document), and writes US Letter PDFs to public/pdfs.
Cloudflare Pages serves those files as static assets, so the Pages build
does not need Python.

Optional environment variable PUBLIC_PDF_BASE_URL is not used here — it is
read by the Astro site when it links to the finished files. This script
always writes the PDFs next to the site, under public/pdfs/.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import frontmatter
import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "src" / "content" / "guides"
FIGURES = GUIDES / "figures"
OUT = ROOT / "public" / "pdfs"
THEME = ROOT / "src" / "styles" / "theme.css"
PRINT = ROOT / "scripts" / "print.css"

KNOWN = {
    "Procedure",
    "Step",
    "Caution",
    "Warning",
    "Tip",
    "QuickRef",
    "Checklist",
    "Schematic",
    "Lede",
    "Why",
    "Document",
}

WARN_SVG = (
    '<svg class="warn-ico" width="12" height="12" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2.2" aria-hidden="true">'
    '<path d="M12 3 22 21H2L12 3z"></path><path d="M12 10v5M12 17.5v.5"></path></svg>'
)
TAG = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9]*)\b([^<>]*?)(/?)>", re.S)
ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')

MD = markdown.Markdown(extensions=["extra", "sane_lists", "toc"])


class Node:
    def __init__(self, kind: str, **kwargs: object) -> None:
        self.kind = kind
        self.text = str(kwargs.get("text", ""))
        self.name = str(kwargs.get("name", ""))
        self.attrs = dict(kwargs.get("attrs") or {})
        self.inner = str(kwargs.get("inner", ""))
        self.children = list(kwargs.get("children") or [])


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def parse_attrs(raw: str) -> dict[str, str]:
    return {match.group(1): match.group(2) for match in ATTR.finditer(raw)}


def find_close(text: str, start: int, name: str) -> tuple[str, int]:
    depth = 1
    for match in TAG.finditer(text, start):
        tag = match.group(2)
        if tag != name:
            continue
        closing = match.group(1) == "/"
        self_closing = match.group(4) == "/"
        if self_closing:
            continue
        if closing:
            depth -= 1
            if depth == 0:
                return text[start : match.start()], match.end()
        else:
            depth += 1
    raise ValueError(f"Unclosed <{name}>")


def tokenize(text: str) -> list[Node]:
    nodes: list[Node] = []
    index = 0
    while index < len(text):
        match = TAG.search(text, index)
        if not match:
            nodes.append(Node("text", text=text[index:]))
            break
        name = match.group(2)
        if name not in KNOWN or match.group(1) == "/":
            nodes.append(Node("text", text=text[index : match.end()]))
            index = match.end()
            continue
        if match.start() > index:
            nodes.append(Node("text", text=text[index : match.start()]))
        attrs = parse_attrs(match.group(3))
        self_closing = match.group(4) == "/" or name == "Schematic"
        if self_closing:
            nodes.append(Node("el", name=name, attrs=attrs, inner="", children=[]))
            index = match.end()
            continue
        inner, end = find_close(text, match.end(), name)
        nodes.append(
            Node("el", name=name, attrs=attrs, inner=inner, children=tokenize(inner))
        )
        index = end
    return nodes


def md(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return ""
    MD.reset()
    return MD.convert(stripped)


def md_inline(text: str) -> str:
    rendered = md(text)
    match = re.fullmatch(r"<p>(.*)</p>", rendered, re.S)
    return match.group(1) if match else rendered


def render_nodes(nodes: list[Node]) -> str:
    pieces: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            pieces.append(md("".join(buffer)))
            buffer.clear()

    for node in nodes:
        if node.kind == "text":
            buffer.append(node.text)
        else:
            flush()
            pieces.append(render_el(node))
    flush()
    return "".join(pieces)


def render_inner(node: Node) -> str:
    if any(child.kind == "el" for child in node.children):
        return render_nodes(node.children)
    return md(node.inner)


def callout(label: str, title: str, inner: str, kind: str, stripe: bool) -> str:
    title_html = f'<p class="callout-title">{esc(title)}</p>' if title else ""
    stripe_html = '<div class="callout-stripe"></div>' if stripe else ""
    return (
        f'<aside class="callout {kind}"><div class="callout-label">{label}</div>'
        f'<div class="callout-body">{title_html}{inner}</div>{stripe_html}</aside>'
    )


def render_el(node: Node) -> str:
    name = node.name
    if name == "Document":
        return f'<div class="legal-text">{node.inner.strip()}</div>'
    if name == "Why":
        title = esc(node.attrs.get("title") or "Why this still matters")
        return (
            '<section class="why"><div class="blk-h"><span class="n">Wing 2</span>'
            f"<h3>{title}</h3></div><div class=\"why-body\">{md(node.inner)}</div></section>"
        )
    if name == "Lede":
        main: list[str] = []
        side: list[str] = []
        for child in node.children:
            if child.kind == "el" and child.attrs.get("slot") == "figure":
                side.append(render_el(child))
            elif child.kind == "el":
                main.append(render_el(child))
            elif child.text.strip():
                main.append(md(child.text))
        return (
            '<div class="lede-grid"><div class="lede-main">'
            + "".join(main)
            + '</div><div class="lede-side">'
            + "".join(side)
            + "</div></div>"
        )
    if name == "Procedure":
        steps = []
        for child in node.children:
            if child.kind == "el":
                steps.append(render_el(child))
            elif child.text.strip():
                steps.append(md(child.text))
        return (
            '<section class="procedure"><div class="blk-h"><span class="n">'
            f'{esc(node.attrs.get("id", ""))}</span><h3>{esc(node.attrs.get("title", ""))}</h3></div>'
            f'<div class="steps">{"".join(steps)}</div></section>'
        )
    if name == "Step":
        return (
            '<div class="step"><div class="step-num" aria-hidden="true"></div>'
            f'<div class="step-tx"><strong>{esc(node.attrs.get("title", ""))}</strong> '
            f"{md_inline(node.inner)}</div></div>"
        )
    if name == "Caution":
        title = node.attrs.get("title")
        strong = f"<strong>{esc(title)}</strong> " if title else ""
        return (
            '<aside class="caution"><div class="caution-label">'
            '<svg class="warn-ico" width="14" height="14" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2.2" aria-hidden="true">'
            '<path d="M12 3 22 21H2L12 3z"></path><path d="M12 10v5M12 17.5v.5"></path></svg>'
            f'Caution</div><div class="caution-body">{strong}{md_inline(node.inner)}</div>'
            '<div class="caution-stripe"></div></aside>'
        )
    if name == "Warning":
        return callout(
            f"{WARN_SVG} Safety Warning",
            node.attrs.get("title", ""),
            render_inner(node),
            "warning",
            True,
        )
    if name == "Tip":
        return callout("Tip", node.attrs.get("title", ""), render_inner(node), "tip", False)
    if name == "QuickRef":
        body = render_inner(node)
        return (
            '<section class="quickref"><div class="blk-h"><span class="n">Quick Ref</span>'
            f'<h3>{esc(node.attrs.get("title", ""))}</h3></div>'
            f'<div class="quickref-body">{body}</div></section>'
        )
    if name == "Checklist":
        title = node.attrs.get("title") or "Materials and tools"
        body = render_inner(node)
        return (
            '<aside class="checklist"><div class="blk-h"><span class="n">Checklist</span>'
            f"<h3>{esc(title)}</h3></div><div class=\"checklist-body\">{body}</div></aside>"
        )
    if name == "Schematic":
        src = node.attrs.get("src", "")
        svg_path = FIGURES / src
        if not svg_path.is_file():
            raise FileNotFoundError(svg_path)
        svg = svg_path.read_text(encoding="utf-8").strip()
        caption = node.attrs.get("caption", "")
        caption_html = f"<figcaption>{esc(caption)}</figcaption>" if caption else ""
        return (
            '<figure class="schematic"><div class="schematic-hd"><span>'
            f'{esc(node.attrs.get("title", ""))}</span><span>{esc(node.attrs.get("sheetId", ""))}</span></div>'
            f'<div class="schematic-svg">{svg}</div>{caption_html}</figure>'
        )
    raise ValueError(f"No print renderer for <{name}>")


PROVENANCE = {
    "original": "100% Original",
    "us-public-domain-pre-1931": "U.S. Public Domain · Pre-1931",
    "us-gov-public-domain": "U.S. Government Public Domain",
    "open-license": "Open License",
}


def strip_imports(text: str) -> str:
    return re.sub(r"(?m)^import\s+.+\n", "", text)


def spec_cells(meta: dict) -> list[tuple[str, str]]:
    cells = [("Tools", ", ".join(meta.get("tools") or [])), ("Time", str(meta.get("timeEstimate", "")))]
    if meta.get("skill"):
        cells.append(("Skill", str(meta["skill"])))
    if meta.get("people"):
        cells.append(("People", str(meta["people"])))
    for spec in meta.get("specs") or []:
        cells.append((str(spec["label"]), str(spec["value"])))
    return cells


def render_document(meta: dict, body_html: str) -> str:
    guide_id = str(meta["guideId"])
    title = str(meta["title"])
    label = str(meta.get("printLabel") or f"{guide_id}  ·  {title}")
    subtitle = meta.get("subtitle")
    sub_html = f'<span class="doc-sub">{esc(subtitle)}</span>' if subtitle else ""
    provenance = PROVENANCE.get(str(meta.get("copyrightProvenance")), "")
    cells = spec_cells(meta)
    cells_html = "".join(
        f'<div><div class="k">{esc(label_)}</div><div class="v">{esc(value)}</div></div>'
        for label_, value in cells
    )
    updated = meta.get("updatedDate")
    updated_text = updated.isoformat() if hasattr(updated, "isoformat") else str(updated)
    if hasattr(updated, "strftime"):
        updated_text = updated.strftime("%Y-%m-%d")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{esc(guide_id)} {esc(title)}</title>
  <link rel="stylesheet" href="{THEME.as_uri()}">
  <link rel="stylesheet" href="{PRINT.as_uri()}">
</head>
<body>
  <p class="run-head">{esc(label)}</p>
  <p class="run-foot">{esc(guide_id)} · {esc(provenance)}</p>
  <article>
    <p class="doc-kicker">{esc(guide_id)} · Rev {esc(meta.get("revision", ""))} · {esc(provenance)}</p>
    <h1 class="doc-title">{esc(title)}{sub_html}</h1>
    <p class="tags"><b>{esc(guide_id)}</b> · Print-ready · US Letter</p>
    <div class="specbar" style="--spec-cols:{len(cells)}">{cells_html}</div>
    <div class="sheet-body">{body_html}</div>
    <footer class="source">
      <div class="k">{esc(provenance)} · Updated {esc(updated_text)}</div>
      <p>{esc(meta.get("sourceNote", ""))}</p>
    </footer>
  </article>
</body>
</html>
"""


def build_one(path: Path) -> dict:
    post = frontmatter.load(path)
    meta = post.metadata
    filename = str(meta["pdfFilename"])
    body = strip_imports(post.content)
    body_html = render_nodes(tokenize(body))
    document = HTML(string=render_document(meta, body_html), base_url=str(ROOT)).render()
    target = OUT / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    document.write_pdf(target)
    record = {
        "bytes": target.stat().st_size,
        "pages": len(document.pages),
        "guideId": meta["guideId"],
        "title": meta["title"],
    }
    print(f"{meta['guideId']}  {target.relative_to(ROOT)}  {record['pages']} pages  {record['bytes']} bytes")
    return record


def main() -> int:
    paths = sorted(GUIDES.glob("*.mdx"))
    if not paths:
        print("No guides found in src/content/guides", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}
    for path in paths:
        record = build_one(path)
        manifest[str(frontmatter.load(path).metadata["pdfFilename"])] = record
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(manifest)} PDF(s) and public/pdfs/manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
