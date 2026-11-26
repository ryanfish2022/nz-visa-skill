#!/usr/bin/env python3
"""Audit an NZ Visa application workspace for placeholders, file sizes, photo specs, and upload readiness.

Usage:
    python audit_case.py applications/NZ-Visitor-General-20261126
    python audit_case.py applications/NZ-Visitor-General-20261126 --max-mb 10 --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageOps


PLACEHOLDER_RE = re.compile(r"【NEEDS USER INPUT[^】]*】")
TEXT_EXTS = {".md", ".txt", ".json", ".csv"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def scan_placeholders_in_file(path: Path) -> list[str]:
    ext = path.suffix.lower()
    try:
        if ext in TEXT_EXTS:
            return PLACEHOLDER_RE.findall(path.read_text(encoding="utf-8", errors="ignore"))
        if ext == ".docx":
            with zipfile.ZipFile(path, "r") as zf:
                xml_text = ""
                for name in zf.namelist():
                    if name.startswith("word/") and name.endswith(".xml"):
                        xml_text += zf.read(name).decode("utf-8", errors="ignore")
                return PLACEHOLDER_RE.findall(xml_text)
    except Exception:
        return []
    return []


def inspect_photo(path: Path, max_mb: float) -> dict:
    size_mb = path.stat().st_size / (1024.0 * 1024.0)
    with Image.open(path) as img:
        im = ImageOps.exif_transpose(img)
        w, h = im.size
        fmt = (img.format or "").upper()
    issues = []
    if fmt not in ("JPEG", "JPG"):
        issues.append(f"non-JPEG format ({fmt})")
    if h <= w:
        issues.append(f"not portrait ({w}x{h})")
    if w < 540 or h < 720:
        issues.append(f"low resolution ({w}x{h})")
    if size_mb > max_mb:
        issues.append(f"exceeds {max_mb} MB ({size_mb:.2f} MB)")
    return {
        "file": str(path),
        "format": fmt,
        "resolution": f"{w}x{h}",
        "size_mb": round(size_mb, 3),
        "ok": len(issues) == 0,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit an NZ Visa case directory for compliance and upload readiness.")
    parser.add_argument("case_dir", help="Path to applications/NZ-<VisaType>-<YYYYMMDD>")
    parser.add_argument("--max-mb", type=float, default=10.0, help="Per-file MB upload threshold (verify live INZ limit in Stage 2)")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    args = parser.parse_args()

    case_dir = Path(args.case_dir).resolve()
    if not case_dir.is_dir():
        print(f"ERROR: Case directory not found: {case_dir}", file=sys.stderr)
        return 1

    buckets = ["01-required", "02-recommended", "03-optional", "04-drafts", "05-upload-ready-pdf", "research", "submission"]
    inventory: dict[str, list[dict]] = {b: [] for b in buckets}
    placeholder_hits: list[dict] = []
    oversized_files: list[dict] = []
    upload_warnings: list[str] = []
    photo_checks: list[dict] = []

    for path in sorted(case_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(case_dir).as_posix()
        size_mb = round(path.stat().st_size / (1024.0 * 1024.0), 3)
        top = rel.split("/", 1)[0]
        if top in inventory:
            inventory[top].append({"path": rel, "size_mb": size_mb})

        if size_mb > args.max_mb:
            oversized_files.append({"path": rel, "size_mb": size_mb, "limit_mb": args.max_mb})

        hits = scan_placeholders_in_file(path)
        if hits:
            placeholder_hits.append({"path": rel, "count": len(hits), "samples": hits[:5]})

        if top == "05-upload-ready-pdf":
            ext = path.suffix.lower()
            if ext not in (".pdf", ".jpg", ".jpeg"):
                upload_warnings.append(f"{rel}: unexpected extension '{ext}' in 05-upload-ready-pdf/ (expected .pdf or digital photo .jpg)")
            if path.stat().st_size == 0:
                upload_warnings.append(f"{rel}: empty 0-byte file")

        if rel.startswith("01-required/02-visa-photo/") and path.suffix.lower() in IMAGE_EXTS:
            photo_checks.append(inspect_photo(path, args.max_mb))

    report = {
        "case_dir": str(case_dir),
        "has_readme": (case_dir / "README.md").exists(),
        "has_master_workbook": (case_dir / "NZ_Visa_Master_Workbook.xlsx").exists(),
        "bucket_file_counts": {k: len(v) for k, v in inventory.items()},
        "placeholder_hits": placeholder_hits,
        "oversized_files": oversized_files,
        "upload_warnings": upload_warnings,
        "photo_checks": photo_checks,
        "inventory": inventory,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"=== NZ Visa Case Audit: {case_dir.name} ===")
    print(f"README.md: {'OK' if report['has_readme'] else 'MISSING'}")
    print(f"NZ_Visa_Master_Workbook.xlsx: {'OK' if report['has_master_workbook'] else 'MISSING'}")
    print("\nBucket File Counts:")
    for b, cnt in report["bucket_file_counts"].items():
        print(f"  - {b:22s}: {cnt} file(s)")

    if placeholder_hits:
        print("\n[!] Unfilled 【NEEDS USER INPUT】 Placeholders:")
        for hit in placeholder_hits:
            print(f"  - {hit['path']}: {hit['count']} hit(s) -> {hit['samples'][0]}")
    else:
        print("\n[OK] Zero 【NEEDS USER INPUT】 placeholders detected in text/docx files.")

    if oversized_files:
        print(f"\n[!] Files Exceeding {args.max_mb} MB Limit:")
        for f in oversized_files:
            print(f"  - {f['path']}: {f['size_mb']} MB")

    if upload_warnings:
        print("\n[!] 05-upload-ready-pdf/ Warnings:")
        for w in upload_warnings:
            print(f"  - {w}")

    if photo_checks:
        print("\nDigital Visa Photo Checks:")
        for pc in photo_checks:
            status = "PASS" if pc["ok"] else "FAIL (" + ", ".join(pc["issues"]) + ")"
            print(f"  - {Path(pc['file']).name}: {pc['format']} {pc['resolution']} ({pc['size_mb']} MB) -> {status}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
