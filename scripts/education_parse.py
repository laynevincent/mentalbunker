#!/usr/bin/env python3
"""Parse all 20 works for the Mental Bunker Education & Curriculum Vault shelf.

Reads raw pre-1931 U.S. public-domain sources from SOURCES_DIR (default
/workspace/mental-bunker/edu-curriculum/sources), strips all Project Gutenberg
boilerplate, normalizes HTML and TeX editions to clean prose and Unicode math,
and writes:

  src/data/collections/education-curriculum/collection.json
  src/data/collections/education-curriculum/index.json
  src/data/collections/education-curriculum/works/<slug>.json
"""

from __future__ import annotations

import html as html_mod
import json
import os
import re
from html.parser import HTMLParser
from pathlib import Path

from education_notes import (
    COLLECTION_CANON_NOTE,
    COLLECTION_DATA_DIR,
    COLLECTION_GUIDE_ID,
    COLLECTION_ID,
    COLLECTION_PREFIX,
    COLLECTION_SLUG,
    COLLECTION_SOURCE_NOTE,
    COLLECTION_SUMMARY,
    COLLECTION_TITLE,
    COLLECTION_WHY,
    COLLECTION_ZIP,
    ROADMAP_SECTIONS,
    SHELVES,
    UPDATED,
    WORKS_META,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "data" / "collections" / COLLECTION_DATA_DIR
WORKS_DIR = OUT_DIR / "works"
SOURCES_DIR = Path(os.environ.get("EDU_SOURCES_DIR", "/workspace/mental-bunker/edu-curriculum/sources"))


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:48] or "section"


def strip_gutenberg_txt(raw: str) -> str:
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    start_m = re.search(r"\*{3}\s*START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\*{3}", raw, re.I)
    if start_m:
        raw = raw[start_m.end():]
    end_m = re.search(r"\*{3}\s*END OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\*{3}", raw, re.I)
    if end_m:
        raw = raw[:end_m.start()]
    lines = raw.split("\n")
    idx = 0
    while idx < min(len(lines), 80):
        line = lines[idx].strip()
        if not line:
            idx += 1
            continue
        if re.match(r"^(Produced by|E-text prepared by|Updated editions will replace|Transcriber.?s [Nn]ote)", line, re.I):
            while idx < len(lines) and lines[idx].strip():
                idx += 1
            continue
        break
    body = "\n".join(lines[idx:])
    body = re.sub(r"\n+End of (?:the )?Project Gutenberg.*$", "", body, flags=re.S | re.I)
    body = re.sub(r"\[Illustration[^\]]*\]", "", body, flags=re.I)
    return body.strip()


HEADING_PATTERNS = [
    re.compile(r"^(?:BOOK|PART|CHAPTER|LECTURE|LESSON|SECTION|ARTICLE|LETTER|SOPHISM)\s+[IVXLCDM0-9]+\b.*", re.I),
    re.compile(r"^(?:PREFACE|INTRODUCTION|PROLOGUE|EPILOGUE|APPENDIX|CONTENTS|TABLE OF CONTENTS)\.?$", re.I),
    re.compile(r"^[IVXLCDM]+\.\s+[A-Z][A-Za-z0-9 ,;:'\-]{2,80}$"),
]


def is_heading_line(line: str) -> bool:
    s = line.strip()
    if not s or len(s) > 95:
        return False
    for pat in HEADING_PATTERNS:
        if pat.match(s):
            return True
    return False


def clean_paragraph(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\[(?:Pg|Page)\s*\d+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_txt_to_sections(raw: str, work_title: str) -> list[dict]:
    body = strip_gutenberg_txt(raw)
    raw_paras = re.split(r"\n\s*\n+", body)
    sections: list[dict] = []
    current_label = "Opening"
    current_blocks: list[dict] = []
    para_buf: list[str] = []

    def flush_paras():
        nonlocal para_buf
        if para_buf:
            current_blocks.append({"type": "prose", "paragraphs": para_buf})
            para_buf = []

    def flush_section():
        nonlocal current_blocks
        flush_paras()
        if current_blocks:
            sections.append({"label": current_label, "blocks": current_blocks})
            current_blocks = []

    for chunk in raw_paras:
        lines = [ln.strip() for ln in chunk.split("\n") if ln.strip()]
        if not lines:
            continue
        first = lines[0]
        joined_check = " ".join(lines)
        if re.search(r"Project Gutenberg|gutenberg\.org|Distributed Proofreaders|Transcriber.?s Note", joined_check, re.I):
            continue
        if len(lines) <= 2 and is_heading_line(first):
            heading_text = clean_paragraph(" ".join(lines))
            if re.match(r"^(?:BOOK|PART|CHAPTER|LECTURE|PREFACE|INTRODUCTION|PROLOGUE|EPILOGUE|APPENDIX|SOPHISM|SECTION|LESSON|[IVXLCDM]+\.)\b", heading_text, re.I):
                flush_section()
                current_label = heading_text[:72]
            else:
                flush_paras()
                current_blocks.append({"type": "heading", "text": heading_text})
            continue
        p = clean_paragraph(" ".join(lines))
        if p:
            para_buf.append(p)

    flush_section()
    return consolidate_sections(sections, work_title)


class CleanHTMLParser(HTMLParser):
    """Extract clean headings and paragraphs from Project Gutenberg HTML books."""

    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.skip_depth = 0
        self.skip_tags = {"script", "style", "head", "nav"}
        self.current_tag = None
        self.buf: list[str] = []
        self.items: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID_TAGS:
            if tag == "br" and self.current_tag:
                self.buf.append(" ")
            return
        if tag in self.skip_tags:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return
        if tag in ("h1", "h2", "h3", "h4", "p", "li"):
            self._flush()
            self.current_tag = tag
        elif tag == "sup" and self.current_tag:
            self.buf.append("^")
        elif tag == "sub" and self.current_tag:
            self.buf.append("_")

    def handle_endtag(self, tag):
        if tag in self.VOID_TAGS:
            return
        if tag in self.skip_tags:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth > 0:
            return
        if tag == self.current_tag:
            self._flush()
            self.current_tag = None

    def handle_data(self, data):
        if self.skip_depth > 0:
            return
        if self.current_tag:
            self.buf.append(data)

    def _flush(self):
        if not self.current_tag or not self.buf:
            self.buf = []
            return
        text = clean_paragraph(html_mod.unescape("".join(self.buf)))
        self.buf = []
        if not text:
            return
        if re.search(r"Project Gutenberg|gutenberg\.org|Distributed Proofreaders|Transcriber.?s Note", text, re.I):
            return
        self.items.append((self.current_tag, text))


def parse_html_to_sections(raw: str, work_title: str) -> list[dict]:
    # Strip pg-header and pg-footer sections cleanly
    raw = re.sub(r'<section[^>]*id="pg-(?:header|footer)"[^>]*>.*?</section>', "", raw, flags=re.S | re.I)
    raw = re.sub(r'<span[^>]*class="[^"]*pagenum[^"]*"[^>]*>.*?</span>', "", raw, flags=re.S | re.I)
    parser = CleanHTMLParser()
    parser.feed(raw)

    sections: list[dict] = []
    current_label = "Opening"
    current_blocks: list[dict] = []
    para_buf: list[str] = []

    def flush_paras():
        nonlocal para_buf
        if para_buf:
            current_blocks.append({"type": "prose", "paragraphs": para_buf})
            para_buf = []

    def flush_section():
        nonlocal current_blocks
        flush_paras()
        if current_blocks:
            sections.append({"label": current_label, "blocks": current_blocks})
            current_blocks = []

    for tag, text in parser.items:
        if tag in ("h1", "h2"):
            flush_section()
            current_label = text[:72]
        elif tag in ("h3", "h4"):
            flush_paras()
            current_blocks.append({"type": "heading", "text": text})
        else:
            para_buf.append(text)

    flush_section()
    return consolidate_sections(sections, work_title)


SUP_MAP = str.maketrans("0123456789+-=()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾")


def tex_math_to_unicode(expr: str) -> str:
    s = expr
    for _ in range(4):
        s = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
    replacements = [
        ("\\times", "×"),
        ("\\cdot", "·"),
        ("\\div", "÷"),
        ("\\pm", "±"),
        ("\\mp", "∓"),
        ("\\leq", "≤"),
        ("\\le", "≤"),
        ("\\geq", "≥"),
        ("\\ge", "≥"),
        ("\\neq", "≠"),
        ("\\ne", "≠"),
        ("\\approx", "≈"),
        ("\\infty", "∞"),
        ("\\alpha", "α"),
        ("\\beta", "β"),
        ("\\gamma", "γ"),
        ("\\delta", "δ"),
        ("\\theta", "θ"),
        ("\\pi", "π"),
        ("\\sigma", "σ"),
        ("\\Sigma", "Σ"),
        ("\\sum", "Σ"),
        ("\\int", "∫"),
        ("\\therefore", "∴"),
        ("\\because", "∵"),
        ("\\ldots", "…"),
        ("\\dots", "…"),
        ("\\quad", " "),
        ("\\qquad", " "),
        ("\\,", " "),
        ("\\;", " "),
        ("\\!", ""),
        ("\\left", ""),
        ("\\right", ""),
        ("\\mathrm", ""),
        ("\\text", ""),
        ("\\textbf", ""),
        ("\\textit", ""),
    ]
    for k, v in replacements:
        s = s.replace(k, v)
    s = re.sub(r"\^\{([0-9+-]+)\}", lambda m: m.group(1).translate(SUP_MAP), s)
    s = re.sub(r"\^([0-9])", lambda m: m.group(1).translate(SUP_MAP), s)
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    s = s.replace("{", "").replace("}", "").replace("&", " ")
    return re.sub(r"\s+", " ", s).strip()


def parse_tex_to_sections(raw: str, work_title: str) -> list[dict]:
    lines = []
    for line in raw.replace("\r\n", "\n").split("\n"):
        line = re.sub(r"(?<!\\)%.*$", "", line)
        lines.append(line)
    text = "\n".join(lines)
    m_start = re.search(r"\\begin\{document\}", text)
    if m_start:
        text = text[m_start.end():]
    m_end = re.search(r"\\end\{document\}", text)
    if m_end:
        text = text[:m_end.start()]
    text = re.sub(r"\\begin\{(?:figure|table|tikzpicture|verbatim)\*?\}.*?\\end\{(?:figure|table|tikzpicture|verbatim)\*?\}", "", text, flags=re.S)
    text = re.sub(r"\\begin\{(?:equation|align|eqnarray|gather|displaymath)\*?\}(.*?)\\end\{(?:equation|align|eqnarray|gather|displaymath)\*?\}",
                  lambda m: "\n\n" + tex_math_to_unicode(m.group(1)) + "\n\n", text, flags=re.S)
    text = re.sub(r"\\\[(.*?)\\\]", lambda m: "\n\n" + tex_math_to_unicode(m.group(1)) + "\n\n", text, flags=re.S)
    text = re.sub(r"\$\$(.*?)\$\$", lambda m: "\n\n" + tex_math_to_unicode(m.group(1)) + "\n\n", text, flags=re.S)
    text = re.sub(r"\$([^$]+)\$", lambda m: tex_math_to_unicode(m.group(1)), text)

    text = re.sub(r"\\(?:chapter|Chapter)\*?(?:\[[^\]]*\])?\{([^}]+)\}", r"\n\n@@SECT@@\1@@END@@\n\n", text)
    text = re.sub(r"\\(?:section|Section)\*?(?:\[[^\]]*\])?\{([^}]+)\}", r"\n\n@@SUB@@\1@@END@@\n\n", text)
    text = re.sub(r"\\(?:subsection|subsubsection)\*?(?:\[[^\]]*\])?\{([^}]+)\}", r"\n\n@@SUB@@\1@@END@@\n\n", text)

    for _ in range(3):
        text = re.sub(r"\\(?:emph|textit|textbf|textsc|textrm|textsf|underline|Title|SectionTitle|ChapterTitle)\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\footnote\{([^{}]+)\}", r" (Note: \1)", text)
    text = re.sub(r"\\item\b", "\n\n• ", text)
    text = re.sub(r"\\(?:begin|end)\{[^}]+\}(?:\[[^\]]*\])?", "\n\n", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", text)
    text = text.replace(chr(96) * 2, "“").replace("''", "”").replace("---", "—").replace("--", "–").replace("~", " ")
    text = text.replace("{", "").replace("}", "").replace("\\", " ")

    raw_paras = re.split(r"\n\s*\n+", text)
    sections: list[dict] = []
    current_label = "Opening"
    current_blocks: list[dict] = []
    para_buf: list[str] = []

    def flush_paras():
        nonlocal para_buf
        if para_buf:
            current_blocks.append({"type": "prose", "paragraphs": para_buf})
            para_buf = []

    def flush_section():
        nonlocal current_blocks
        flush_paras()
        if current_blocks:
            sections.append({"label": current_label, "blocks": current_blocks})
            current_blocks = []

    for chunk in raw_paras:
        s = clean_paragraph(chunk)
        if not s:
            continue
        if re.search(r"Project Gutenberg|gutenberg\.org|Distributed Proofreaders|Transcriber.?s Note", s, re.I):
            continue
        m_sect = re.match(r"@@SECT@@(.*?)@@END@@", s)
        if m_sect:
            flush_section()
            current_label = clean_paragraph(m_sect.group(1))[:72] or "Chapter"
            continue
        m_sub = re.match(r"@@SUB@@(.*?)@@END@@", s)
        if m_sub:
            flush_paras()
            sub = clean_paragraph(m_sub.group(1))
            if sub:
                current_blocks.append({"type": "heading", "text": sub})
            continue
        para_buf.append(s)

    flush_section()
    return consolidate_sections(sections, work_title)


def consolidate_sections(sections: list[dict], work_title: str, max_sections: int = 24) -> list[dict]:
    cleaned = [s for s in sections if s["blocks"]]
    if not cleaned:
        return [{"id": "text", "label": work_title, "blocks": []}]

    if len(cleaned) > max_sections:
        group_size = (len(cleaned) + max_sections - 1) // max_sections
        grouped = []
        for i in range(0, len(cleaned), group_size):
            chunk = cleaned[i:i + group_size]
            first_lbl = chunk[0]["label"]
            last_lbl = chunk[-1]["label"]
            label = first_lbl if len(chunk) == 1 else f"{first_lbl[:28]} – {last_lbl[:28]}"
            blocks = []
            for sub in chunk:
                blocks.append({"type": "heading", "text": sub["label"]})
                blocks.extend(sub["blocks"])
            grouped.append({"label": label, "blocks": blocks})
        cleaned = grouped

    used: set[str] = set()
    out = []
    for i, sec in enumerate(cleaned, start=1):
        base = slugify(sec["label"])
        sid = base if base not in used else f"{base}-{i}"
        used.add(sid)
        out.append({"id": sid, "label": sec["label"], "blocks": sec["blocks"]})
    return out


def count_words(sections: list[dict]) -> int:
    total = 0
    for sec in sections:
        for b in sec.get("blocks", []):
            if b["type"] == "prose":
                for p in b["paragraphs"]:
                    total += len(p.split())
            elif b["type"] in ("heading", "note", "meta"):
                total += len(b.get("text", "").split())
    return total


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WORKS_DIR.mkdir(parents=True, exist_ok=True)

    collection_json = {
        "id": COLLECTION_ID,
        "slug": COLLECTION_SLUG,
        "guideId": COLLECTION_GUIDE_ID,
        "title": COLLECTION_TITLE,
        "category": "foundational-science",
        "dataDir": COLLECTION_DATA_DIR,
        "summary": COLLECTION_SUMMARY,
        "why": COLLECTION_WHY,
        "canonNote": COLLECTION_CANON_NOTE,
        "sourceNote": COLLECTION_SOURCE_NOTE,
        "provenance": "us-public-domain-pre-1931",
        "updated": UPDATED,
        "hubSubtitle": "Foundations → Intermediate → Advanced · 20 works · Web + print-ready PDF",
        "zipLabel": f"Download {COLLECTION_GUIDE_ID} Education & Curriculum (ZIP)",
        "zipNote": "20 individual US Letter PDFs, a README, and a manifest. Omnibus volumes are separate downloads below.",
        "files": {
            "prefix": COLLECTION_PREFIX,
            "zip": COLLECTION_ZIP,
            "omnibus": {
                "foundations": "education-vol-1-foundations.pdf",
                "intermediate": "education-vol-2-intermediate.pdf",
                "advanced": "education-vol-3-advanced.pdf",
            },
        },
        "shelves": SHELVES,
    }
    (OUT_DIR / "collection.json").write_text(json.dumps(collection_json, indent=2) + "\n", encoding="utf-8")

    index_works = []
    boilerplate_hits = 0
    for order, meta in enumerate(WORKS_META, start=1):
        slug = meta["slug"]
        if meta["source_file"] is None:
            sections = ROADMAP_SECTIONS
        else:
            src_path = SOURCES_DIR / meta["source_file"]
            raw = src_path.read_text(encoding="utf-8", errors="replace")
            if meta["source_file"].endswith(".html"):
                sections = parse_html_to_sections(raw, meta["title"])
            elif meta["source_file"].endswith(".tex"):
                sections = parse_tex_to_sections(raw, meta["title"])
            else:
                sections = parse_txt_to_sections(raw, meta["title"])

        words = count_words(sections)
        work_doc = {
            "slug": slug,
            "title": meta["title"],
            "fullTitle": meta["fullTitle"],
            "kind": meta["kind"],
            "shelf": meta["shelf"],
            "order": order,
            "author": meta["author"],
            "date": meta["date"],
            "byline": meta["byline"],
            "provenance": meta["provenance"],
            "why": meta["why"],
            "sourceNote": meta["sourceNote"],
            "searchAliases": meta.get("searchAliases", []),
            "sections": sections,
        }
        out_text = json.dumps(work_doc, indent=2) + "\n"
        body_str = json.dumps(sections)
        if re.search(r"START OF (?:THE|THIS) PROJECT GUTENBERG|Gutenberg Literary Archive Foundation|www\.gutenberg\.org/license", body_str, re.I):
            boilerplate_hits += 1
            print(f"WARNING: Gutenberg boilerplate detected in {slug}!")

        (WORKS_DIR / f"{slug}.json").write_text(out_text, encoding="utf-8")
        index_works.append({
            "slug": slug,
            "title": meta["title"],
            "fullTitle": meta["fullTitle"],
            "kind": meta["kind"],
            "shelf": meta["shelf"],
            "order": order,
            "words": words,
            "sections": [s["label"] for s in sections],
            "author": meta["author"],
            "date": meta["date"],
        })
        print(f"[{order:02d}/{len(WORKS_META)}] {slug:38s} | {meta['shelf']:12s} | {len(sections):2d} sections | {words:7,d} words")

    index_payload = {
        "collectionId": COLLECTION_ID,
        "workCount": len(index_works),
        "works": index_works,
    }
    (OUT_DIR / "index.json").write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nParsed {len(index_works)} works cleanly. Boilerplate hits: {boilerplate_hits}")


if __name__ == "__main__":
    main()
