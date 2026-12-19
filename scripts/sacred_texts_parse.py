#!/usr/bin/env python3
"""Fetch and parse V-08 sacred-text sources into per-work JSON.

Writes:
  src/data/collections/sacred-texts/works/<slug>.json
  src/data/collections/sacred-texts/index.json
  src/data/collections/sacred-texts/collection.json
  src/data/collections/sacred-texts-manifest.json  (stub until PDFs are built)

  python3 scripts/sacred_texts_parse.py
"""

from __future__ import annotations

import html as html_lib
import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

from sacred_texts_notes import (
    COLLECTION_CANON,
    COLLECTION_SOURCE,
    COLLECTION_WHY,
    COMPANION_SECTIONS,
    HUB_SUBTITLE,
    SHELVES,
    WHY,
    ZIP_LABEL,
    ZIP_NOTE,
    kjv_why,
    quran_why,
    torah_why,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data" / "collections" / "sacred-texts"
WORKS = DATA / "works"
CACHE = Path("/tmp/sacred-src")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

GUTENBERG = {
    "kjv-10.txt": "https://www.gutenberg.org/cache/epub/10/pg10.txt",
    "apocrypha-124.txt": "https://www.gutenberg.org/cache/epub/124/pg124.txt",
    "quran-16955.txt": "https://www.gutenberg.org/cache/epub/16955/pg16955.txt",
    "enoch-77935.txt": "https://www.gutenberg.org/cache/epub/77935/pg77935.txt",
    "anf-77576.txt": "https://www.gutenberg.org/files/77576/77576-0.txt",
}

KJV_BOOKS = [
    ("genesis", "Genesis", "The First Book of Moses: Called Genesis", "old", "kjv"),
    ("exodus", "Exodus", "The Second Book of Moses: Called Exodus", "old", "kjv"),
    ("leviticus", "Leviticus", "The Third Book of Moses: Called Leviticus", "old", "kjv"),
    ("numbers", "Numbers", "The Fourth Book of Moses: Called Numbers", "old", "kjv"),
    ("deuteronomy", "Deuteronomy", "The Fifth Book of Moses: Called Deuteronomy", "old", "kjv"),
    ("joshua", "Joshua", "The Book of Joshua", "old", "kjv"),
    ("judges", "Judges", "The Book of Judges", "old", "kjv"),
    ("ruth", "Ruth", "The Book of Ruth", "old", "kjv"),
    ("1-samuel", "1 Samuel", "The First Book of Samuel", "old", "kjv"),
    ("2-samuel", "2 Samuel", "The Second Book of Samuel", "old", "kjv"),
    ("1-kings", "1 Kings", "The First Book of the Kings", "old", "kjv"),
    ("2-kings", "2 Kings", "The Second Book of the Kings", "old", "kjv"),
    ("1-chronicles", "1 Chronicles", "The First Book of the Chronicles", "old", "kjv"),
    ("2-chronicles", "2 Chronicles", "The Second Book of the Chronicles", "old", "kjv"),
    ("ezra", "Ezra", "Ezra", "old", "kjv"),
    ("nehemiah", "Nehemiah", "The Book of Nehemiah", "old", "kjv"),
    ("esther", "Esther", "The Book of Esther", "old", "kjv"),
    ("job", "Job", "The Book of Job", "old", "kjv"),
    ("psalms", "Psalms", "The Book of Psalms", "old", "kjv"),
    ("proverbs", "Proverbs", "The Proverbs", "old", "kjv"),
    ("ecclesiastes", "Ecclesiastes", "Ecclesiastes", "old", "kjv"),
    ("song-of-solomon", "Song of Solomon", "The Song of Solomon", "old", "kjv"),
    ("isaiah", "Isaiah", "The Book of the Prophet Isaiah", "old", "kjv"),
    ("jeremiah", "Jeremiah", "The Book of the Prophet Jeremiah", "old", "kjv"),
    ("lamentations", "Lamentations", "The Lamentations of Jeremiah", "old", "kjv"),
    ("ezekiel", "Ezekiel", "The Book of the Prophet Ezekiel", "old", "kjv"),
    ("daniel", "Daniel", "The Book of Daniel", "old", "kjv"),
    ("hosea", "Hosea", "Hosea", "old", "kjv"),
    ("joel", "Joel", "Joel", "old", "kjv"),
    ("amos", "Amos", "Amos", "old", "kjv"),
    ("obadiah", "Obadiah", "Obadiah", "old", "kjv"),
    ("jonah", "Jonah", "Jonah", "old", "kjv"),
    ("micah", "Micah", "Micah", "old", "kjv"),
    ("nahum", "Nahum", "Nahum", "old", "kjv"),
    ("habakkuk", "Habakkuk", "Habakkuk", "old", "kjv"),
    ("zephaniah", "Zephaniah", "Zephaniah", "old", "kjv"),
    ("haggai", "Haggai", "Haggai", "old", "kjv"),
    ("zechariah", "Zechariah", "Zechariah", "old", "kjv"),
    ("malachi", "Malachi", "Malachi", "old", "kjv"),
    ("matthew", "Matthew", "The Gospel According to Saint Matthew", "new", "kjv"),
    ("mark", "Mark", "The Gospel According to Saint Mark", "new", "kjv"),
    ("luke", "Luke", "The Gospel According to Saint Luke", "new", "kjv"),
    ("john", "John", "The Gospel According to Saint John", "new", "kjv"),
    ("acts", "Acts", "The Acts of the Apostles", "new", "kjv"),
    ("romans", "Romans", "The Epistle of Paul the Apostle to the Romans", "new", "kjv"),
    ("1-corinthians", "1 Corinthians", "The First Epistle of Paul the Apostle to the Corinthians", "new", "kjv"),
    ("2-corinthians", "2 Corinthians", "The Second Epistle of Paul the Apostle to the Corinthians", "new", "kjv"),
    ("galatians", "Galatians", "The Epistle of Paul the Apostle to the Galatians", "new", "kjv"),
    ("ephesians", "Ephesians", "The Epistle of Paul the Apostle to the Ephesians", "new", "kjv"),
    ("philippians", "Philippians", "The Epistle of Paul the Apostle to the Philippians", "new", "kjv"),
    ("colossians", "Colossians", "The Epistle of Paul the Apostle to the Colossians", "new", "kjv"),
    ("1-thessalonians", "1 Thessalonians", "The First Epistle of Paul the Apostle to the Thessalonians", "new", "kjv"),
    ("2-thessalonians", "2 Thessalonians", "The Second Epistle of Paul the Apostle to the Thessalonians", "new", "kjv"),
    ("1-timothy", "1 Timothy", "The First Epistle of Paul the Apostle to Timothy", "new", "kjv"),
    ("2-timothy", "2 Timothy", "The Second Epistle of Paul the Apostle to Timothy", "new", "kjv"),
    ("titus", "Titus", "The Epistle of Paul the Apostle to Titus", "new", "kjv"),
    ("philemon", "Philemon", "The Epistle of Paul the Apostle to Philemon", "new", "kjv"),
    ("hebrews", "Hebrews", "The Epistle of Paul the Apostle to the Hebrews", "new", "kjv"),
    ("james", "James", "The General Epistle of James", "new", "kjv"),
    ("1-peter", "1 Peter", "The First Epistle General of Peter", "new", "kjv"),
    ("2-peter", "2 Peter", "The Second General Epistle of Peter", "new", "kjv"),
    ("1-john", "1 John", "The First Epistle General of John", "new", "kjv"),
    ("2-john", "2 John", "The Second Epistle General of John", "new", "kjv"),
    ("3-john", "3 John", "The Third Epistle General of John", "new", "kjv"),
    ("jude", "Jude", "The General Epistle of Jude", "new", "kjv"),
    ("revelation", "Revelation", "The Revelation of Saint John the Divine", "new", "kjv"),
]

TORAH = [
    ("torah-genesis", "Genesis", "Bereshit", "Genesis"),
    ("torah-exodus", "Exodus", "Shemot", "Exodus"),
    ("torah-leviticus", "Leviticus", "Vayikra", "Leviticus"),
    ("torah-numbers", "Numbers", "Bamidbar", "Numbers"),
    ("torah-deuteronomy", "Deuteronomy", "Devarim", "Deuteronomy"),
]

QURAN_PARTS = [
    (1, 1, 5),
    (2, 6, 10),
    (3, 11, 16),
    (4, 17, 21),
    (5, 22, 27),
    (6, 28, 35),
    (7, 36, 45),
    (8, 46, 57),
    (9, 58, 71),
    (10, 72, 88),
    (11, 89, 104),
    (12, 105, 114),
]

APOCRYPHA_HEADS = [
    ("1-esdras", "1 Esdras", ["The First Book of Esdras"]),
    ("2-esdras", "2 Esdras", ["The Second Book of Esdras"]),
    ("tobit", "Tobit", ["The Book of Tobit"]),
    ("judith", "Judith", ["The Book of Judith"]),
    ("rest-of-esther", "Rest of Esther", ["The Greek Additions to Esther"]),
    ("wisdom-of-solomon", "Wisdom of Solomon", ["The Book of Wisdom"]),
    ("sirach", "Sirach", ["[The Wisdom of Jesus the Son of Sirach, or Ecclesiasticus]"]),
    ("baruch", "Baruch", ["The Book of Baruch"]),
    ("epistle-of-jeremy", "Epistle of Jeremiah", ["The Epistle [or Letter] of Jeremiah [Jeremy]"]),
    ("song-of-the-three", "Song of the Three", ["The Song of the Three Holy Children"]),
    ("susanna", "Susanna", ["The Book of Susanna [in Daniel]"]),
    ("bel-and-the-dragon", "Bel and the Dragon", ["The History of the Destruction of"]),
    ("prayer-of-manasseh", "Prayer of Manasseh", ["The Prayer of Manasses"]),
    ("1-maccabees", "1 Maccabees", ["The First Book of the Maccabees"]),
    ("2-maccabees", "2 Maccabees", ["The Second Book of the Maccabees"]),
]


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        classes = " ".join(value or "" for key, value in attrs if key == "class")
        if tag in {"script", "style"} or "ws-noexport" in classes or "noprint" in classes:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "tr"}:
            self.parts.append("\n")
        if tag == "li":
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} or self.skip:
            if tag in {"script", "style"} or self.skip:
                if self.skip and tag in {"script", "style", "div", "span"}:
                    self.skip = max(0, self.skip - (1 if tag in {"script", "style"} else 0))
            return
        if tag in {"p", "div", "li", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)

    def text(self) -> str:
        return html_lib.unescape("".join(self.parts))


def fetch(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 200:
        return dest
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as response:
        dest.write_bytes(response.read())
    return dest


def gutenberg_body(text: str) -> str:
    start = re.search(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK .*?\*\*\*", text)
    end = re.search(r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK .*?\*\*\*", text)
    if not start or not end:
        raise SystemExit("Gutenberg markers missing")
    return text[start.end() : end.start()]


def clean_ws(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u200b", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def html_to_text(raw: str) -> str:
    text = re.sub(r"<style[\s\S]*?</style>", " ", raw, flags=re.I)
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p>|</div>|</li>|</h[1-6]>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return clean_ws(html_lib.unescape(text))


def words_of(sections: list[dict]) -> int:
    total = 0
    for section in sections:
        for block in section.get("blocks") or []:
            if block.get("type") == "verse":
                total += sum(len(line.split()) for line in block.get("lines") or [])
            elif block.get("type") == "prose":
                total += sum(len(p.split()) for p in block.get("paragraphs") or [])
            elif block.get("text"):
                total += len(str(block["text"]).split())
    return total


def verse_sections(chapters: dict[int, list[str]], prefix: str = "Chapter") -> list[dict]:
    sections = []
    for number in sorted(chapters):
        lines = [line for line in chapters[number] if line.strip()]
        sections.append(
            {
                "id": f"ch-{number}",
                "label": f"{prefix} {number}" if prefix else str(number),
                "blocks": [{"type": "verse", "lines": lines}],
            }
        )
    return sections


def parse_simple_verses(text: str) -> dict[int, list[str]]:
    chapters: dict[int, list[str]] = {1: []}
    current_vs = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal buf
        verse = clean_ws(" ".join(buf))
        if current_vs is not None and verse:
            chapters[1].append(f"{current_vs} {verse}")
        buf.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        match = re.match(r"^(\d+)\s+(.*)$", line)
        if match and not re.match(r"^\d+:\d+", line):
            flush()
            current_vs = int(match.group(1))
            buf = [match.group(2)]
            continue
        if current_vs is not None:
            buf.append(line)
    flush()
    return chapters if chapters[1] else {}


def parse_numbered_book(text: str) -> dict[int, list[str]]:
    chapters: dict[int, list[str]] = {}
    current_ch = None
    current_vs = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal buf, current_ch, current_vs
        if current_ch is None or current_vs is None:
            buf = []
            return
        verse = clean_ws(" ".join(buf))
        if verse:
            chapters.setdefault(current_ch, []).append(f"{current_vs} {verse}")
        buf = []

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        match = re.match(r"^(\d+):(\d+)\s+(.*)$", line)
        if match:
            flush()
            current_ch = int(match.group(1))
            current_vs = int(match.group(2))
            buf = [match.group(3)]
            continue
        inline = list(re.finditer(r"(?:(?<=\s)|^)(\d+):(\d+)\s+", line))
        if inline and current_ch is not None:
            first = inline[0]
            if first.start() > 0:
                buf.append(line[: first.start()].strip())
            for index, found in enumerate(inline):
                flush()
                current_ch = int(found.group(1))
                current_vs = int(found.group(2))
                end = inline[index + 1].start() if index + 1 < len(inline) else len(line)
                buf = [line[found.end() : end].strip()]
            continue
        if current_ch is not None:
            buf.append(line)
    flush()
    return chapters


def split_by_titles(body: str, titles: list[str]) -> dict[str, str]:
    positions: list[tuple[int, str]] = []
    for title in titles:
        matches = [m.start() for m in re.finditer(rf"(?m)^{re.escape(title)}\s*$", body)]
        if not matches:
            raise SystemExit(f"Missing title: {title}")
        positions.append((matches[-1], title))
    positions.sort()
    chunks: dict[str, str] = {}
    for index, (start, title) in enumerate(positions):
        end = positions[index + 1][0] if index + 1 < len(positions) else len(body)
        chunk = body[start + len(title) : end]
        chunks[title] = chunk
    return chunks


def write_work(work: dict) -> dict:
    WORKS.mkdir(parents=True, exist_ok=True)
    work["words"] = words_of(work["sections"])
    (WORKS / f"{work['slug']}.json").write_text(json.dumps(work, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "slug": work["slug"],
        "title": work["title"],
        "fullTitle": work["fullTitle"],
        "kind": work["kind"],
        "shelf": work["shelf"],
        "order": work["order"],
        "words": work["words"],
        "author": work.get("author"),
        "date": work.get("date"),
        "parts": [section["label"] for section in work["sections"][:12]],
    }


def parse_kjv() -> list[dict]:
    path = fetch(GUTENBERG["kjv-10.txt"], CACHE / "kjv-10.txt")
    body = gutenberg_body(path.read_text(encoding="utf-8"))
    titles = [item[2] for item in KJV_BOOKS]
    chunks = split_by_titles(body, titles)
    works = []
    for order, (slug, title, heading, testament, shelf) in enumerate(KJV_BOOKS, start=1):
        chapters = parse_numbered_book(chunks[heading])
        if not chapters:
            raise SystemExit(f"No verses in {title}")
        testament_name = "Old Testament" if testament == "old" else "New Testament"
        work = {
            "slug": slug,
            "title": title,
            "fullTitle": heading,
            "kind": "document",
            "shelf": shelf,
            "order": order,
            "author": "King James Version",
            "date": "1611/1769",
            "byline": f"King James Version · {testament_name} · Public domain",
            "why": kjv_why(title, testament_name),
            "sourceNote": "King James Version, 1611/1769 English, as transcribed in Project Gutenberg eBook #10. Gutenberg header, footer, license, and trademark removed. Public domain in the United States.",
            "provenance": "us-public-domain-pre-1931",
            "searchAliases": [title, heading, "King James", "KJV", "Holy Bible"],
            "sections": verse_sections(chapters),
        }
        works.append(write_work(work))
        print(f"KJV {title:20} {len(chapters):3} ch  {work['words']:6} words")
    return works


def parse_jps_book(html: str) -> dict[int, list[str]]:
    matches = list(re.finditer(r'id="(\d+):(\d+)"', html))
    if not matches:
        raise SystemExit("JPS verse anchors missing")
    chapters: dict[int, list[str]] = {}
    for index, match in enumerate(matches):
        chapter = int(match.group(1))
        verse = int(match.group(2))
        end = matches[index + 1].start() if index + 1 < len(matches) else len(html)
        tag_end = html.find(">", match.end())
        stop = html.rfind("<", 0, end) if index + 1 < len(matches) else end
        chunk = html[(tag_end + 1 if tag_end >= 0 else match.end()) : stop]
        text = html_to_text(chunk)
        text = re.sub(r"^\d+\s*", "", text)
        text = re.sub(r"\[\s*\d+\s*\]", "", text)
        text = clean_ws(text)
        if text:
            chapters.setdefault(chapter, []).append(f"{verse} {text}")
    return chapters


def parse_torah() -> list[dict]:
    works = []
    for order, (slug, english, hebrew, page) in enumerate(TORAH, start=1):
        dest = CACHE / f"jps-{page}.html"
        fetch(
            "https://en.wikisource.org/w/api.php?action=parse&page="
            + urllib.parse.quote(f"Bible (Jewish Publication Society 1917)/{page}")
            + "&prop=text&format=json&disableeditsection=1",
            dest,
        )
        payload = json.loads(dest.read_text(encoding="utf-8"))
        html = payload["parse"]["text"]["*"]
        chapters = parse_jps_book(html)
        work = {
            "slug": slug,
            "title": f"{english} / {hebrew}",
            "fullTitle": f"{english} ({hebrew}), Jewish Publication Society 1917",
            "kind": "document",
            "shelf": "torah",
            "order": order,
            "author": "Jewish Publication Society",
            "date": "1917",
            "byline": f"JPS 1917 · {hebrew} · Public domain",
            "why": torah_why(english, hebrew),
            "sourceNote": "Jewish Publication Society, The Holy Scriptures According to the Masoretic Text (Philadelphia, 1917). Wikisource transcription of that public-domain edition. No modern JPS translation is used.",
            "provenance": "us-public-domain-pre-1931",
            "searchAliases": [english, hebrew, "Torah", "JPS 1917", "Five Books of Moses"],
            "sections": verse_sections(chapters),
        }
        works.append(write_work(work))
        print(f"TORAH {english:12} {len(chapters):3} ch  {work['words']:6} words")
    return works


def parse_quran() -> list[dict]:
    path = fetch(GUTENBERG["quran-16955.txt"], CACHE / "quran-16955.txt")
    body = gutenberg_body(path.read_text(encoding="utf-8"))
    surahs: dict[int, dict] = {}
    current = None
    verse = None
    buf: list[str] = []
    collecting = False

    def flush() -> None:
        nonlocal buf, verse
        if current is None or verse is None:
            buf = []
            return
        text = clean_ws(" ".join(buf))
        if text:
            surahs[current]["verses"].append(f"{verse} {text}")
        buf = []

    for raw in body.splitlines():
        line = raw.rstrip()
        chap = re.match(r"\s*Chapter\s+(\d+):\s*$", line)
        if chap:
            flush()
            current = int(chap.group(1))
            surahs[current] = {"name": f"Surah {current}", "verses": []}
            verse = None
            collecting = False
            continue
        if current and not surahs[current]["verses"] and line.strip() and not line.strip().startswith("Total Verses") and "Revealed At" not in line and not set(line.strip()) <= {"-"}:
            name = line.strip()
            if name and not name.startswith("Y:") and not name.startswith("P:") and not name.startswith("S:") and "In the name of Allah" not in name:
                if surahs[current]["name"].startswith("Surah"):
                    surahs[current]["name"] = name.title() if name.isupper() else name
        vmatch = re.match(r"\s*(\d{3})\.(\d{3})\s*$", line)
        if vmatch:
            flush()
            current = int(vmatch.group(1))
            verse = int(vmatch.group(2))
            collecting = False
            continue
        if line.startswith("P:"):
            collecting = True
            buf = [line[2:].strip()]
            continue
        if collecting:
            if line.startswith("Y:") or line.startswith("S:") or re.match(r"\s*\d{3}\.\d{3}\s*$", line) or line.startswith(" Chapter"):
                flush()
                collecting = False
            elif line.strip() == "" or set(line.strip()) <= {"-"}:
                flush()
                collecting = False
            else:
                buf.append(line.strip())
    flush()
    if len(surahs) != 114:
        raise SystemExit(f"Expected 114 surahs, got {len(surahs)}")
    works = []
    for order, (part, start, end) in enumerate(QURAN_PARTS, start=1):
        sections = []
        for number in range(start, end + 1):
            item = surahs[number]
            sections.append(
                {
                    "id": f"surah-{number}",
                    "label": f"{number}. {item['name']}",
                    "blocks": [{"type": "verse", "lines": item["verses"]}],
                }
            )
        work = {
            "slug": f"quran-part-{part:02d}",
            "title": f"Quran Part {part}",
            "fullTitle": f"The Meaning of the Glorious Koran, Pickthall 1930, Surahs {start}–{end}",
            "kind": "document",
            "shelf": "quran",
            "order": order,
            "author": "Marmaduke Pickthall",
            "date": "1930",
            "byline": "Marmaduke Pickthall · 1930 · Public domain",
            "why": quran_why(part, start, end),
            "sourceNote": "Marmaduke Pickthall, The Meaning of the Glorious Koran (1930). English taken only from the Pickthall lines in Project Gutenberg eBook #16955. Yusuf Ali (1934) and Shakir are not used. Public domain in the United States.",
            "provenance": "us-public-domain-pre-1931",
            "searchAliases": ["Quran", "Koran", "Pickthall", f"Surah {start}", "Glorious Koran"],
            "sections": sections,
        }
        works.append(write_work(work))
        print(f"QURAN part {part:02d} surahs {start}-{end}  {work['words']:6} words")
    return works


def parse_apocrypha_raw() -> dict[str, dict[int, list[str]]]:
    path = fetch(GUTENBERG["apocrypha-124.txt"], CACHE / "apocrypha-124.txt")
    body = gutenberg_body(path.read_text(encoding="utf-8"))
    titles = [heads[0] for _, _, heads in APOCRYPHA_HEADS]
    # locate each heading
    positions = []
    for slug, title, heads in APOCRYPHA_HEADS:
        found = None
        for head in heads:
            matches = [m.start() for m in re.finditer(rf"(?m)^{re.escape(head)}", body)]
            if matches:
                found = matches[-1]
                break
        if found is None:
            matches = [m.start() for m in re.finditer(re.escape(heads[0]), body)]
            if matches:
                found = matches[-1]
        if found is None:
            raise SystemExit(f"Apocrypha heading missing: {title}")
        positions.append((found, slug, title))
    positions.sort()
    books = {}
    for index, (start, slug, title) in enumerate(positions):
        end = positions[index + 1][0] if index + 1 < len(positions) else len(body)
        chunk = body[start:end]
        books[slug] = parse_numbered_book(chunk)
        if not books[slug]:
            books[slug] = parse_simple_verses(chunk)
        if slug == "prayer-of-manasseh":
            prose = clean_ws(re.sub(r"^The Prayer of Manasses(?:\s+King of Judah)?", "", chunk, flags=re.S))
            books[slug] = {1: [prose]}
        print(f"APOC raw {title:22} {len(books[slug]):3} ch")
    return books


def apocrypha_work(slug: str, title: str, full: str, order: int, chapters: dict[int, list[str]], aliases: list[str]) -> dict:
    work = {
        "slug": slug,
        "title": title,
        "fullTitle": full,
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "King James Version Apocrypha",
        "date": "1611",
        "byline": "King James Version · 1611 Apocrypha · Public domain",
        "why": WHY[slug],
        "sourceNote": "1611 King James Version Apocrypha, as transcribed in Project Gutenberg eBook #124. Gutenberg header, footer, license, and trademark removed. Public domain in the United States.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": aliases,
        "sections": verse_sections(chapters) if any(len(lines) > 1 or (lines and lines[0][:2].rstrip(".").isdigit()) for lines in chapters.values()) else [
            {"id": "text", "label": title, "blocks": [{"type": "prose", "paragraphs": chapters.get(1, [""])}]}
        ],
    }
    if slug == "prayer-of-manasseh":
        prose = " ".join(chapters.get(1, [])).strip()
        if not prose:
            prose = " ".join(line for lines in chapters.values() for line in lines).strip()
        work["sections"] = [{"id": "text", "label": "Prayer", "blocks": [{"type": "prose", "paragraphs": [prose]}]}]
    return write_work(work)


def parse_apocrypha() -> list[dict]:
    raw = parse_apocrypha_raw()
    works = []
    mapping = [
        ("1-esdras", "1 Esdras", "The First Book of Esdras, King James Apocrypha", ["1 Esdras", "Apocrypha"]),
        ("2-esdras", "2 Esdras", "The Second Book of Esdras, King James Apocrypha", ["2 Esdras", "Apocrypha"]),
        ("tobit", "Tobit", "The Book of Tobit, King James Apocrypha", ["Tobit", "Apocrypha"]),
        ("judith", "Judith", "The Book of Judith, King James Apocrypha", ["Judith", "Apocrypha"]),
        ("rest-of-esther", "Rest of Esther", "The Rest of the Chapters of the Book of Esther", ["Additions to Esther", "Apocrypha"]),
        ("wisdom-of-solomon", "Wisdom of Solomon", "The Wisdom of Solomon, King James Apocrypha", ["Wisdom of Solomon", "Apocrypha"]),
        ("sirach", "Sirach", "The Wisdom of Jesus the Son of Sirach, or Ecclesiasticus", ["Sirach", "Ecclesiasticus", "Apocrypha"]),
        ("prayer-of-manasseh", "Prayer of Manasseh", "The Prayer of Manasses King of Judah", ["Prayer of Manasseh", "Apocrypha"]),
        ("1-maccabees", "1 Maccabees", "The First Book of the Maccabees", ["1 Maccabees", "Apocrypha"]),
        ("2-maccabees", "2 Maccabees", "The Second Book of the Maccabees", ["2 Maccabees", "Apocrypha"]),
    ]
    order = 1
    for slug, title, full, aliases in mapping[:7]:
        works.append(apocrypha_work(slug, title, full, order, raw[slug], aliases))
        order += 1
    baruch_chapters = dict(raw["baruch"])
    # append Epistle of Jeremiah as later chapters if numbered 6, else as extra chapter
    jeremy = raw["epistle-of-jeremy"]
    if jeremy:
        next_ch = max(baruch_chapters) + 1 if baruch_chapters else 6
        if 6 in jeremy or (jeremy and min(jeremy) >= 6):
            baruch_chapters.update(jeremy)
        else:
            baruch_chapters[next_ch] = [line for lines in jeremy.values() for line in lines]
    works.append(apocrypha_work("baruch", "Baruch", "The Book of Baruch, with the Epistle of Jeremiah", order, baruch_chapters, ["Baruch", "Epistle of Jeremiah", "Apocrypha"]))
    order += 1
    works.append(apocrypha_work("prayer-of-manasseh", "Prayer of Manasseh", "The Prayer of Manasses King of Judah", order, raw["prayer-of-manasseh"], ["Prayer of Manasseh", "Apocrypha"]))
    order += 1
    daniel_sections = []
    for slug, label in (
        ("song-of-the-three", "Song of the Three Holy Children"),
        ("susanna", "Susanna"),
        ("bel-and-the-dragon", "Bel and the Dragon"),
    ):
        for section in verse_sections(raw[slug]):
            section["id"] = f"{slug}-{section['id']}"
            section["label"] = f"{label} · {section['label']}"
            daniel_sections.append(section)
    daniel = {
        "slug": "additions-to-daniel",
        "title": "Additions to Daniel",
        "fullTitle": "Song of the Three Holy Children, Susanna, and Bel and the Dragon",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "King James Version Apocrypha",
        "date": "1611",
        "byline": "King James Version · 1611 Apocrypha · Public domain",
        "why": WHY["additions-to-daniel"],
        "sourceNote": "1611 King James Version Apocrypha, as transcribed in Project Gutenberg eBook #124. Gutenberg header, footer, license, and trademark removed. Public domain in the United States.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Additions to Daniel", "Susanna", "Bel and the Dragon", "Apocrypha"],
        "sections": daniel_sections,
    }
    works.append(write_work(daniel))
    order += 1
    for slug, title, full, aliases in mapping[8:]:
        works.append(apocrypha_work(slug, title, full, order, raw[slug], aliases))
        order += 1
    return works, order


ROMAN = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10,
    "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20,
    "XXI": 21, "XXII": 22, "XXIII": 23, "XXIV": 24, "XXV": 25, "XXVI": 26, "XXVII": 27, "XXVIII": 28, "XXIX": 29, "XXX": 30,
    "XXXI": 31, "XXXII": 32, "XXXIII": 33, "XXXIV": 34, "XXXV": 35, "XXXVI": 36, "XXXVII": 37, "XXXVIII": 38, "XXXIX": 39, "XL": 40,
    "XLI": 41, "XLII": 42, "XLIII": 43, "XLIV": 44, "XLV": 45, "XLVI": 46, "XLVII": 47, "XLVIII": 48, "XLIX": 49, "L": 50,
    "LI": 51, "LII": 52, "LIII": 53, "LIV": 54, "LV": 55, "LVI": 56, "LVII": 57, "LVIII": 58, "LIX": 59, "LX": 60,
    "LXI": 61, "LXII": 62, "LXIII": 63, "LXIV": 64, "LXV": 65, "LXVI": 66, "LXVII": 67, "LXVIII": 68, "LXIX": 69, "LXX": 70,
    "LXXI": 71, "LXXII": 72, "LXXIII": 73, "LXXIV": 74, "LXXV": 75, "LXXVI": 76, "LXXVII": 77, "LXXVIII": 78, "LXXIX": 79, "LXXX": 80,
    "LXXXI": 81, "LXXXII": 82, "LXXXIII": 83, "LXXXIV": 84, "LXXXV": 85, "LXXXVI": 86, "LXXXVII": 87, "LXXXVIII": 88, "LXXXIX": 89, "XC": 90,
    "XCI": 91, "XCII": 92, "XCIII": 93, "XCIV": 94, "XCV": 95, "XCVI": 96, "XCVII": 97, "XCVIII": 98, "XCIX": 99, "C": 100,
    "CI": 101, "CII": 102, "CIII": 103, "CIV": 104, "CV": 105, "CVI": 106, "CVII": 107, "CVIII": 108,
}


def parse_enoch(order: int) -> dict:
    path = fetch(GUTENBERG["enoch-77935.txt"], CACHE / "enoch-77935.txt")
    body = gutenberg_body(path.read_text(encoding="utf-8"))
    start = body.find("THE BOOK OF ENOCH\n                                I-XXXVI.")
    if start < 0:
        start = body.find("I. 1. The words of the blessing of Enoch")
    end = body.find("Transcriber")
    text = body[start:end if end > 0 else None]
    text = re.sub(r"_([^_]+)_", r"\1", text)
    text = text.replace("=", "")
    chapters: dict[int, list[str]] = {}
    current = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal buf
        para = clean_ws(" ".join(buf))
        if current and para:
            chapters.setdefault(current, []).append(para)
        buf = []

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("Footnote") or line.startswith("THE BOOK OF ENOCH") or re.match(r"^[IVX]+-[IVX]+\.", line):
            continue
        match = re.match(r"^([IVXLC]+)\.\s+(.*)$", line)
        if match and match.group(1) in ROMAN and (match.group(2)[:1].isdigit() or match.group(2).startswith("The") or match.group(2).startswith("Another") or True):
            # chapter heading like "I. 1. The words" or "CVIII. AN APPENDIX"
            if match.group(2)[:2].rstrip(".").isdigit() or match.group(2).startswith("1"):
                flush()
                current = ROMAN[match.group(1)]
                buf = [match.group(2)]
                continue
            if match.group(1) in ROMAN and not match.group(2)[:1].isdigit() and len(match.group(2)) < 80:
                flush()
                current = ROMAN[match.group(1)]
                continue
        if current:
            buf.append(line)
    flush()
    if len(chapters) < 100:
        raise SystemExit(f"1 Enoch chapters parsed: {len(chapters)}")
    work = {
        "slug": "1-enoch",
        "title": "1 Enoch",
        "fullTitle": "The Book of Enoch, R. H. Charles translation, 1917",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "R. H. Charles",
        "date": "1917",
        "byline": "R. H. Charles · 1917 · Public domain",
        "why": WHY["1-enoch"],
        "sourceNote": "R. H. Charles, The Book of Enoch (London: SPCK, 1917), Project Gutenberg eBook #77935. Translation only; the modern Gutenberg apparatus and the introductory essays are omitted. Public domain in the United States.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Enoch", "1 Enoch", "Book of Enoch", "R. H. Charles"],
        "sections": [
            {"id": f"ch-{n}", "label": f"Chapter {n}", "blocks": [{"type": "prose", "paragraphs": chapters[n]}]}
            for n in sorted(chapters)
        ],
    }
    print(f"ENOCH chapters {len(chapters)}")
    return write_work(work)


def parse_jubilees(order: int) -> dict:
    sections = []
    for number in range(1, 51):
        dest = CACHE / "jubilees" / f"{number}.htm"
        fetch(f"https://ccel.org/c/charles/otpseudepig/jubilee/{number}.htm", dest)
        html = dest.read_text(encoding="utf-8", errors="replace")
        items = re.findall(r"<LI>(.*?)</LI>|<li>(.*?)</li>", html, flags=re.S | re.I)
        lines = []
        if items:
            for index, pair in enumerate(items, start=1):
                raw = pair[0] or pair[1]
                text = clean_ws(re.sub(r"<[^>]+>", " ", raw))
                if text:
                    lines.append(f"{index} {text}")
        else:
            text = html_to_text(html)
            lines = [text]
        sections.append({"id": f"ch-{number}", "label": f"Chapter {number}", "blocks": [{"type": "verse", "lines": lines}]})
    work = {
        "slug": "jubilees",
        "title": "Jubilees",
        "fullTitle": "The Book of Jubilees, R. H. Charles translation",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "R. H. Charles",
        "date": "1913",
        "byline": "R. H. Charles · 1913 · Public domain",
        "why": WHY["jubilees"],
        "sourceNote": "R. H. Charles, The Book of Jubilees, as printed in The Apocrypha and Pseudepigrapha of the Old Testament (Oxford, 1913). CCEL transcription of that public-domain edition. Introductory essays omitted.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Jubilees", "Little Genesis", "R. H. Charles"],
        "sections": sections,
    }
    print("JUBILEES 50 ch")
    return write_work(work)


def parse_2enoch(order: int) -> dict:
    dest = CACHE / "2enoch-fbe.html"
    fetch(
        "https://en.wikisource.org/w/api.php?action=parse&page="
        + urllib.parse.quote("The Forgotten Books of Eden/The Book of the Secrets of Enoch")
        + "&prop=text&format=json&disableeditsection=1",
        dest,
    )
    html = json.loads(dest.read_text(encoding="utf-8"))["parse"]["text"]["*"]
    text = html_to_text(html)
    start = text.find("Chapter 1")
    if start < 0:
        start = text.find("There was a wise man")
    text = text[start:]
    sections = []
    parts = re.split(r"Chapter\s+(\d+)", text)
    # parts[0] preamble, then number, body, number, body...
    if len(parts) < 5:
        raise SystemExit("2 Enoch chapters not found")
    seen: dict[int, str] = {}
    if parts[0].strip() and "There was a wise man" in parts[0]:
        seen[1] = clean_ws(parts[0])
    for index in range(1, len(parts), 2):
        number = int(parts[index])
        body = clean_ws(parts[index + 1])
        if number not in seen or len(body) > len(seen[number]):
            seen[number] = body
    for number in sorted(seen):
        body = seen[number]
        verses = re.split(r"\s+(?=\d+\s+[A-Z“\"'])", body)
        lines = [clean_ws(item) for item in verses if clean_ws(item)]
        sections.append({"id": f"ch-{number}", "label": f"Chapter {number}", "blocks": [{"type": "verse", "lines": lines or [body]}]})
    if len(sections) < 60:
        raise SystemExit(f"2 Enoch chapters parsed: {len(sections)}")
    work = {
        "slug": "2-enoch",
        "title": "2 Enoch",
        "fullTitle": "The Book of the Secrets of Enoch, 1928 public-domain English",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "W. R. Morfill / R. H. Charles tradition",
        "date": "1928",
        "byline": "Secrets of Enoch · 1928 printing · Public domain",
        "why": WHY["2-enoch"],
        "sourceNote": "The Book of the Secrets of Enoch as printed in The Forgotten Books of Eden (1928), Wikisource transcription. Pre-1931 public domain. Charles edited the 1896 Morfill edition and the 1913 Forbes/Charles edition; this shelf uses the complete 1928 reading text.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["2 Enoch", "Secrets of Enoch", "Slavonic Enoch"],
        "sections": sections,
    }
    print(f"2 ENOCH chapters {len(sections)}")
    return write_work(work)


def parse_didache(order: int) -> dict:
    dest = CACHE / "didache-anf07.html"
    fetch("https://www.tertullian.org/fathers2/ANF-07/anf07-36.htm", dest)
    html = dest.read_text(encoding="utf-8", errors="replace")
    text = html_to_text(html)
    start = text.rfind("Chapter I.-The Two Ways")
    if start < 0:
        start = text.rfind("Chapter I")
    text = text[start:]
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"Chapter\s+([IVX]+)\.?\s*-?", text)
    romans = {name: index for index, name in enumerate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI"], start=1)}
    found: dict[str, str] = {}
    for index in range(1, len(parts), 2):
        roman = parts[index]
        if roman not in romans:
            continue
        body = clean_ws(parts[index + 1])
        body = re.sub(r"^\d+\s*", "", body)
        body = re.sub(r"^[^.]{0,90}\.\s*", "", body, count=1)
        if body:
            found[roman] = body
    sections = [
        {"id": f"ch-{romans[roman]}", "label": f"Chapter {romans[roman]}", "blocks": [{"type": "prose", "paragraphs": [found[roman]]}]}
        for roman in romans
        if roman in found
    ]
    if len(sections) != 16:
        raise SystemExit(f"Didache chapters parsed: {len(sections)}")
    work = {
        "slug": "didache",
        "title": "Didache",
        "fullTitle": "The Teaching of the Twelve Apostles",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "M. B. Riddle, Ante-Nicene Fathers",
        "date": "1886",
        "byline": "Ante-Nicene Fathers Vol. VII · 1886 · Public domain",
        "why": WHY["didache"],
        "sourceNote": "The Didache, translated by M. B. Riddle, Ante-Nicene Fathers, Volume VII (Buffalo, 1886). Transcription of that public-domain edition. Introductory notices and footnotes omitted.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": ["Didache", "Teaching of the Twelve Apostles"],
        "sections": sections,
    }
    print("DIDACHE 16 ch")
    return write_work(work)


def strip_anf(text: str) -> str:
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"_([^_]+)_", r"\1", text)
    return text


def parse_anf_work(slug: str, title: str, start_pat: str, end_pat: str, order: int, source: str, aliases: list[str]) -> dict:
    path = fetch(GUTENBERG["anf-77576.txt"], CACHE / "anf-77576.txt")
    body = gutenberg_body(path.read_text(encoding="utf-8"))
    start = body.find(start_pat)
    end = body.find(end_pat, start + 10)
    if start < 0 or end < 0:
        raise SystemExit(f"ANF bounds missing for {slug}")
    chunk = strip_anf(body[start:end])
    sections = []
    current = {"id": "text", "label": title, "blocks": [{"type": "prose", "paragraphs": []}]}
    paragraphs: list[str] = []
    buf: list[str] = []

    def flush_para() -> None:
        nonlocal buf
        para = clean_ws(" ".join(buf))
        if para:
            paragraphs.append(para)
        buf = []

    for raw in chunk.splitlines():
        line = raw.strip()
        if not line:
            flush_para()
            continue
        if line.startswith("Footnote") or re.match(r"^\[\d+\]", line):
            continue
        heading = re.match(r"^(BOOK .+|VISION .+|COMMANDMENT .+|SIMILITUDE .+|CHAP\. .+)$", line)
        if heading:
            flush_para()
            if paragraphs:
                current["blocks"] = [{"type": "prose", "paragraphs": paragraphs}]
                sections.append(current)
                paragraphs = []
            label = clean_ws(line.title() if line.isupper() else line)
            current = {"id": re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-"), "label": label, "blocks": []}
            continue
        buf.append(line)
    flush_para()
    if paragraphs:
        current["blocks"] = [{"type": "prose", "paragraphs": paragraphs}]
        sections.append(current)
    work = {
        "slug": slug,
        "title": title,
        "fullTitle": title,
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "Roberts and Donaldson",
        "date": "1870",
        "byline": "Ante-Nicene Christian Library · 1870 · Public domain",
        "why": WHY[slug],
        "sourceNote": source,
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": aliases,
        "sections": sections or [{"id": "text", "label": title, "blocks": [{"type": "prose", "paragraphs": [clean_ws(chunk)]}]}],
    }
    print(f"ANF {title} sections {len(work['sections'])}")
    return write_work(work)


def parse_james(slug: str, title: str, page: str, start_marker: str, order: int, aliases: list[str], cache_name: str) -> dict:
    dest = CACHE / cache_name
    fetch(
        "https://en.wikisource.org/w/api.php?action=parse&page="
        + urllib.parse.quote(page)
        + "&prop=text&format=json&disableeditsection=1",
        dest,
    )
    html = json.loads(dest.read_text(encoding="utf-8"))["parse"]["text"]["*"]
    text = html_to_text(html)
    pos = text.find(start_marker)
    if pos < 0:
        raise SystemExit(f"James start missing for {slug}")
    text = text[pos:]
    if slug == "infancy-gospel-of-thomas":
        cut = text.find("GREEK TEXT B")
        if cut > 0:
            text = text[:cut]
    paragraphs = [clean_ws(p) for p in re.split(r"\n+", text) if clean_ws(p)]
    work = {
        "slug": slug,
        "title": title,
        "fullTitle": f"{title}, M. R. James translation, 1924",
        "kind": "document",
        "shelf": "apocrypha",
        "order": order,
        "author": "M. R. James",
        "date": "1924",
        "byline": "M. R. James · 1924 · Public domain",
        "why": WHY[slug],
        "sourceNote": "M. R. James, The Apocryphal New Testament (Oxford: Clarendon Press, 1924). Wikisource transcription of that public-domain edition. James’s introductory remarks are omitted from the reading text where the translation itself begins.",
        "provenance": "us-public-domain-pre-1931",
        "searchAliases": aliases,
        "sections": [{"id": "text", "label": title, "blocks": [{"type": "prose", "paragraphs": paragraphs}]}],
    }
    print(f"JAMES {title} paras {len(paragraphs)}")
    return write_work(work)


def parse_companion(order: int) -> dict:
    sections = []
    for item in COMPANION_SECTIONS:
        sections.append(
            {
                "id": item["id"],
                "label": item["label"],
                "blocks": [{"type": "prose", "paragraphs": item["paragraphs"]}],
            }
        )
    work = {
        "slug": "gospel-of-judas-companion",
        "title": "Gospel of Judas & Nag Hammadi",
        "fullTitle": "Modern Manuscript Discoveries: an original Mental Bunker companion",
        "kind": "essay",
        "shelf": "companion",
        "order": order,
        "author": "Mental Bunker",
        "date": "2026",
        "byline": "Original Mental Bunker writing · 2026",
        "why": WHY["gospel-of-judas-companion"],
        "sourceNote": "Original Mental Bunker writing. Historical dates and book titles are public facts. No modern copyrighted translation of the Gospel of Judas or the Nag Hammadi library is copied or paraphrased here.",
        "provenance": "original",
        "searchAliases": ["Gospel of Judas", "Nag Hammadi", "Gospel of Thomas", "Gospel of Philip", "Gospel of Truth", "Codex Tchacos"],
        "sections": sections,
    }
    print("COMPANION")
    return write_work(work)


def write_collection(index_works: list[dict]) -> None:
    collection = {
        "id": "v-08",
        "slug": "v-08-sacred-texts",
        "guideId": "V-08",
        "title": "Sacred Texts & Non-Canonical Scriptures",
        "wing": "vault",
        "category": "literature-classics",
        "dataDir": "sacred-texts",
        "summary": "King James Bible, JPS 1917 Torah, Pickthall 1930 Quran, the 1611 Apocrypha, Enoch, Jubilees, and an original companion on the Gospel of Judas and Nag Hammadi.",
        "why": COLLECTION_WHY,
        "canonNote": COLLECTION_CANON,
        "sourceNote": COLLECTION_SOURCE,
        "provenance": "us-public-domain-pre-1931",
        "updated": "2026-12-19",
        "hubSubtitle": HUB_SUBTITLE,
        "zipLabel": ZIP_LABEL,
        "zipNote": ZIP_NOTE,
        "files": {
            "prefix": "sacred-texts",
            "zip": "sacred-texts-complete.zip",
            "omnibus": {
                "kjv-ot": "sacred-texts-kjv-old-testament.pdf",
                "kjv-nt": "sacred-texts-kjv-new-testament.pdf",
                "torah": "sacred-texts-torah-jps-1917.pdf",
                "quran": "sacred-texts-quran-pickthall-1930.pdf",
                "apocrypha": "sacred-texts-noncanonical-apocrypha.pdf",
            },
        },
        "shelves": SHELVES,
    }
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "collection.json").write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    index = {
        "source": "Project Gutenberg, Wikisource, CCEL, and original Mental Bunker writing",
        "sourceNote": COLLECTION_SOURCE,
        "workCount": len(index_works),
        "works": index_works,
    }
    (DATA / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    stub = {
        "collectionId": "v-08",
        "slug": "v-08-sacred-texts",
        "title": "Sacred Texts & Non-Canonical Scriptures",
        "generated": "2026-12-19",
        "workCount": len(index_works),
        "zip": {
            "filename": "sacred-texts-complete.zip",
            "bytes": 0,
            "sha256": "",
            "contents": "README.txt, manifest.json, and pdfs/ — one US Letter PDF for every work. The five omnibus volumes are separate downloads, not inside this ZIP.",
        },
        "omnibus": [
            {"id": "kjv-ot", "title": "King James Old Testament", "filename": "sacred-texts-kjv-old-testament.pdf", "bytes": 0, "pages": 0, "sha256": "", "works": 39},
            {"id": "kjv-nt", "title": "King James New Testament", "filename": "sacred-texts-kjv-new-testament.pdf", "bytes": 0, "pages": 0, "sha256": "", "works": 27},
            {"id": "torah", "title": "Torah, JPS 1917", "filename": "sacred-texts-torah-jps-1917.pdf", "bytes": 0, "pages": 0, "sha256": "", "works": 5},
            {"id": "quran", "title": "Quran, Pickthall 1930", "filename": "sacred-texts-quran-pickthall-1930.pdf", "bytes": 0, "pages": 0, "sha256": "", "works": 12},
            {"id": "apocrypha", "title": "Non-Canonical & Apocrypha", "filename": "sacred-texts-noncanonical-apocrypha.pdf", "bytes": 0, "pages": 0, "sha256": "", "works": 21},
        ],
        "works": [
            {
                "slug": work["slug"],
                "title": work["title"],
                "shelf": work["shelf"],
                "filename": f"{work['slug']}.pdf",
                "bytes": 0,
                "pages": 0,
                "sha256": "",
            }
            for work in index_works
        ],
    }
    (ROOT / "src" / "data" / "collections" / "sacred-texts-manifest.json").write_text(json.dumps(stub, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    if WORKS.exists():
        for old in WORKS.glob("*.json"):
            old.unlink()
    index: list[dict] = []
    index.extend(parse_kjv())
    index.extend(parse_torah())
    index.extend(parse_quran())
    apoc, next_order = parse_apocrypha()
    index.extend(apoc)
    index.append(parse_enoch(next_order))
    index.append(parse_jubilees(next_order + 1))
    index.append(parse_2enoch(next_order + 2))
    index.append(parse_didache(next_order + 3))
    index.append(
        parse_james(
            "gospel-of-peter",
            "Gospel of Peter",
            "The Apocryphal New Testament (1924)/Passion Gospels/The Gospel of Peter",
            "FRAGMENT I",
            next_order + 4,
            ["Gospel of Peter"],
            "james-peter.html",
        )
    )
    index.append(
        parse_james(
            "protevangelium-of-james",
            "Protevangelium of James",
            "The Apocryphal New Testament (1924)/Infancy Gospels/The Book of James",
            "I. 1 In the histories",
            next_order + 5,
            ["Protevangelium", "Book of James", "Infancy Gospel"],
            "james-james.html",
        )
    )
    index.append(
        parse_james(
            "infancy-gospel-of-thomas",
            "Infancy Gospel of Thomas",
            "The Apocryphal New Testament (1924)/Infancy Gospels/The Gospel of Thomas",
            "I. I, Thomas the Israelite",
            next_order + 6,
            ["Infancy Gospel of Thomas", "Gospel of Thomas"],
            "james-thomas.html",
        )
    )
    index.append(
        parse_anf_work(
            "epistle-of-barnabas",
            "Epistle of Barnabas",
            "THE EPISTLE OF BARNABAS.[457]",
            "THE EPISTLES OF IGNATIUS.",
            next_order + 7,
            "Epistle of Barnabas, Ante-Nicene Christian Library, Volume I (Edinburgh, 1870), Project Gutenberg eBook #77576. Introductory notice and footnotes omitted.",
            ["Epistle of Barnabas", "Barnabas"],
        )
    )
    index.append(
        parse_anf_work(
            "shepherd-of-hermas",
            "Shepherd of Hermas",
            "BOOK FIRST.—VISIONS.",
            "INDEX OF SUBJECTS.",
            next_order + 8,
            "The Pastor of Hermas, Ante-Nicene Christian Library, Volume I (Edinburgh, 1870), Project Gutenberg eBook #77576. Introductory notice and footnotes omitted.",
            ["Shepherd of Hermas", "Pastor of Hermas"],
        )
    )
    index.append(parse_companion(1))
    # companion order on its shelf is 1; global order stays last in index
    write_collection(index)
    print(f"wrote {len(index)} works")


if __name__ == "__main__":
    main()
