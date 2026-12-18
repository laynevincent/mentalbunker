#!/usr/bin/env python3
"""Parse a verified Project Gutenberg #100 text into per-work JSON.

The raw file is the U.S. public-domain Complete Works (eBook #100). This
script keeps the works and drops the Gutenberg header, footer, license, and
trademark. It does not keep The Two Noble Kinsmen: that collaboration sits
outside the 36 First Folio plays + Pericles canon this shelf uses.

Output (committed):
  src/data/collections/shakespeare/works/<slug>.json
  src/data/collections/shakespeare/index.json

The raw Gutenberg file is never written into the repository.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKS_DIR = ROOT / "src" / "data" / "collections" / "shakespeare" / "works"
INDEX_PATH = ROOT / "src" / "data" / "collections" / "shakespeare" / "index.json"
RAW_URL = "https://www.gutenberg.org/cache/epub/100/pg100.txt"
RAW_CACHE = Path("/tmp/pg100.txt")

# Gutenberg title → shelf metadata. `order` is the reading order inside the shelf.
# Titles use the file's own apostrophe (U+2019).
CATALOG = [
    ("THE SONNETS", "the-sonnets", "The Sonnets", "sonnets", "poetry", 1),
    ("ALL’S WELL THAT ENDS WELL", "alls-well-that-ends-well", "All’s Well That Ends Well", "play", "comedies", 12),
    ("THE TRAGEDY OF ANTONY AND CLEOPATRA", "antony-and-cleopatra", "Antony and Cleopatra", "play", "tragedies", 11),
    ("AS YOU LIKE IT", "as-you-like-it", "As You Like It", "play", "comedies", 10),
    ("THE COMEDY OF ERRORS", "the-comedy-of-errors", "The Comedy of Errors", "play", "comedies", 5),
    ("THE TRAGEDY OF CORIOLANUS", "coriolanus", "Coriolanus", "play", "tragedies", 2),
    ("CYMBELINE", "cymbeline", "Cymbeline", "play", "tragedies", 12),
    ("THE TRAGEDY OF HAMLET, PRINCE OF DENMARK", "hamlet", "Hamlet", "play", "tragedies", 8),
    ("THE FIRST PART OF KING HENRY THE FOURTH", "henry-iv-part-1", "Henry IV, Part 1", "play", "histories", 3),
    ("THE SECOND PART OF KING HENRY THE FOURTH", "henry-iv-part-2", "Henry IV, Part 2", "play", "histories", 4),
    ("THE LIFE OF KING HENRY THE FIFTH", "henry-v", "Henry V", "play", "histories", 5),
    ("THE FIRST PART OF HENRY THE SIXTH", "henry-vi-part-1", "Henry VI, Part 1", "play", "histories", 6),
    ("THE SECOND PART OF KING HENRY THE SIXTH", "henry-vi-part-2", "Henry VI, Part 2", "play", "histories", 7),
    ("THE THIRD PART OF KING HENRY THE SIXTH", "henry-vi-part-3", "Henry VI, Part 3", "play", "histories", 8),
    ("KING HENRY THE EIGHTH", "henry-viii", "Henry VIII", "play", "histories", 10),
    ("THE LIFE AND DEATH OF KING JOHN", "king-john", "King John", "play", "histories", 1),
    ("THE TRAGEDY OF JULIUS CAESAR", "julius-caesar", "Julius Caesar", "play", "tragedies", 6),
    ("THE TRAGEDY OF KING LEAR", "king-lear", "King Lear", "play", "tragedies", 9),
    ("LOVE’S LABOUR’S LOST", "loves-labours-lost", "Love’s Labour’s Lost", "play", "comedies", 7),
    ("THE TRAGEDY OF MACBETH", "macbeth", "Macbeth", "play", "tragedies", 7),
    ("MEASURE FOR MEASURE", "measure-for-measure", "Measure for Measure", "play", "comedies", 4),
    ("THE MERCHANT OF VENICE", "the-merchant-of-venice", "The Merchant of Venice", "play", "comedies", 9),
    ("THE MERRY WIVES OF WINDSOR", "the-merry-wives-of-windsor", "The Merry Wives of Windsor", "play", "comedies", 3),
    ("A MIDSUMMER NIGHT’S DREAM", "a-midsummer-nights-dream", "A Midsummer Night’s Dream", "play", "comedies", 8),
    ("MUCH ADO ABOUT NOTHING", "much-ado-about-nothing", "Much Ado About Nothing", "play", "comedies", 6),
    ("THE TRAGEDY OF OTHELLO, THE MOOR OF VENICE", "othello", "Othello", "play", "tragedies", 10),
    ("PERICLES, PRINCE OF TYRE", "pericles", "Pericles", "play", "tragedies", 13),
    ("THE LIFE AND DEATH OF KING RICHARD THE SECOND", "richard-ii", "Richard II", "play", "histories", 2),
    ("KING RICHARD THE THIRD", "richard-iii", "Richard III", "play", "histories", 9),
    ("THE TRAGEDY OF ROMEO AND JULIET", "romeo-and-juliet", "Romeo and Juliet", "play", "tragedies", 4),
    ("THE TAMING OF THE SHREW", "the-taming-of-the-shrew", "The Taming of the Shrew", "play", "comedies", 11),
    ("THE TEMPEST", "the-tempest", "The Tempest", "play", "comedies", 1),
    ("THE LIFE OF TIMON OF ATHENS", "timon-of-athens", "Timon of Athens", "play", "tragedies", 5),
    ("THE TRAGEDY OF TITUS ANDRONICUS", "titus-andronicus", "Titus Andronicus", "play", "tragedies", 3),
    ("TROILUS AND CRESSIDA", "troilus-and-cressida", "Troilus and Cressida", "play", "tragedies", 1),
    ("TWELFTH NIGHT; OR, WHAT YOU WILL", "twelfth-night", "Twelfth Night", "play", "comedies", 13),
    ("THE TWO GENTLEMEN OF VERONA", "the-two-gentlemen-of-verona", "The Two Gentlemen of Verona", "play", "comedies", 2),
    ("THE TWO NOBLE KINSMEN", None, None, "skip", None, 0),
    ("THE WINTER’S TALE", "the-winters-tale", "The Winter’s Tale", "play", "comedies", 14),
    ("A LOVER’S COMPLAINT", "a-lovers-complaint", "A Lover’s Complaint", "poem", "poetry", 4),
    ("THE PASSIONATE PILGRIM", "the-passionate-pilgrim", "The Passionate Pilgrim", "poem", "poetry", 5),
    ("THE PHOENIX AND THE TURTLE", "the-phoenix-and-the-turtle", "The Phoenix and the Turtle", "poem", "poetry", 6),
    ("THE RAPE OF LUCRECE", "the-rape-of-lucrece", "The Rape of Lucrece", "poem", "poetry", 3),
    ("VENUS AND ADONIS", "venus-and-adonis", "Venus and Adonis", "poem", "poetry", 2),
]

ROMAN = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8,
    "IX": 9, "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15,
    "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20, "XXI": 21,
}
ROMAN_LINE = re.compile(r"^(?=[IVX]+$)M{0,4}(?:X{0,3})(?:IX|IV|V?I{0,3})$")
ACT_RE = re.compile(r"^ACT ([IVXLC]+)\.?$")
SCENE_RE = re.compile(r"^SCENE ([IVXLC]+)\.\s*(.*)$")
LOCALE_RE = re.compile(r"^SCENE[:.]\s*(.*)$")
PART_RE = re.compile(r"^(?:THE )?(PROLOGUE|EPILOGUE|INDUCTION)\.?$")
SPEAKER_RE = re.compile(r"^([A-Z][A-Z0-9 &'’,.\-]{0,55})\.$")
LINE_NO_RE = re.compile(r"\s{2,}\d{1,4}\s*$")
BANNED = (
    "project gutenberg",
    "www.gutenberg",
    "gutenberg literary",
    "gutenberg-tm",
    "gutenberg™",
    "end of the project",
    "start of the project",
    "ebook #100",
    "world library",
)

REQUIRED = {
    "hamlet": ["To be, or not to be, that is the question", "Go, bid the soldiers shoot."],
    "macbeth": ["Tomorrow, and tomorrow, and tomorrow", "Out, out, brief candle"],
    "romeo-and-juliet": ["wherefore art thou Romeo", "Than this of Juliet and her Romeo."],
    "the-tempest": ["We are such stuff", "As dreams are made on", "Let your indulgence set me free."],
    "henry-v": ["O for a Muse of fire"],
    "julius-caesar": ["Friends, Romans, countrymen, lend me your ears"],
    "the-merchant-of-venice": ["The quality of mercy is not strain"],
    "as-you-like-it": ["All the world's a stage"],
    "richard-iii": ["Now is the winter of our discontent"],
    "a-midsummer-nights-dream": ["what fools these mortals be"],
    "othello": ["loved not wisely, but too well"],
    "the-sonnets": ["Shall I compare thee to a summer's day", "Let me not to the marriage of true minds"],
}


def download(path: Path) -> None:
    if path.exists() and path.stat().st_size > 1_000_000:
        return
    print(f"downloading {RAW_URL}")
    urllib.request.urlretrieve(RAW_URL, path)


def load_body(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    start = text.find("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = text.find("*** END OF THE PROJECT GUTENBERG EBOOK")
    if start < 0 or end < 0 or end <= start:
        raise SystemExit("Gutenberg start/end markers not found; refusing to parse.")
    body = text[start:end]
    # Drop the marker line itself. Everything after END is the license.
    lines = body.splitlines()
    if lines and lines[0].startswith("*** START"):
        lines = lines[1:]
    blob = "\n".join(lines).lower()
    if "project gutenberg license" in blob or "section 1. general terms" in blob:
        raise SystemExit("License text leaked into the body slice.")
    return lines


def slice_works(lines: list[str]) -> list[tuple[tuple, list[str]]]:
    """Cut the file on the first column-0 occurrence of each catalog title."""
    titles = [row[0] for row in CATALOG]
    cursor = 0
    found: list[tuple[int, tuple]] = []
    for row in CATALOG:
        title = row[0]
        idx = None
        for i in range(cursor, len(lines)):
            if lines[i] == title:
                idx = i
                break
        if idx is None:
            raise SystemExit(f"Missing work title: {title}")
        found.append((idx, row))
        cursor = idx + 1
    chunks = []
    for n, (idx, row) in enumerate(found):
        end = found[n + 1][0] if n + 1 < len(found) else len(lines)
        chunks.append((row, lines[idx:end]))
    # Guard: titles we did not intend must not be the only contents.
    if len(chunks) != len(titles):
        raise SystemExit("Work slice count does not match the catalog.")
    return chunks


def is_body_header(raw: str) -> bool:
    stripped = raw.strip()
    if not stripped:
        return False
    if ACT_RE.fullmatch(stripped):
        return True
    if PART_RE.fullmatch(stripped):
        return True
    if SCENE_RE.match(stripped) and not raw[:1].isspace():
        return True
    return False


def is_wrap(raw: str) -> bool:
    stripped = raw.strip()
    if not stripped:
        return False
    first = stripped[0]
    return first.islower() or first in "—–"


def clean_direction(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    wrapped = re.fullmatch(r"\[_([^_\]]+)_\]", text)
    if wrapped:
        return wrapped.group(1).strip()
    wrapped = re.fullmatch(r"\[(.+)\]", text)
    if wrapped and "_" not in text:
        return wrapped.group(1).strip()
    # [_Exeunt._] with trailing words, or a leading stage bracket.
    text = re.sub(r"\[_([^_\]]+)_\]", r"\1", text)
    text = text.replace("_", "")
    return re.sub(r"\s+", " ", text).strip(" []")


def strip_line_number(text: str) -> str:
    return LINE_NO_RE.sub("", text).rstrip()


def roman_slug(label: str) -> str:
    token = label.strip().upper().replace(".", "")
    if token in ROMAN:
        return str(ROMAN[token])
    slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    return slug or "part"


def new_scene(act_id: str, label: str, setting: str = "") -> dict:
    token = label.split()[-1].upper().rstrip(".")
    if label.lower().startswith("scene") and token in ROMAN:
        bit = f"scene-{ROMAN[token]}"
    else:
        bit = roman_slug(label)
    return {"id": f"{act_id}-{bit}", "label": label, "setting": setting.strip(), "blocks": []}


def is_hard_direction(raw: str) -> bool:
    """A stage direction, not a verse line that happens to begin with Enter."""
    stripped = raw.strip()
    if not stripped:
        return False
    # A bracket with nothing after it is a direction. "[_Reads._] Horatio…" is a speech.
    if stripped.startswith("[") and re.fullmatch(r"\[.*?\]\.?", stripped):
        return True
    if re.match(r"^(?:Enter|Exit|Exeunt|Re-enter|Reenter|Flourish|Alarums?|Hautboys|Thunder|Sennet|Manet|Manent)\b", stripped):
        if stripped.endswith((",", ";", ":")):
            return False
        return True
    return False


def finish_speech(speech: dict) -> dict:
    """Drop the underscore wrapper around a wholly italic speech (a prologue posy, a song)."""
    lines = speech.get("lines") or []
    if not lines:
        return speech
    first = lines[0].lstrip()
    last = lines[-1].rstrip()
    if first.startswith("_") and last.endswith("_") and not (len(lines) == 1 and first.count("_") > 1):
        lines[0] = first[1:].lstrip()
        lines[-1] = last[:-1].rstrip()
        speech["lines"] = [line for line in lines if line.strip()]
        speech["italic"] = True
    return speech


def new_act(label: str) -> dict:
    act_id = roman_slug(label) if label.lower().startswith("act") else roman_slug(label)
    if label.lower().startswith("act "):
        act_id = f"act-{ROMAN.get(label.split()[-1], roman_slug(label))}"
    return {"id": act_id, "label": label, "scenes": []}


def parse_play(chunk: list[str], meta: tuple) -> dict:
    _title, slug, display, _kind, shelf, order = meta
    dram_at = None
    for i, raw in enumerate(chunk):
        if raw.strip().startswith("Dramatis"):
            dram_at = i
            break
    if dram_at is None:
        raise SystemExit(f"{slug}: no dramatis personae")

    persons: list[str] = []
    locale = ""
    seen_locale = False
    i = dram_at + 1
    while i < len(chunk):
        raw = chunk[i]
        stripped = raw.strip()
        if not stripped:
            i += 1
            continue
        # A cast list can name PROLOGUE and EPILOGUE. Those are people, not the
        # body, until the locale line (or a real Act / Scene) is reached.
        if not seen_locale and LOCALE_RE.match(stripped) and not SCENE_RE.match(stripped):
            locale = LOCALE_RE.match(stripped).group(1).strip()
            i += 1
            while i < len(chunk) and chunk[i].strip() and is_wrap(chunk[i]) and not is_body_header(chunk[i]):
                locale = f"{locale} {chunk[i].strip()}".strip()
                i += 1
            seen_locale = True
            continue
        if seen_locale:
            break
        if not raw[:1].isspace() and (ACT_RE.fullmatch(stripped) or SCENE_RE.match(stripped)):
            break
        entry = stripped
        i += 1
        while i < len(chunk) and chunk[i].strip() and is_wrap(chunk[i]) and not is_body_header(chunk[i]):
            entry = f"{entry} {chunk[i].strip()}".strip()
            i += 1
        if entry not in {"THE END", "FINIS"}:
            persons.append(entry)

    acts: list[dict] = []
    act: dict | None = None
    scene: dict | None = None
    speech: dict | None = None
    direction: str | None = None
    last_speaker: str | None = None

    def close_speech() -> None:
        nonlocal speech
        if speech and speech["lines"] and scene is not None:
            scene["blocks"].append(finish_speech(speech))
        speech = None

    def close_direction() -> None:
        nonlocal direction
        if direction and scene is not None:
            text = clean_direction(direction)
            if text and text.upper() not in {"THE END", "FINIS"}:
                scene["blocks"].append({"type": "direction", "text": text})
        direction = None

    def ensure_act(label: str) -> None:
        nonlocal act, scene
        if act is None:
            act = new_act(label)
            acts.append(act)
            scene = None

    def ensure_scene(label: str, setting: str = "") -> None:
        nonlocal scene
        ensure_act("Opening")
        if scene is None:
            scene = new_scene(act["id"], label, setting)
            act["scenes"].append(scene)

    def start_part(label: str) -> None:
        nonlocal act, scene, speech, direction
        close_speech()
        close_direction()
        # Prologue and induction before any act become their own part.
        # An epilogue (or a later prologue/chorus heading) inside a play
        # becomes a scene so the act jump bar can still land on it.
        if act is None or label.lower() in {"prologue", "induction"} and not any(
            a["label"].lower().startswith("act") for a in acts
        ):
            act = new_act(label)
            acts.append(act)
            scene = new_scene(act["id"], label)
            act["scenes"].append(scene)
        else:
            ensure_act(act["label"] if act else "Act V")
            scene = new_scene(act["id"], label)
            act["scenes"].append(scene)
        speech = None
        direction = None

    while i < len(chunk):
        raw = chunk[i]
        stripped = raw.strip()
        if not stripped or stripped in {"THE END", "FINIS"}:
            close_speech()
            close_direction()
            i += 1
            continue

        act_m = ACT_RE.fullmatch(stripped)
        if act_m and not raw[:1].isspace():
            close_speech()
            close_direction()
            act = new_act(f"Act {act_m.group(1)}")
            acts.append(act)
            scene = None
            speech = None
            last_speaker = None
            i += 1
            continue

        part_m = PART_RE.fullmatch(stripped)
        if part_m and speech is None and not raw[:1].isspace():
            # "PROLOGUE." hard against the next line is a speaker (the
            # Mousetrap, Pyramus). A blank line after it is a real section.
            if i + 1 < len(chunk) and chunk[i + 1].strip():
                close_direction()
                close_speech()
                ensure_scene("Opening")
                last_speaker = part_m.group(1).upper()
                speech = {"type": "speech", "speaker": last_speaker, "lines": []}
                i += 1
                continue
            start_part(part_m.group(1).title())
            last_speaker = None
            i += 1
            continue

        scene_m = SCENE_RE.match(stripped)
        if scene_m and speech is None and not (raw[:1].isspace() and not stripped.startswith("SCENE")):
            # Contents-style "Scene I." (not SCENE) must not open a scene.
            if not stripped.startswith("SCENE "):
                scene_m = None
        if scene_m and speech is None:
            close_speech()
            close_direction()
            setting = scene_m.group(2).strip()
            i += 1
            while i < len(chunk) and chunk[i].strip() and is_wrap(chunk[i]) and not is_body_header(chunk[i]):
                setting = f"{setting} {chunk[i].strip()}".strip()
                i += 1
            ensure_act("Act I")
            scene = new_scene(act["id"], f"Scene {scene_m.group(1)}", setting)
            act["scenes"].append(scene)
            last_speaker = None
            continue

        if is_hard_direction(raw):
            close_speech()
            ensure_scene("Opening")
            direction = f"{direction} {stripped}".strip() if direction else stripped
            if stripped.startswith("[") and stripped.endswith("]"):
                close_direction()
            i += 1
            continue

        # Wrapped tail of a direction ("all in" / "black.").
        if direction and (raw[:1].isspace() or is_wrap(raw)):
            direction = f"{direction} {stripped}".strip()
            i += 1
            continue

        speaker_m = SPEAKER_RE.fullmatch(stripped) if speech is None else None
        if speaker_m and not stripped.startswith(("ACT ", "SCENE ")):
            close_direction()
            close_speech()
            ensure_scene("Opening")
            last_speaker = speaker_m.group(1)
            speech = {"type": "speech", "speaker": last_speaker, "lines": []}
            i += 1
            continue

        if speech is not None:
            text = strip_line_number(stripped)
            if speech["lines"] and is_wrap(raw) and not text.startswith("["):
                speech["lines"][-1] = f"{speech['lines'][-1]} {text}".strip()
            elif text:
                speech["lines"].append(text)
            i += 1
            continue

        # The same speaker continues after a direction, including an indented song.
        if last_speaker and scene is not None:
            close_direction()
            speech = {"type": "speech", "speaker": last_speaker, "lines": [strip_line_number(stripped)]}
            i += 1
            continue

        ensure_scene("Opening")
        close_direction()
        label = (scene["label"] if scene else "").upper()
        if label in {"PROLOGUE", "EPILOGUE", "INDUCTION"}:
            if (
                not scene["setting"]
                and not scene["blocks"]
                and len(stripped) < 90
                and stripped.endswith(".")
                and i + 1 < len(chunk)
            ):
                j = i + 1
                while j < len(chunk) and not chunk[j].strip():
                    j += 1
                if j < len(chunk) and (is_hard_direction(chunk[j]) or chunk[j][:1].isspace() or SPEAKER_RE.fullmatch(chunk[j].strip())):
                    scene["setting"] = stripped
                    i += 1
                    continue
            last_speaker = label
            speech = {"type": "speech", "speaker": label, "lines": [strip_line_number(stripped)]}
            i += 1
            continue

        if direction:
            direction = f"{direction} {stripped}"
        else:
            direction = stripped
        i += 1

    close_speech()
    close_direction()

    for part in acts:
        for sc in part["scenes"]:
            speakers = [b["speaker"] for b in sc["blocks"] if b["type"] == "speech"]
            if sc["label"] != "Opening" or not speakers:
                continue
            if all(name == "CHORUS" for name in speakers):
                sc["label"] = "Chorus"
                sc["id"] = f"{part['id']}-chorus"
            elif all(name == "PROLOGUE" for name in speakers):
                sc["label"] = "Prologue"
                sc["id"] = f"{part['id']}-prologue"
            elif all(name == "EPILOGUE" for name in speakers):
                sc["label"] = "Epilogue"
                sc["id"] = f"{part['id']}-epilogue"
        if part["label"] == "Opening" and len(part["scenes"]) == 1 and part["scenes"][0]["label"] in {"Prologue", "Epilogue", "Chorus"}:
            part["label"] = part["scenes"][0]["label"]
            part["id"] = roman_slug(part["label"])
            part["scenes"][0]["id"] = part["id"]

    # Drop empty opening shells.
    for part in acts:
        part["scenes"] = [sc for sc in part["scenes"] if sc["blocks"]]
    acts = [part for part in acts if part["scenes"]]

    return {
        "slug": slug,
        "title": display,
        "fullTitle": meta[0],
        "kind": "play",
        "shelf": shelf,
        "order": order,
        "locale": locale,
        "persons": persons,
        "acts": acts,
    }


def verse_line(raw: str, *, strip_numbers: bool) -> str:
    text = raw.rstrip("\n")
    indent = len(text) - len(text.lstrip(" "))
    body = text.strip()
    if strip_numbers:
        body = strip_line_number(body).strip()
    body = body.strip("_").strip()
    if not body:
        return ""
    if indent >= 2:
        return f"  {body}"
    return body


def is_prose_group(group: list[str]) -> bool:
    stripped = [g.strip() for g in group if g.strip()]
    if len(stripped) < 2:
        return len(stripped) == 1 and len(stripped[0]) > 90
    wraps = 0
    for raw in group[1:]:
        s = raw.strip()
        if s and s[0].islower():
            wraps += 1
    longest = max(len(s) for s in stripped)
    return wraps >= 1 and longest > 60


def mostly_caps(text: str) -> bool:
    letters = re.sub(r"[^A-Za-z]", "", text)
    if len(letters) < 3:
        return False
    return sum(ch.isupper() for ch in letters) / len(letters) > 0.85


def group_blocks(lines: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []
    for raw in lines:
        if raw.strip():
            current.append(raw)
        elif current:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def classify_group(group: list[str], *, strip_numbers: bool) -> dict:
    stripped = [g.strip() for g in group if g.strip()]
    if stripped and all(mostly_caps(s) for s in stripped) and len(stripped) <= 6:
        return {"type": "heading", "text": " ".join(s.strip("_") for s in stripped)}
    if any(s.startswith("_") or s.endswith("_") for s in stripped):
        lines = [verse_line(raw, strip_numbers=False) for raw in group]
        lines = [ln for ln in lines if ln]
        return {"type": "verse", "italic": True, "lines": lines}
    if is_prose_group(group):
        parts: list[str] = []
        buf = ""
        for raw in group:
            s = strip_line_number(raw.strip()).strip() if strip_numbers else raw.strip()
            if not s:
                continue
            if buf and is_wrap(raw):
                buf = f"{buf} {s}"
            elif buf:
                parts.append(buf)
                buf = s
            else:
                buf = s
        if buf:
            parts.append(buf)
        return {"type": "prose", "paragraphs": parts}
    lines = [verse_line(raw, strip_numbers=strip_numbers) for raw in group]
    lines = [ln for ln in lines if ln]
    return {"type": "verse", "lines": lines}


def parse_sonnets(chunk: list[str], meta: tuple) -> dict:
    sonnets = []
    number = None
    lines: list[str] = []

    def flush() -> None:
        nonlocal number, lines
        if number is None:
            return
        cleaned = [ln for ln in lines if ln]
        sonnets.append({"n": number, "lines": cleaned})
        number = None
        lines = []

    for raw in chunk[1:]:
        stripped = raw.strip()
        if not stripped or stripped in {"THE END", "FINIS", "THE SONNETS"}:
            continue
        if re.fullmatch(r"\d{1,3}", stripped):
            flush()
            number = int(stripped)
            continue
        if number is None:
            continue
        text = verse_line(raw, strip_numbers=False)
        if text:
            lines.append(text)
    flush()
    _title, slug, display, _kind, shelf, order = meta
    return {
        "slug": slug,
        "title": display,
        "fullTitle": meta[0],
        "kind": "sonnets",
        "shelf": shelf,
        "order": order,
        "sonnets": sonnets,
    }


def parse_pilgrim(chunk: list[str], meta: tuple) -> dict:
    sections = []
    current_label = None
    current_groups: list[list[str]] = []
    pending: list[str] = []

    def flush_group() -> None:
        if pending:
            current_groups.append(list(pending))
            pending.clear()

    def flush_section() -> None:
        flush_group()
        if current_label is None or not current_groups:
            return
        blocks = [classify_group(group, strip_numbers=False) for group in current_groups if group]
        sections.append({
            "id": f"poem-{ROMAN.get(current_label, len(sections) + 1)}",
            "label": current_label,
            "blocks": blocks,
        })

    for raw in chunk[1:]:
        stripped = raw.strip()
        if not stripped:
            flush_group()
            continue
        if stripped in {"THE END", "FINIS"}:
            continue
        if ROMAN_LINE.fullmatch(stripped) and stripped in ROMAN and not pending:
            flush_section()
            current_label = stripped
            current_groups = []
            continue
        pending.append(raw)
    flush_section()
    _title, slug, display, _kind, shelf, order = meta
    return {
        "slug": slug,
        "title": display,
        "fullTitle": meta[0],
        "kind": "poem",
        "shelf": shelf,
        "order": order,
        "sections": sections,
    }


def parse_poem(chunk: list[str], meta: tuple) -> dict:
    if meta[1] == "the-passionate-pilgrim":
        return parse_pilgrim(chunk, meta)
    strip_numbers = meta[1] in {"venus-and-adonis", "the-rape-of-lucrece"}
    body = chunk[1:]
    # A repeated column-0 title marks the start of the poem proper (after the dedication).
    groups = group_blocks(body)
    sections: list[dict] = []
    current = {"id": "front", "label": "Front matter", "blocks": []}

    def push() -> None:
        nonlocal current
        if current["blocks"]:
            sections.append(current)

    poem_open = False
    for group in groups:
        head = group[0].strip()
        if head in {"THE END", "FINIS"}:
            continue
        if head == meta[0] and not poem_open:
            push()
            current = {"id": "poem", "label": meta[2], "blocks": []}
            poem_open = True
            continue
        if head.upper().startswith("THE ARGUMENT"):
            push()
            current = {"id": "argument", "label": "The Argument", "blocks": []}
            rest = group[1:]
            if rest:
                current["blocks"].append(classify_group(rest, strip_numbers=strip_numbers))
            continue
        if head.upper().startswith("TO THE RIGHT HONOURABLE"):
            push()
            current = {"id": "dedication", "label": "Dedication", "blocks": []}
            current["blocks"].append(classify_group(group, strip_numbers=False))
            continue
        if head.upper() == "THRENOS":
            push()
            current = {"id": "threnos", "label": "Threnos", "blocks": []}
            continue
        block = classify_group(group, strip_numbers=strip_numbers and (poem_open or current["id"] == "argument"))
        if current["id"] == "argument" and block.get("type") == "verse":
            push()
            current = {"id": "poem", "label": meta[2], "blocks": []}
            poem_open = True
        if block.get("lines") or block.get("paragraphs") or block.get("text"):
            current["blocks"].append(block)
    push()
    if not poem_open:
        # No second title and no argument. The front matter IS the poem.
        for section in sections:
            if section["id"] == "front":
                section["id"] = "poem"
                section["label"] = meta[2]
    for section in sections:
        blocks = section["blocks"]
        if section["id"] == "front" and blocks and all(b.get("type") == "verse" and b.get("italic") for b in blocks):
            section["id"] = "epigraph"
            section["label"] = "Epigraph"
    _title, slug, display, _kind, shelf, order = meta
    return {
        "slug": slug,
        "title": display,
        "fullTitle": meta[0],
        "kind": "poem",
        "shelf": shelf,
        "order": order,
        "sections": [s for s in sections if s["blocks"]],
    }


def iter_strings(node) -> list[str]:
    found: list[str] = []
    if isinstance(node, str):
        found.append(node)
    elif isinstance(node, dict):
        for value in node.values():
            found.extend(iter_strings(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(iter_strings(value))
    return found


def word_count(work: dict) -> int:
    text = " ".join(iter_strings(work))
    return len(re.findall(r"[A-Za-z0-9’']+", text))


def normalized_text(work: dict) -> str:
    text = "\n".join(iter_strings(work))
    return (
        text.replace("’", "'")
        .replace("‘", "'")
        .replace("—", "-")
        .replace("–", "-")
    )


def act_numbers(work: dict) -> list[str]:
    return [a["label"] for a in work.get("acts", []) if a["label"].lower().startswith("act")]


def validate(works: list[dict]) -> None:
    errors: list[str] = []
    slugs = [w["slug"] for w in works]
    if len(works) != 43:
        errors.append(f"expected 43 works, got {len(works)}")
    if len(set(slugs)) != len(slugs):
        errors.append("duplicate slugs")
    if any(w["title"] and "Kinsmen" in w["title"] for w in works):
        errors.append("Two Noble Kinsmen was not excluded")
    plays = [w for w in works if w["kind"] == "play"]
    poems = [w for w in works if w["kind"] != "play"]
    if len(plays) != 37:
        errors.append(f"expected 37 plays, got {len(plays)}")
    if len(poems) != 6:
        errors.append(f"expected 6 poetry works, got {len(poems)}")
    shelves = {"comedies": 0, "histories": 0, "tragedies": 0, "poetry": 0}
    for work in works:
        shelves[work["shelf"]] = shelves.get(work["shelf"], 0) + 1
        blob = normalized_text(work).lower()
        for banned in BANNED:
            if banned in blob:
                errors.append(f"{work['slug']}: banned boilerplate {banned!r}")
        if work["kind"] == "play":
            labels = act_numbers(work)
            for needed in ("Act I", "Act II", "Act III", "Act IV", "Act V"):
                if needed not in labels:
                    errors.append(f"{work['slug']}: missing {needed} (has {labels})")
            scenes = [sc for act in work["acts"] for sc in act["scenes"]]
            if any(not sc["blocks"] for sc in scenes):
                errors.append(f"{work['slug']}: empty scene")
            speeches = [b for sc in scenes for b in sc["blocks"] if b["type"] == "speech"]
            if len(speeches) < 40:
                errors.append(f"{work['slug']}: only {len(speeches)} speeches")
            words = work["words"]
            if words < 10000:
                errors.append(f"{work['slug']}: only {words} words, looks truncated")
        if work["slug"] == "hamlet":
            scene_labels = [(a["label"], s["label"]) for a in work["acts"] for s in a["scenes"]]
            numbered = [s for _a, s in scene_labels if s.lower().startswith("scene")]
            if len(numbered) != 20:
                errors.append(f"hamlet: expected 20 scenes, got {len(numbered)} {scene_labels}")
        if work["slug"] == "the-sonnets":
            nums = [s["n"] for s in work["sonnets"]]
            if nums != list(range(1, 155)):
                errors.append(f"sonnets: expected 1..154, got {nums[:5]}...{nums[-5:]} ({len(nums)})")
            # 99 is fifteen lines and 126 is twelve in this public-domain text.
            expected_len = {99: 15, 126: 12}
            short = [s["n"] for s in work["sonnets"] if len(s["lines"]) != expected_len.get(s["n"], 14)]
            if short:
                errors.append(f"sonnets with an unexpected line count: {short[:12]}")
        if work["slug"] in {"venus-and-adonis", "the-rape-of-lucrece"}:
            poem = next((s for s in work["sections"] if s["id"] == "poem"), None)
            verses = [b for b in (poem or {}).get("blocks", []) if b.get("type") == "verse"]
            if poem is None or len(verses) < 40:
                errors.append(f"{work['slug']}: poem body missing or short ({len(verses)} stanzas)")
        if work["slug"] == "the-passionate-pilgrim" and len(work["sections"]) < 15:
            errors.append(f"passionate pilgrim: only {len(work['sections'])} poems")
        needed = REQUIRED.get(work["slug"], [])
        blob_norm = normalized_text(work)
        for phrase in needed:
            if phrase not in blob_norm:
                errors.append(f"{work['slug']}: missing phrase {phrase!r}")
    expected_shelves = {"comedies": 14, "histories": 10, "tragedies": 13, "poetry": 6}
    if shelves != expected_shelves:
        errors.append(f"shelf counts {shelves} != {expected_shelves}")
    total_words = sum(w["words"] for w in works)
    if not 750_000 <= total_words <= 1_100_000:
        errors.append(f"total words {total_words} outside the expected band")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        raise SystemExit(f"{len(errors)} validation error(s)")
    print(f"validated {len(works)} works, {total_words:,} words, shelves {shelves}")


def summarize(work: dict) -> dict:
    row = {
        "slug": work["slug"],
        "title": work["title"],
        "fullTitle": work["fullTitle"],
        "kind": work["kind"],
        "shelf": work["shelf"],
        "order": work["order"],
        "words": work["words"],
    }
    if work["kind"] == "play":
        row["acts"] = len([a for a in work["acts"] if a["label"].lower().startswith("act")])
        row["parts"] = [a["label"] for a in work["acts"]]
        row["scenes"] = sum(len(a["scenes"]) for a in work["acts"])
    elif work["kind"] == "sonnets":
        row["sonnets"] = len(work["sonnets"])
    else:
        row["sections"] = [s["label"] for s in work["sections"]]
    return row


def main() -> None:
    download(RAW_CACHE)
    lines = load_body(RAW_CACHE)
    chunks = slice_works(lines)
    works = []
    for meta, chunk in chunks:
        if meta[3] == "skip":
            print(f"skip {meta[0]} ({len(chunk)} lines)")
            continue
        if meta[3] == "play":
            work = parse_play(chunk, meta)
        elif meta[3] == "sonnets":
            work = parse_sonnets(chunk, meta)
        else:
            work = parse_poem(chunk, meta)
        work["words"] = word_count(work)
        works.append(work)
        extra = ""
        if work["kind"] == "play":
            extra = f"acts={summarize(work)['acts']} scenes={summarize(work)['scenes']} persons={len(work['persons'])}"
        elif work["kind"] == "sonnets":
            extra = f"sonnets={len(work['sonnets'])}"
        else:
            extra = "sections=" + ", ".join(s["label"] for s in work["sections"])
        print(f"{work['slug']:32} {work['words']:7,} words  {extra}")

    validate(works)
    WORKS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove a stale work file if the slug set changed.
    keep = {f"{w['slug']}.json" for w in works}
    for old in WORKS_DIR.glob("*.json"):
        if old.name not in keep:
            old.unlink()
    for work in works:
        payload = {k: v for k, v in work.items() if k != "words"}
        path = WORKS_DIR / f"{work['slug']}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    index = {
        "source": "Project Gutenberg eBook #100, The Complete Works of William Shakespeare",
        "sourceNote": (
            "Parsed from the U.S. public-domain text of Project Gutenberg eBook #100. "
            "The Gutenberg header, footer, license, and trademark are not included. "
            "The Two Noble Kinsmen is excluded: this shelf is the 36 First Folio plays, "
            "plus Pericles, plus the Sonnets and five other poetic works (43 works)."
        ),
        "excluded": ["The Two Noble Kinsmen"],
        "workCount": len(works),
        "playCount": 37,
        "poetryCount": 6,
        "works": [summarize(w) for w in sorted(works, key=lambda w: (["comedies", "histories", "tragedies", "poetry"].index(w["shelf"]), w["order"]))],
    }
    INDEX_PATH.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(works)} works to {WORKS_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
