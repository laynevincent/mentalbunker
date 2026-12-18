#!/usr/bin/env python3
"""Build the offline Whole Bunker ZIP and the manifests the site and R2 use.

Reads the print-ready PDFs in public/pdfs/ (from `npm run pdfs`) and
public/pdfs/manifest.json.

Writes:
  dist-archive/mental-bunker-whole-bunker-latest.zip
  dist-archive/manifest.json        bucket manifest, for the R2 root
  src/data/archive-manifest.json    committed summary the static site reads

The ZIP is gitignored. Commit the summary after a rebuild so the homepage
and /archive page show the real file count, sizes, and SHA-256 checksums
without a runtime fetch.
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "public" / "pdfs"
PDF_MANIFEST = PDF_DIR / "manifest.json"
OUT_DIR = ROOT / "dist-archive"
ZIP_NAME = "mental-bunker-whole-bunker-latest.zip"
SITE_MANIFEST = ROOT / "src" / "data" / "archive-manifest.json"

PDF_BASE = "https://downloads.mentalbunker.com/pdfs"
ARCHIVE_PATH = f"archives/{ZIP_NAME}"
ARCHIVE_URL = f"https://downloads.mentalbunker.com/{ARCHIVE_PATH}"

# Fixed ZIP timestamps so a rebuild of the same PDFs hashes the same.
ZIP_DATE = (2026, 12, 18, 0, 0, 0)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wing_for(guide_id: str) -> str:
    if guide_id.startswith("FG-"):
        return "field-guides"
    if guide_id.startswith("V-"):
        return "vault"
    raise SystemExit(f"Unrecognized guide id: {guide_id}")


def load_pdfs() -> list[dict]:
    if not PDF_MANIFEST.is_file():
        raise SystemExit("Missing public/pdfs/manifest.json. Run npm run pdfs first.")
    raw = json.loads(PDF_MANIFEST.read_text(encoding="utf-8"))
    files: list[dict] = []
    for filename, record in raw.items():
        path = PDF_DIR / filename
        if not path.is_file():
            raise SystemExit(f"Manifest lists {filename} but the PDF is missing.")
        data = path.read_bytes()
        guide_id = str(record["guideId"])
        files.append(
            {
                "guideId": guide_id,
                "wing": wing_for(guide_id),
                "title": str(record["title"]),
                "filename": filename,
                "bytes": len(data),
                "pages": int(record["pages"]),
                "sha256": sha256(data),
                "data": data,
            }
        )
    files.sort(key=lambda item: item["guideId"])
    field_guides = [item for item in files if item["wing"] == "field-guides"]
    vault = [item for item in files if item["wing"] == "vault"]
    if len(field_guides) < 11 or len(vault) != 5:
        raise SystemExit(
            f"Expected at least 11 field guides and 5 vault PDFs, found {len(field_guides)} and {len(vault)}."
        )
    return files


def readme(files: list[dict], build_date: str) -> str:
    lines = [
        "MENTAL BUNKER — WHOLE BUNKER OFFLINE ARCHIVE",
        f"Build date: {build_date}",
        "",
        "This folder is the print edition of mentalbunker.com: every field guide",
        "and every Vault edition as a US Letter PDF. Unzip it, read it, print the",
        "sheets you want in a binder. No account and no network are required after",
        "this download.",
        "",
        "COPYRIGHT",
        "100% copyright-clean.",
        "Field guides (FG) are original Mental Bunker writing.",
        "Vault editions (V) are either United States government works, which are",
        "not protected by copyright in the United States (17 U.S.C. § 105), or a",
        "work published before 1931 and in the U.S. public domain.",
        "Each PDF names its source on the last page and in the running footer.",
        "Do not add a copyrighted manual to this archive.",
        "",
        "CONTENTS",
    ]
    for item in files:
        folder = "field-guides" if item["wing"] == "field-guides" else "vault"
        size_kb = max(1, round(item["bytes"] / 1024))
        lines.append(
            f"  {folder}/{item['filename']}"
            f"  —  {item['guideId']}  {item['title']}  ({item['pages']} pages, {size_kb} KB)"
        )
    lines += [
        "",
        "CHECKSUMS",
        "manifest.json in this archive lists every file above with its size and",
        "SHA-256. The same checksums are printed on https://mentalbunker.com/archive",
        "",
        "The individual PDFs are also at https://downloads.mentalbunker.com/pdfs/",
        "This ZIP is the copy at",
        f"  {ARCHIVE_URL}",
        "",
    ]
    return "\n".join(lines)


def zip_entry(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(filename=name, date_time=ZIP_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def public_record(item: dict) -> dict:
    return {
        "guideId": item["guideId"],
        "wing": item["wing"],
        "title": item["title"],
        "filename": item["filename"],
        "bytes": item["bytes"],
        "pages": item["pages"],
        "sha256": item["sha256"],
    }


def main() -> int:
    files = load_pdfs()
    field_count = sum(1 for item in files if item["wing"] == "field-guides")
    vault_count = sum(1 for item in files if item["wing"] == "vault")
    build_stamp = datetime.now(timezone.utc).replace(microsecond=0)
    build_date = build_stamp.date().isoformat()
    readme_bytes = readme(files, build_date).encode("utf-8")
    readme_hash = sha256(readme_bytes)

    zip_files = [
        {
            "path": "README.txt",
            "bytes": len(readme_bytes),
            "sha256": readme_hash,
        }
    ]
    for item in files:
        folder = "field-guides" if item["wing"] == "field-guides" else "vault"
        zip_files.append(
            {
                "path": f"{folder}/{item['filename']}",
                "guideId": item["guideId"],
                "wing": item["wing"],
                "title": item["title"],
                "bytes": item["bytes"],
                "pages": item["pages"],
                "sha256": item["sha256"],
            }
        )

    total_bytes = sum(entry["bytes"] for entry in zip_files)
    in_zip = {
        "name": "Mental Bunker whole bunker",
        "version": build_date,
        "buildDate": build_stamp.isoformat(),
        "pdfCount": len(files),
        "fieldGuideCount": field_count,
        "vaultCount": vault_count,
        "totalCount": len(zip_files),
        "totalBytes": total_bytes,
        "note": (
            "Sizes and SHA-256 cover README.txt and the PDFs. "
            "This manifest is the checksum list; it is not hashed inside itself."
        ),
        "files": zip_files,
    }
    in_zip_bytes = (json.dumps(in_zip, indent=2) + "\n").encode("utf-8")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = OUT_DIR / ZIP_NAME
    with zipfile.ZipFile(zip_path, "w") as archive:
        zip_entry(archive, "README.txt", readme_bytes)
        zip_entry(archive, "manifest.json", in_zip_bytes)
        for item in files:
            folder = "field-guides" if item["wing"] == "field-guides" else "vault"
            zip_entry(archive, f"{folder}/{item['filename']}", item["data"])

    zip_bytes = zip_path.read_bytes()
    zip_hash = sha256(zip_bytes)
    pdf_bytes = sum(item["bytes"] for item in files)

    bucket = {
        "name": "Mental Bunker downloads",
        "version": build_date,
        "buildDate": build_stamp.isoformat(),
        "pdfBaseUrl": PDF_BASE,
        "archive": {
            "path": ARCHIVE_PATH,
            "url": ARCHIVE_URL,
            "bytes": len(zip_bytes),
            "sha256": zip_hash,
        },
        "pdfCount": len(files),
        "fieldGuideCount": field_count,
        "vaultCount": vault_count,
        "totalPdfBytes": pdf_bytes,
        "files": [
            {
                "path": f"pdfs/{item['filename']}",
                "wing": item["wing"],
                "guideId": item["guideId"],
                "title": item["title"],
                "bytes": item["bytes"],
                "pages": item["pages"],
                "sha256": item["sha256"],
            }
            for item in files
        ],
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(bucket, indent=2) + "\n", encoding="utf-8")

    summary = {
        "version": build_date,
        "buildDate": build_date,
        "fieldGuideCount": field_count,
        "vaultCount": vault_count,
        "pdfCount": len(files),
        "totalPdfBytes": pdf_bytes,
        "zipBytes": len(zip_bytes),
        "zipSha256": zip_hash,
        "files": [public_record(item) for item in files],
    }
    SITE_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    SITE_MANIFEST.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {zip_path.relative_to(ROOT)}  {len(zip_bytes)} bytes  {zip_hash}")
    print(f"Wrote dist-archive/manifest.json and {SITE_MANIFEST.relative_to(ROOT)}")
    print(f"{len(files)} PDFs, {pdf_bytes} bytes uncompressed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
