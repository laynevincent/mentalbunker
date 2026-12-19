#!/usr/bin/env python3
"""Fetch and parse V-07 source texts into per-work JSON.

Writes:
  src/data/collections/us-foundational-documents/works/<slug>.json
  src/data/collections/us-foundational-documents/index.json
  src/data/collections/us-foundational-documents/collection.json

  python3 scripts/foundational_parse.py
"""

from __future__ import annotations

import html as html_lib
import json
import re
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from foundational_notes import (
    COLLECTION_CANON,
    COLLECTION_SOURCE,
    COLLECTION_WHY,
    CORE,
    federalist_why,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "collections" / "us-foundational-documents"
WORKS = DATA / "works"
CACHE = Path("/tmp/v07-sources")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

SOURCES = {
    "declaration.html": "https://www.archives.gov/founding-docs/declaration-transcript",
    "constitution.html": "https://www.archives.gov/founding-docs/constitution-transcript",
    "bill-of-rights.html": "https://www.archives.gov/founding-docs/bill-of-rights-transcript",
    "amendments.html": "https://www.archives.gov/founding-docs/amendments-11-27",
    "articles.html": "https://www.archives.gov/milestone-documents/articles-of-confederation",
    "emancipation.html": "https://www.archives.gov/milestone-documents/emancipation-proclamation",
    "gutenberg_federalist.txt": "https://www.gutenberg.org/files/1404/1404-0.txt",
    "mayflower.html": "https://avalon.law.yale.edu/17th_century/mayflower.asp",
    "farewell.html": "https://avalon.law.yale.edu/18th_century/washing.asp",
    "magna.html": "https://avalon.law.yale.edu/medieval/magna.asp",
    "brutus01.txt": "https://constitution.org/1-Constitution/afp/brutus01.txt",
    "fedfar01.txt": "https://constitution.org/1-Constitution/afp/fedfar01.txt",
    "cato3.pdf": "https://csac.history.wisc.edu/wp-content/uploads/sites/1026/2024/04/DC3-01-03-03_Cato-III_25Oct87.pdf",
}


def fetch(name: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    dest = CACHE / name
    if dest.exists() and dest.stat().st_size > 500:
        return dest
    req = urllib.request.Request(SOURCES[name], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as response:
        dest.write_bytes(response.read())
    return dest


def unescape(text: str) -> str:
    text = html_lib.unescape(text)
    text = text.replace("\xa0", " ").replace("\u2009", " ")
    return re.sub(r"[ \t]+", " ", text).strip()


def unescape_keep_breaks(text: str) -> str:
    text = html_lib.unescape(text)
    text = text.replace("\xa0", " ").replace("\u2009", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


class BlockParser(HTMLParser):
    """Collect block-level text from Archives and Avalon pages."""

    BLOCK = {"p", "h1", "h2", "h3", "h4", "li", "blockquote"}

    def __init__(self) -> None:
        super().__init__()
        self.skip = 0
        self.blocks: list[tuple[str, str]] = []
        self.tag = ""
        self.buf: list[str] = []
        self.in_block = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "br":
            if not self.in_block:
                self.tag = "p"
                self.in_block = True
                self.buf = []
            self.buf.append("\n")
        if tag in self.BLOCK:
            self.flush()
            self.tag = tag
            self.in_block = True
            self.buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self.skip:
            self.skip -= 1
            return
        if tag in self.BLOCK and self.in_block and tag == self.tag:
            self.flush()

    def handle_data(self, data: str) -> None:
        if self.skip or not self.in_block:
            return
        self.buf.append(data)

    def flush(self) -> None:
        if not self.in_block:
            return
        raw = unescape_keep_breaks("".join(self.buf))
        if raw:
            self.blocks.append((self.tag, raw))
        self.in_block = False
        self.buf = []
        self.tag = ""


def parse_html(path: Path) -> list[tuple[str, str]]:
    parser = BlockParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    parser.flush()
    return parser.blocks


def words_of(work: dict) -> int:
    chunks: list[str] = []
    for section in work.get("sections") or []:
        for block in section.get("blocks") or []:
            if block.get("type") == "prose":
                chunks.extend(block.get("paragraphs") or [])
            elif block.get("type") in {"heading", "note", "meta"}:
                chunks.append(block.get("text") or "")
            elif block.get("type") == "signers":
                for group in block.get("groups") or []:
                    chunks.append(group.get("label") or "")
                    chunks.extend(group.get("names") or [])
    return len(re.findall(r"[A-Za-z0-9’']+", " ".join(chunks)))


def write_work(work: dict) -> dict:
    work["words"] = words_of(work)
    WORKS.mkdir(parents=True, exist_ok=True)
    (WORKS / f"{work['slug']}.json").write_text(json.dumps(work, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "slug": work["slug"],
        "title": work["title"],
        "fullTitle": work["fullTitle"],
        "kind": work["kind"],
        "shelf": work["shelf"],
        "order": work["order"],
        "words": work["words"],
        "author": work.get("author", ""),
        "date": work.get("date", ""),
        "parts": [section["label"] for section in work.get("sections") or []],
    }


def prose(paragraphs: list[str]) -> dict:
    return {"type": "prose", "paragraphs": paragraphs}


def heading(text: str) -> dict:
    return {"type": "heading", "text": text}


def note(text: str) -> dict:
    return {"type": "note", "text": text}


def meta(text: str) -> dict:
    return {"type": "meta", "text": text}


def signers(groups: list[dict]) -> dict:
    return {"type": "signers", "groups": groups}


def slice_blocks(blocks: list[tuple[str, str]], start: str, end_markers: tuple[str, ...]) -> list[tuple[str, str]]:
    begin = next(i for i, (_, text) in enumerate(blocks) if start in text)
    out = []
    for tag, text in blocks[begin:]:
        if any(text.startswith(marker) or text == marker for marker in end_markers):
            break
        out.append((tag, text))
    return out


def declaration() -> dict:
    blocks = parse_html(fetch("declaration.html"))
    body = slice_blocks(blocks, "In Congress, July 4, 1776", ("Back to Main Declaration Page", "About the Declaration"))
    paragraphs: list[str] = []
    groups: list[dict] = []
    current: dict | None = None
    in_signers = False
    states = {
        "Georgia", "North Carolina", "South Carolina", "Massachusetts", "Maryland", "Virginia",
        "Pennsylvania", "Delaware", "New York", "New Jersey", "New Hampshire", "Rhode Island", "Connecticut",
    }
    for tag, text in body:
        if text in states:
            in_signers = True
            current = {"label": text, "names": []}
            groups.append(current)
            continue
        if in_signers:
            if current is None:
                continue
            current["names"].append(text.replace("\n", " "))
            continue
        paragraphs.append(text.replace("\n", " "))
    grievances = [p for p in paragraphs if p.startswith("He has ") or p.startswith("He is ") or p.startswith("For ")]
    if len(grievances) != 27:
        raise SystemExit(f"Declaration grievances: expected 27, found {len(grievances)}")
    names = [name for group in groups for name in group["names"]]
    if len(names) != 56:
        raise SystemExit(f"Declaration signers: expected 56, found {len(names)}")
    meta_note = CORE["declaration-of-independence"]
    return {
        "slug": "declaration-of-independence",
        "title": "Declaration of Independence",
        "fullTitle": "The unanimous Declaration of the thirteen united States of America",
        "kind": "document",
        "shelf": "charters",
        "order": 1,
        "author": "Continental Congress",
        "date": "1776",
        "byline": "Continental Congress · July 4, 1776",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-gov-public-domain",
        "searchAliases": ["Declaration of Independence", "1776"],
        "sections": [
            {"id": "text", "label": "Declaration", "blocks": [prose(paragraphs)]},
            {"id": "signers", "label": "Signers", "blocks": [signers(groups)]},
        ],
    }


def constitution() -> dict:
    const_blocks = parse_html(fetch("constitution.html"))
    bill_blocks = parse_html(fetch("bill-of-rights.html"))
    amend_blocks = parse_html(fetch("amendments.html"))

    body = slice_blocks(
        const_blocks,
        "We the People of the United States",
        ("For biographies of the non-signing delegates", "Back to Main Constitution Page"),
    )
    sections: list[dict] = []
    current = {"id": "preamble", "label": "Preamble", "blocks": []}
    signer_mode = False
    signer_groups: list[dict] = []
    signer_current: dict | None = None
    preamble_paras: list[str] = []

    def start_section(sec_id: str, label: str) -> None:
        nonlocal current
        if current["blocks"] or current["id"] == "preamble":
            if current["id"] == "preamble" and preamble_paras and not current["blocks"]:
                current["blocks"].append(prose(preamble_paras[:]))
            if current["blocks"]:
                sections.append(current)
        current = {"id": sec_id, "label": label, "blocks": []}

    for tag, text in body:
        if text.startswith("G°. Washington"):
            signer_mode = True
            parts = [part for part in text.split("\n") if part]
            signer_current = {"label": "G°. Washington", "names": parts[1:]}
            signer_groups.append(signer_current)
            continue
        if signer_mode:
            label = text.split("\n", 1)[0]
            if tag in {"h2", "h3", "h4"} or label in {
                "Delaware", "Maryland", "Virginia", "North Carolina", "South Carolina", "Georgia",
                "New Hampshire", "Massachusetts", "Connecticut", "New York", "New Jersey", "Pennsylvania",
            }:
                signer_current = {"label": label, "names": []}
                signer_groups.append(signer_current)
            elif signer_current is not None:
                signer_current["names"].extend(part for part in text.split("\n") if part)
            continue
        if text.startswith("Article"):
            start_section(re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-"), text)
            current["blocks"].append(heading(text))
            continue
        if text.startswith("Section"):
            current["blocks"].append(heading(text))
            continue
        if current["id"] == "preamble":
            preamble_paras.append(text.replace("\n", " "))
            continue
        current["blocks"].append(prose([text.replace("\n", " ")]))
    if current["blocks"]:
        sections.append(current)
    if preamble_paras and (not sections or sections[0]["id"] != "preamble"):
        sections.insert(0, {"id": "preamble", "label": "Preamble", "blocks": [prose(preamble_paras)]})
    elif sections and sections[0]["id"] == "preamble" and not sections[0]["blocks"]:
        sections[0]["blocks"] = [prose(preamble_paras)]
    if signer_groups:
        sections.append({"id": "signers", "label": "Signers", "blocks": [signers(signer_groups)]})

    # Bill of Rights
    bill = slice_blocks(bill_blocks, "Transcription of the 1789 Joint Resolution", ("Back to Main Bill of Rights Page",))
    bill_section = {"id": "bill-of-rights", "label": "Bill of Rights", "blocks": [heading("Bill of Rights")]}
    pending: list[str] = []

    def flush_pending() -> None:
        nonlocal pending
        if pending:
            bill_section["blocks"].append(prose(pending))
            pending = []

    for tag, text in bill:
        if text.startswith("Note:"):
            flush_pending()
            bill_section["blocks"].append(note(text))
            continue
        if text == "Amendments 11-27":
            continue
        if text.startswith("Amendment ") or text.startswith("Article the "):
            flush_pending()
            bill_section["blocks"].append(heading(text.split("...")[0].strip() if text.startswith("Article the") else text))
            if "..." in text:
                pending.append(text)
            continue
        pending.append(text)
    flush_pending()
    sections.append(bill_section)

    amend = slice_blocks(amend_blocks, "AMENDMENT XI", ("Back to Constitution Main Page", "About the Bill of Rights"))
    amend_section = {"id": "amendments", "label": "Amendments XI–XXVII", "blocks": [heading("Amendments XI–XXVII")]}
    pending = []
    for tag, text in amend:
        if text.startswith("AMENDMENT "):
            flush_pending_amend = pending
            if pending:
                amend_section["blocks"].append(prose(pending))
                pending = []
            amend_section["blocks"].append(heading("Amendment " + text.split(" ", 1)[1]))
            continue
        if text.startswith("Passed by Congress") or text.startswith("Originally proposed"):
            if pending:
                amend_section["blocks"].append(prose(pending))
                pending = []
            amend_section["blocks"].append(meta(text))
            continue
        if text.startswith("Note:") or text.startswith("*"):
            if pending:
                amend_section["blocks"].append(prose(pending))
                pending = []
            amend_section["blocks"].append(note(text))
            continue
        if text.startswith("Section"):
            if pending:
                amend_section["blocks"].append(prose(pending))
                pending = []
            amend_section["blocks"].append(heading(text))
            continue
        pending.append(text)
    if pending:
        amend_section["blocks"].append(prose(pending))
    sections.append(amend_section)

    labels = " ".join(section["label"] for section in sections)
    for required in ("Article. I.", "Article. VII.", "Amendment I", "AMENDMENT XXVII"):
        blob = json.dumps(sections)
        if required not in blob and required.replace(".", "") not in blob:
            # Amendment headings were title-cased
            if required == "AMENDMENT XXVII" and "Amendment XXVII" not in blob:
                raise SystemExit(f"Constitution missing {required}")
            if required == "Amendment I" and "Amendment I" not in blob:
                raise SystemExit("Constitution missing Bill of Rights Amendment I")
            if required.startswith("Article") and required not in blob:
                raise SystemExit(f"Constitution missing {required}")
    meta_note = CORE["constitution-of-the-united-states"]
    return {
        "slug": "constitution-of-the-united-states",
        "title": "Constitution of the United States",
        "fullTitle": "The Constitution of the United States, including the Bill of Rights and Amendments XI–XXVII",
        "kind": "document",
        "shelf": "charters",
        "order": 2,
        "author": "Constitutional Convention",
        "date": "1787–1992",
        "byline": "1787 Constitution, Bill of Rights, and Amendments XI–XXVII",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-gov-public-domain",
        "searchAliases": ["Bill of Rights", "First Amendment", "Constitution"],
        "sections": sections,
    }


def articles() -> dict:
    blocks = parse_html(fetch("articles.html"))
    body = slice_blocks(blocks, "To all to whom these Presents shall come", ("Previous Document", "Teach with this document"))
    # slice_blocks starts at the greeting; drop trailing nav if present
    cleaned = []
    for tag, text in body:
        if text in {"Previous Document", "Next Document"} or text.startswith("The U.S. National Archives"):
            break
        if text.startswith("Donate to the Archives") or text.startswith("This page was last reviewed") or text.startswith("Visit the National Archives"):
            break
        if text in {"On This Page", "Enlarge"}:
            break
        cleaned.append((tag, text))
    sections = []
    intro = []
    current = None
    for tag, text in cleaned:
        if text.startswith("Article "):
            if current:
                sections.append(current)
            elif intro:
                sections.append({"id": "preamble", "label": "Preamble", "blocks": [prose(intro)]})
                intro = []
            label = text.split(".", 1)[0]
            current = {"id": label.lower().replace(" ", "-"), "label": label, "blocks": [heading(text.split(". ", 1)[0] + "."), prose([(text.split(". ", 1)[1] if ". " in text else text).replace("\n", " ")])]}
            continue
        if current is None:
            intro.append(text.replace("\n", " "))
        else:
            current["blocks"].append(prose([text.replace("\n", " ")]))
    if current:
        sections.append(current)
    labels = [section["label"] for section in sections]
    for n, roman in enumerate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"], start=1):
        if f"Article {roman}" not in labels:
            raise SystemExit(f"Articles missing Article {roman}: {labels}")
    meta_note = CORE["articles-of-confederation"]
    return {
        "slug": "articles-of-confederation",
        "title": "Articles of Confederation",
        "fullTitle": "Articles of Confederation and perpetual Union",
        "kind": "document",
        "shelf": "charters",
        "order": 3,
        "author": "Continental Congress",
        "date": "1781",
        "byline": "In force March 1, 1781",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-gov-public-domain",
        "searchAliases": ["Articles of Confederation"],
        "sections": sections,
    }


def avalon_document(filename: str, start: str, end: str, **fields) -> dict:
    blocks = parse_html(fetch(filename))
    body = slice_blocks(blocks, start, (end, "Avalon Home", "Pre 18"))
    paragraphs = []
    names = []
    for tag, text in body:
        if text.startswith("Source:"):
            break
        paragraphs.append(text)
    if not paragraphs:
        raise SystemExit(f"No text parsed from {filename}")
    meta_note = CORE[fields["slug"]]
    sections = [{"id": "text", "label": fields["title"], "blocks": [prose(paragraphs)]}]
    if names:
        sections.append({"id": "signers", "label": "Signers", "blocks": [signers([{"label": "Signers", "names": names}])]})
    return {
        **fields,
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "sections": sections,
    }


def mayflower() -> dict:
    blocks = parse_html(fetch("mayflower.html"))
    body = slice_blocks(blocks, "IN THE NAME OF GOD, AMEN", ("Source:", "Avalon Statement of Purpose"))
    compact = []
    names = []
    for tag, text in body:
        if "John Carver" in text:
            for line in text.split("\n"):
                name = line.strip(" ,.")
                if name:
                    names.append(name)
            continue
        compact.append(text.replace("\n", " "))
    if len(names) != 41:
        raise SystemExit(f"Mayflower signers: expected 41, found {len(names)}: {names}")
    meta_note = CORE["mayflower-compact"]
    return {
        "slug": "mayflower-compact",
        "title": "Mayflower Compact",
        "fullTitle": "Agreement Between the Settlers at New Plymouth, 1620",
        "kind": "document",
        "shelf": "charters",
        "order": 4,
        "author": "Plymouth settlers",
        "date": "1620",
        "byline": "Cape Cod · November 11, 1620",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Mayflower Compact"],
        "sections": [
            {"id": "text", "label": "Compact", "blocks": [prose(compact)]},
            {"id": "signers", "label": "Signers", "blocks": [signers([{"label": "Signers", "names": names}])]},
        ],
    }


def magna() -> dict:
    html = fetch("magna.html").read_text(encoding="utf-8", errors="replace")
    html = re.sub(r"</?PERSON>", "", html)
    path = CACHE / "magna-clean.html"
    path.write_text(html, encoding="utf-8")
    blocks = parse_html(path)
    body = slice_blocks(blocks, "Preamble", ("Avalon Statement of Purpose", "Pre 18"))
    sections = []
    current = {"id": "preamble", "label": "Preamble", "blocks": []}
    for tag, text in body:
        if text.startswith("Preamble"):
            continue
        match = re.match(r"^(\d+)\.\s+(.*)$", text)
        if match:
            if current["blocks"]:
                sections.append(current)
            number = match.group(1)
            current = {
                "id": f"clause-{number}",
                "label": f"Clause {number}",
                "blocks": [heading(f"Clause {number}"), prose([match.group(2).replace("\n", " ")])],
            }
            continue
        current["blocks"].append(prose([text.replace("\n", " ")]))
    if current["blocks"]:
        sections.append(current)
    clauses = [section for section in sections if section["id"].startswith("clause-")]
    if len(clauses) != 63:
        raise SystemExit(f"Magna Carta clauses: expected 63, found {len(clauses)}")
    meta_note = CORE["magna-carta"]
    return {
        "slug": "magna-carta",
        "title": "Magna Carta",
        "fullTitle": "Magna Carta, 1215",
        "kind": "document",
        "shelf": "charters",
        "order": 5,
        "author": "King John and the barons",
        "date": "1215",
        "byline": "Runnymede · 15 June 1215 · English translation",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Magna Carta", "Magna Charta"],
        "sections": sections,
    }


def farewell() -> dict:
    blocks = parse_html(fetch("farewell.html"))
    body = slice_blocks(blocks, "Friends and Citizens", ("Avalon Statement of Purpose", "18th Century Page"))
    paragraphs = []
    for _, text in body:
        flat = text.replace("\n", " ")
        if flat.startswith("Collections ") or flat.startswith("Avalon "):
            break
        if flat != "1796":
            paragraphs.append(flat)
        if "Geo. Washington" in flat:
            break
    if not any(text.startswith("Relying on its kindness") for text in paragraphs):
        raise SystemExit("Farewell Address appears truncated")
    if not any("Geo. Washington" in text for text in paragraphs):
        paragraphs.append("Geo. Washington.")
    meta_note = CORE["washingtons-farewell-address"]
    return {
        "slug": "washingtons-farewell-address",
        "title": "Washington’s Farewell Address",
        "fullTitle": "Washington's Farewell Address, 1796",
        "kind": "document",
        "shelf": "addresses",
        "order": 1,
        "author": "George Washington",
        "date": "1796",
        "byline": "George Washington · 1796",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Farewell Address", "Washington"],
        "sections": [{"id": "text", "label": "Address", "blocks": [prose(paragraphs)]}],
    }


def emancipation() -> dict:
    blocks = parse_html(fetch("emancipation.html"))
    body = slice_blocks(blocks, "By the President of the United States of America", ("Previous Document", "Next Document", "Teach with this document"))
    paragraphs = []
    for _, text in body:
        paragraphs.extend(part for part in text.split("\n") if part)
        if "WILLIAM H. SEWARD" in text:
            break
    if not any("forever free" in text for text in paragraphs):
        raise SystemExit("Emancipation Proclamation appears truncated")
    meta_note = CORE["emancipation-proclamation"]
    return {
        "slug": "emancipation-proclamation",
        "title": "Emancipation Proclamation",
        "fullTitle": "Emancipation Proclamation, January 1, 1863",
        "kind": "document",
        "shelf": "addresses",
        "order": 2,
        "author": "Abraham Lincoln",
        "date": "1863",
        "byline": "Abraham Lincoln · January 1, 1863",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-gov-public-domain",
        "searchAliases": ["Emancipation Proclamation"],
        "sections": [{"id": "text", "label": "Proclamation", "blocks": [prose(paragraphs)]}],
    }


def gettysburg() -> dict:
    paragraphs = [
        "Four score and seven years ago our fathers brought forth on this continent, a new nation, conceived in Liberty, and dedicated to the proposition that all men are created equal.",
        "Now we are engaged in a great civil war, testing whether that nation, or any nation so conceived and so dedicated, can long endure. We are met on a great battle-field of that war. We have come to dedicate a portion of that field, as a final resting place for those who here gave their lives that that nation might live. It is altogether fitting and proper that we should do this.",
        "But, in a larger sense, we can not dedicate -- we can not consecrate -- we can not hallow -- this ground. The brave men, living and dead, who struggled here, have consecrated it, far above our poor power to add or detract. The world will little note, nor long remember what we say here, but it can never forget what they did here. It is for us the living, rather, to be dedicated here to the unfinished work which they who fought here have thus far so nobly advanced. It is rather for us to be here dedicated to the great task remaining before us -- that from these honored dead we take increased devotion to that cause for which they gave the last full measure of devotion -- that we here highly resolve that these dead shall not have died in vain -- that this nation, under God, shall have a new birth of freedom -- and that government of the people, by the people, for the people, shall not perish from the earth.",
        "Abraham Lincoln",
        "November 19, 1863",
    ]
    meta_note = CORE["gettysburg-address"]
    return {
        "slug": "gettysburg-address",
        "title": "Gettysburg Address",
        "fullTitle": "Gettysburg Address, Bliss copy",
        "kind": "document",
        "shelf": "addresses",
        "order": 3,
        "author": "Abraham Lincoln",
        "date": "1863",
        "byline": "Abraham Lincoln · November 19, 1863 · Bliss copy",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Gettysburg Address", "Bliss copy"],
        "sections": [{"id": "text", "label": "Address", "blocks": [prose(paragraphs)]}],
    }


def gutenberg_body(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    start = text.find("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = text.find("*** END OF THE PROJECT GUTENBERG EBOOK")
    if start < 0 or end < 0:
        raise SystemExit("Gutenberg markers missing")
    start = text.find("\n", start) + 1
    return text[start:end]


def unwrap(block: str) -> str:
    lines = [line.strip() for line in block.splitlines()]
    return unescape(" ".join(line for line in lines if line))


def federalist_works() -> list[dict]:
    text = gutenberg_body(fetch("gutenberg_federalist.txt"))
    parts = re.split(r"\nFEDERALIST No\. ", text)
    works = []
    for part in parts[1:]:
        lines = part.splitlines()
        number = int(lines[0].strip())
        rest = "\n".join(lines[1:]).strip()
        chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", rest) if chunk.strip()]
        title = unwrap(chunks[0])
        # Federalist 18 title ran into the newspaper line in this transcription.
        title = re.split(r"\s+For the ", title, maxsplit=1)[0].strip()
        author = ""
        paragraphs = []
        for chunk in chunks[1:]:
            flat = unwrap(chunk)
            if not author and flat in {"HAMILTON", "MADISON", "JAY", "MADISON, with HAMILTON"}:
                author = flat
                continue
            paragraphs.append(flat)
        if not author:
            raise SystemExit(f"Federalist {number} missing author")
        slug = f"federalist-{number:02d}"
        works.append(
            {
                "slug": slug,
                "title": f"Federalist No. {number}",
                "fullTitle": title,
                "kind": "essay",
                "shelf": "federalist",
                "order": number,
                "author": author.replace("MADISON, with HAMILTON", "James Madison, with Alexander Hamilton")
                .replace("HAMILTON", "Alexander Hamilton")
                .replace("MADISON", "James Madison")
                .replace("JAY", "John Jay"),
                "date": "1787–1788",
                "byline": "Publius · " + {
            "HAMILTON": "Alexander Hamilton",
            "MADISON": "James Madison",
            "JAY": "John Jay",
            "MADISON, with HAMILTON": "James Madison, with Alexander Hamilton",
        }[author],
                "why": federalist_why(number, title, author),
                "sourceNote": "Project Gutenberg eBook #1404, The Federalist Papers. Gutenberg header, footer, license, and trademark removed. U.S. public domain.",
                "provenance": "us-public-domain-pre-1931",
                "searchAliases": [f"Federalist {number}", f"Federalist No. {number}", title],
                "sections": [
                    {
                        "id": "essay",
                        "label": title,
                        "blocks": [heading(title), prose(paragraphs)],
                    }
                ],
            }
        )
    if len(works) != 85:
        raise SystemExit(f"Federalist count {len(works)}")
    if "inefficacy" not in json.dumps(works[0]):
        raise SystemExit("Federalist No. 1 missing expected wording")
    if "ambition" not in json.dumps(works[50]).lower():
        raise SystemExit("Federalist No. 51 missing expected wording")
    return works


def plain_essay(path: Path) -> list[str]:
    raw = path.read_bytes().replace(b"\r\r\n", b"\n").replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    text = raw.decode("utf-8", errors="replace")
    chunks = [unwrap(chunk) for chunk in re.split(r"\n\s*\n", text) if chunk.strip()]
    return chunks


def brutus() -> dict:
    paragraphs = plain_essay(fetch("brutus01.txt"))
    if not paragraphs[-1].startswith("Brutus"):
        raise SystemExit("Brutus No. 1 missing signature")
    meta_note = CORE["brutus-no-1"]
    return {
        "slug": "brutus-no-1",
        "title": "Brutus No. 1",
        "fullTitle": "Brutus No. 1, 18 October 1787",
        "kind": "essay",
        "shelf": "anti-federalist",
        "order": 1,
        "author": "Brutus",
        "date": "1787",
        "byline": "Brutus · New-York Journal · October 18, 1787",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Brutus No. 1", "Brutus 1", "Anti-Federalist"],
        "sections": [{"id": "essay", "label": "Brutus No. 1", "blocks": [prose(paragraphs)]}],
    }


def farmer() -> dict:
    paragraphs = plain_essay(fetch("fedfar01.txt"))
    if "Federal Farmer" not in paragraphs[-1]:
        raise SystemExit("Federal Farmer Letter I missing signature")
    meta_note = CORE["federal-farmer-letter-i"]
    return {
        "slug": "federal-farmer-letter-i",
        "title": "Federal Farmer Letter I",
        "fullTitle": "Letters from the Federal Farmer to the Republican, Letter I",
        "kind": "essay",
        "shelf": "anti-federalist",
        "order": 3,
        "author": "The Federal Farmer",
        "date": "1787",
        "byline": "The Federal Farmer · October 8, 1787",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Federal Farmer", "Federal Farmer Letter I"],
        "sections": [{"id": "essay", "label": "Letter I", "blocks": [prose(paragraphs)]}],
    }


def cato() -> dict:
    pdf = fetch("cato3.pdf")
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
    text = text.replace("[Shays’s Rebellion]", "").replace("[Shays's Rebellion]", "")
    text = re.sub(r"\[ DC3-01-03-03_Cato III_25Oct87 \]", "", text)
    text = re.sub(r"cite as:.*", "", text, flags=re.S)
    # drop editorial header
    start = text.find("To the Citizens of the State of New-York.")
    if start < 0:
        raise SystemExit("Cato No. 3 start not found")
    body = text[start:]
    # rejoin hyphenated line breaks, then unwrap paragraphs
    body = re.sub(r"(\w)-\n\s*", r"\1", body)
    paragraphs = []
    current: list[str] = []
    for line in body.splitlines():
        if not line.strip():
            continue
        if line.startswith("     ") or line.startswith("To the Citizens"):
            if current:
                paragraphs.append(unwrap("\n".join(current)))
            current = [line.strip()]
        else:
            current.append(line.strip())
    if current:
        paragraphs.append(unwrap("\n".join(current)))
    if not any("my promise" in p for p in paragraphs):
        raise SystemExit("Cato No. 3 appears truncated")
    meta_note = CORE["cato-no-3"]
    return {
        "slug": "cato-no-3",
        "title": "Cato No. 3",
        "fullTitle": "Cato No. 3, New-York Journal, 25 October 1787",
        "kind": "essay",
        "shelf": "anti-federalist",
        "order": 2,
        "author": "Cato",
        "date": "1787",
        "byline": "Cato · New-York Journal · October 25, 1787",
        "why": meta_note["why"],
        "sourceNote": meta_note["source"],
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Cato No. 3", "Cato 3"],
        "sections": [{"id": "essay", "label": "Cato No. 3", "blocks": [prose(paragraphs)]}],
    }


def collection_record() -> dict:
    return {
        "id": "v-07",
        "slug": "v-07-us-foundational-documents",
        "guideId": "V-07",
        "title": "U.S. Foundational Documents",
        "wing": "vault",
        "category": "historic-documents",
        "dataDir": "us-foundational-documents",
        "summary": "Charters, the Federalist Papers, three Anti-Federalist counterpoints, and the short speeches a country keeps in the important drawer.",
        "why": COLLECTION_WHY,
        "canonNote": COLLECTION_CANON,
        "sourceNote": COLLECTION_SOURCE,
        "provenance": "us-gov-public-domain",
        "updated": "2026-12-19",
        "hubSubtitle": "Four shelves · Web + print-ready PDF",
        "zipLabel": "Download Foundational Documents (ZIP)",
        "zipNote": "96 individual PDFs, a README, and a manifest. The three omnibus volumes are separate files, so the ZIP stays one copy of each work.",
        "files": {
            "prefix": "us-foundational-documents",
            "zip": "us-foundational-documents-complete.zip",
            "omnibus": {
                "charters": "us-foundational-charters.pdf",
                "federalist": "us-foundational-federalist.pdf",
                "anti-federalist": "us-foundational-anti-federalist.pdf",
            },
        },
        "shelves": [
            {
                "id": "charters",
                "title": "Charters",
                "blurb": "Mayflower Compact, Declaration, Articles of Confederation, Constitution with the Bill of Rights and later amendments, and Magna Carta.",
            },
            {
                "id": "federalist",
                "title": "The Federalist Papers",
                "blurb": "All 85 essays, in order. Hamilton, Madison, and Jay, writing as Publius.",
            },
            {
                "id": "anti-federalist",
                "title": "Anti-Federalist Counterpoints",
                "blurb": "Brutus No. 1, Cato No. 3, and Federal Farmer Letter I. The other side of the ratification argument.",
            },
            {
                "id": "addresses",
                "title": "Addresses",
                "blurb": "Washington’s Farewell Address, the Emancipation Proclamation, and the Gettysburg Address in the Bliss copy.",
            },
        ],
    }


def main() -> None:
    WORKS.mkdir(parents=True, exist_ok=True)
    works = [
        declaration(),
        constitution(),
        articles(),
        mayflower(),
        magna(),
        *federalist_works(),
        brutus(),
        cato(),
        farmer(),
        farewell(),
        emancipation(),
        gettysburg(),
    ]
    # keep shelf order: charters, federalist, anti-federalist, addresses
    index = [write_work(work) for work in works]
    (DATA / "index.json").write_text(
        json.dumps(
            {
                "source": "National Archives, Avalon Project, Project Gutenberg eBook #1404, Constitution Society, and the Bliss copy of the Gettysburg Address",
                "sourceNote": COLLECTION_SOURCE,
                "workCount": len(index),
                "works": index,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (DATA / "collection.json").write_text(json.dumps(collection_record(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(index)} works")


if __name__ == "__main__":
    main()
