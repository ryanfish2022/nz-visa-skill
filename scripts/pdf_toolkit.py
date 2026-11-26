#!/usr/bin/env python3
"""Unified PDF, Scan-to-PDF, Photo-Spec & INZ PDF Form Toolkit for NZ Visa Skill.

Zero-extra-dependency subcommands (work out of the box with DSH bundled Pillow):
  - check-photo       Validate digital visa photo specs (JPEG, portrait 3:4, pixel bounds, file size)
  - images-to-pdf     Convert JPG/PNG scans to EXIF-oriented, A4-normalized, size-controlled PDF
  - check-boxes       Validate non-fillable PDF annotation bounding boxes (fields.json)

Full PDF subcommands (use pypdf / pdfplumber / reportlab when installed):
  - info              Print PDF page count, page size, encryption, AcroForm status, and MB size
  - merge             Merge multiple PDFs into one Immigration Online upload bundle
  - split             Extract page ranges (e.g. 1-3,5) into a new PDF
  - rotate            Rotate specific or all pages clockwise (90/180/270)
  - extract-text      Extract text from a PDF (pypdf/pdfplumber)
  - extract-tables    Extract tables from a PDF to JSON or .xlsx (pdfplumber)
  - check-fillable    Check whether an INZ PDF has fillable AcroForm fields
  - extract-fields    Dump fillable AcroForm field IDs, rects, types, and options to JSON
  - fill-fillable     Fill AcroForm fields from field_values.json with validation
  - extract-structure Extract text labels & horizontal lines from a flat PDF (pdfplumber)
  - fill-annotations  Stamp FreeText annotations onto a flat PDF using fields.json (pypdf)
  - decrypt           Save an unencrypted copy of a password-protected bank statement PDF
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageOps


def _require_module(module_name: str, pip_name: str | None = None):
    try:
        return __import__(module_name)
    except ImportError:
        pkg = pip_name or module_name
        print(
            f"ERROR: Optional dependency '{module_name}' is not installed in this Python environment.\n"
            f"Install it with: pip install {pkg}",
            file=sys.stderr,
        )
        raise SystemExit(3)


# ---------------------------------------------------------------------------
# 1. Zero-extra-dependency commands (Pillow + stdlib)
# ---------------------------------------------------------------------------

def cmd_check_photo(args: argparse.Namespace) -> int:
    path = Path(args.photo)
    if not path.exists():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 1

    size_bytes = path.stat().st_size
    size_kb = size_bytes / 1024.0
    size_mb = size_bytes / (1024.0 * 1024.0)

    issues: list[str] = []
    warnings: list[str] = []

    with Image.open(path) as img:
        img_oriented = ImageOps.exif_transpose(img)
        fmt = (img.format or "").upper()
        w, h = img_oriented.size
        mode = img_oriented.mode
        ratio = w / h if h else 0.0

    # Baseline INZ digital photo geometry checks (verify exact live limits in Stage 2)
    if fmt not in ("JPEG", "JPG"):
        issues.append(f"Format is {fmt or 'UNKNOWN'}; Immigration Online typically requires JPEG (.jpg/.jpeg).")
    if w < args.min_width or h < args.min_height:
        issues.append(f"Resolution {w}x{h}px is below minimum {args.min_width}x{args.min_height}px.")
    if w > args.max_width or h > args.max_height:
        warnings.append(f"Resolution {w}x{h}px exceeds {args.max_width}x{args.max_height}px (verify live INZ max).")
    if h <= w:
        issues.append(f"Photo is not portrait orientation ({w}x{h}px).")
    elif not (0.70 <= ratio <= 0.80):
        warnings.append(f"Aspect ratio {ratio:.3f} deviates from standard 3:4 portrait (0.750).")
    if size_kb < args.min_kb:
        warnings.append(f"File size {size_kb:.1f} KB is below {args.min_kb} KB (verify live INZ min size).")
    if size_mb > args.max_mb:
        issues.append(f"File size {size_mb:.2f} MB exceeds {args.max_mb} MB limit.")
    if mode not in ("RGB", "L"):
        warnings.append(f"Color mode is {mode}; standard RGB JPEG is recommended.")

    report = {
        "file": str(path),
        "format": fmt,
        "width_px": w,
        "height_px": h,
        "aspect_ratio": round(ratio, 4),
        "mode": mode,
        "size_kb": round(size_kb, 1),
        "size_mb": round(size_mb, 3),
        "status": "PASS" if not issues else "FAIL",
        "issues": issues,
        "warnings": warnings,
        "note": "Always confirm final acceptable-photo rules against live immigration.govt.nz Stage 2 brief.",
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not issues else 2


def cmd_images_to_pdf(args: argparse.Namespace) -> int:
    input_paths = [Path(p) for p in args.images]
    for p in input_paths:
        if not p.exists():
            print(f"ERROR: Image not found: {p}", file=sys.stderr)
            return 1

    dpi = args.dpi
    # A4 dimensions in inches: 8.27 x 11.69
    a4_w = int(round(8.27 * dpi))
    a4_h = int(round(11.69 * dpi))
    margin = int(round(0.35 * dpi))
    box_w = a4_w - 2 * margin
    box_h = a4_h - 2 * margin

    pages: list[Image.Image] = []
    for p in input_paths:
        with Image.open(p) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGB")
            if args.rotate:
                im = im.rotate(-args.rotate, expand=True)
            im.thumbnail((box_w, box_h), Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (a4_w, a4_h), (255, 255, 255))
            offset_x = (a4_w - im.width) // 2
            offset_y = (a4_h - im.height) // 2
            canvas.paste(im, (offset_x, offset_y))
            pages.append(canvas)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Iteratively compress JPEG quality inside PDF if max_mb is exceeded
    quality = args.quality
    while quality >= 45:
        buf = io.BytesIO()
        first, rest = pages[0], pages[1:]
        first.save(buf, format="PDF", resolution=float(dpi), save_all=True, append_images=rest, quality=quality)
        data = buf.getvalue()
        size_mb = len(data) / (1024.0 * 1024.0)
        if size_mb <= args.max_mb or quality == 45:
            out_path.write_bytes(data)
            print(f"OK: Wrote {len(pages)}-page A4 PDF -> {out_path} ({size_mb:.2f} MB, dpi={dpi}, quality={quality})")
            if size_mb > args.max_mb:
                print(f"WARNING: File ({size_mb:.2f} MB) still exceeds --max-mb {args.max_mb}; retry with lower --dpi.", file=sys.stderr)
            return 0
        quality -= 10
    return 0


def cmd_check_boxes(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.fields_json).read_text(encoding="utf-8"))
    fields = data.get("form_fields", [])
    messages: list[str] = []

    def rects_intersect(r1: list[float], r2: list[float]) -> bool:
        return not (r1[2] <= r2[0] or r2[2] <= r1[0] or r1[3] <= r2[1] or r2[3] <= r1[1])

    for i, f in enumerate(fields):
        desc = f.get("description", f"field#{i}")
        entry = f.get("entry_bounding_box")
        label = f.get("label_bounding_box")
        if entry and label and rects_intersect(entry, label):
            messages.append(f"OVERLAP: '{desc}' entry_bounding_box intersects its own label_bounding_box.")
        if entry and "entry_text" in f:
            fs = float(f["entry_text"].get("font_size", 10))
            box_h = abs(entry[3] - entry[1])
            if box_h < fs:
                messages.append(f"TOO SMALL: '{desc}' box height {box_h:.1f} < font_size {fs}.")
        for j in range(i + 1, len(fields)):
            f2 = fields[j]
            if f.get("page_number") != f2.get("page_number"):
                continue
            e2 = f2.get("entry_bounding_box")
            if entry and e2 and rects_intersect(entry, e2):
                messages.append(
                    f"OVERLAP (page {f.get('page_number')}): '{desc}' intersects '{f2.get('description', f'field#{j}')}'."
                )

    if messages:
        for m in messages:
            print(f"FAIL: {m}", file=sys.stderr)
        return 2
    print(f"OK: Validated {len(fields)} field bounding box(es) with zero overlaps or size errors.")
    return 0


# ---------------------------------------------------------------------------
# 2. Optional full PDF commands (pypdf / pdfplumber)
# ---------------------------------------------------------------------------

def cmd_info(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    path = Path(args.pdf)
    reader = pypdf.PdfReader(str(path))
    fields = reader.get_fields() if not reader.is_encrypted else None
    p0 = reader.pages[0].mediabox if (not reader.is_encrypted and len(reader.pages) > 0) else None
    info = {
        "file": str(path),
        "size_mb": round(path.stat().st_size / (1024 * 1024), 3),
        "encrypted": bool(reader.is_encrypted),
        "pages": len(reader.pages) if not reader.is_encrypted else None,
        "page1_size_pt": [round(float(p0.width), 1), round(float(p0.height), 1)] if p0 else None,
        "fillable_field_count": len(fields) if fields else 0,
    }
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def cmd_merge(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    writer = pypdf.PdfWriter()
    total_pages = 0
    for src in args.pdfs:
        reader = pypdf.PdfReader(src)
        for page in reader.pages:
            writer.add_page(page)
            total_pages += 1
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"OK: Merged {len(args.pdfs)} PDF(s) ({total_pages} pages, {size_mb:.2f} MB) -> {out_path}")
    return 0


def _parse_page_spec(spec: str, max_pages: int) -> list[int]:
    indices: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            for p in range(int(a), int(b) + 1):
                if 1 <= p <= max_pages:
                    indices.append(p - 1)
        else:
            p = int(part)
            if 1 <= p <= max_pages:
                indices.append(p - 1)
    return indices


def cmd_split(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    reader = pypdf.PdfReader(args.pdf)
    indices = _parse_page_spec(args.pages, len(reader.pages))
    writer = pypdf.PdfWriter()
    for idx in indices:
        writer.add_page(reader.pages[idx])
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    print(f"OK: Extracted {len(indices)} page(s) -> {out_path}")
    return 0


def cmd_rotate(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    reader = pypdf.PdfReader(args.pdf)
    target = set(_parse_page_spec(args.pages, len(reader.pages))) if args.pages else set(range(len(reader.pages)))
    writer = pypdf.PdfWriter()
    for i, page in enumerate(reader.pages):
        if i in target:
            page.rotate(args.angle)
        writer.add_page(page)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    print(f"OK: Rotated {len(target)} page(s) by {args.angle} deg -> {out_path}")
    return 0


def cmd_extract_text(args: argparse.Namespace) -> int:
    try:
        import pdfplumber  # type: ignore

        chunks = []
        with pdfplumber.open(args.pdf) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                chunks.append(f"--- Page {i} ---\n{page.extract_text() or ''}")
        text = "\n\n".join(chunks)
    except ImportError:
        pypdf = _require_module("pypdf")
        reader = pypdf.PdfReader(args.pdf)
        text = "\n\n".join(f"--- Page {i} ---\n{p.extract_text() or ''}" for i, p in enumerate(reader.pages, start=1))

    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"OK: Extracted text -> {args.output}")
    else:
        print(text)
    return 0


def cmd_extract_tables(args: argparse.Namespace) -> int:
    pdfplumber = _require_module("pdfplumber")
    all_tables = []
    with pdfplumber.open(args.pdf) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            for t_idx, table in enumerate(page.extract_tables() or [], start=1):
                all_tables.append({"page": i, "table_index": t_idx, "rows": table})
    if args.output:
        Path(args.output).write_text(json.dumps(all_tables, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"OK: Extracted {len(all_tables)} table(s) -> {args.output}")
    else:
        print(json.dumps(all_tables, indent=2, ensure_ascii=False))
    return 0


def cmd_check_fillable(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    reader = pypdf.PdfReader(args.pdf)
    fields = reader.get_fields() or {}
    if fields:
        print(f"FILLABLE: This PDF has {len(fields)} fillable AcroForm field(s). Use Track A (extract-fields -> fill-fillable).")
    else:
        print("NON-FILLABLE: This PDF has no AcroForm fields. Use Track B (extract-structure -> check-boxes -> fill-annotations).")
    return 0


def cmd_extract_fields(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    reader = pypdf.PdfReader(args.pdf)
    fields = reader.get_fields() or {}
    results = []
    for fid, fobj in fields.items():
        ft = str(fobj.get("/FT", ""))
        item = {"field_id": fid, "raw_type": ft}
        if ft == "/Tx":
            item["type"] = "text"
        elif ft == "/Btn":
            item["type"] = "checkbox_or_radio"
            states = fobj.get("/_States_")
            if states:
                item["states"] = [str(s) for s in states]
        elif ft == "/Ch":
            item["type"] = "choice"
            opts = fobj.get("/Opt") or []
            item["choice_options"] = [str(o) for o in opts]
        else:
            item["type"] = ft or "unknown"
        results.append(item)

    # Enrich page numbers & rects from page annotations
    by_id = {r["field_id"]: r for r in results}
    for page_idx, page in enumerate(reader.pages, start=1):
        for annot_ref in page.get("/Annots") or []:
            annot = annot_ref.get_object()
            name = annot.get("/T")
            if not name and annot.get("/Parent"):
                name = annot.get("/Parent").get_object().get("/T")
            if name and str(name) in by_id:
                rect = [round(float(x), 2) for x in annot.get("/Rect", [])]
                by_id[str(name)].setdefault("page", page_idx)
                by_id[str(name)].setdefault("rect", rect)

    out_path = Path(args.output_json)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK: Extracted {len(results)} AcroForm field(s) -> {out_path}")
    return 0


def cmd_fill_fillable(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    values = json.loads(Path(args.values_json).read_text(encoding="utf-8"))
    reader = pypdf.PdfReader(args.pdf)
    known = set((reader.get_fields() or {}).keys())
    unknown = [v["field_id"] for v in values if v["field_id"] not in known]
    if unknown:
        print(f"ERROR: Unknown field_id(s): {unknown}", file=sys.stderr)
        return 2

    writer = pypdf.PdfWriter()
    writer.append(reader)
    by_page: dict[int, dict[str, str]] = {}
    for entry in values:
        by_page.setdefault(int(entry.get("page", 1)), {})[entry["field_id"]] = entry["value"]
    for pnum, mapping in by_page.items():
        writer.update_page_form_field_values(writer.pages[pnum - 1], mapping, auto_regenerate=False)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    print(f"OK: Filled {len(values)} AcroForm field(s) -> {out_path}")
    return 0


def cmd_extract_structure(args: argparse.Namespace) -> int:
    pdfplumber = _require_module("pdfplumber")
    structure = {"pages": [], "labels": [], "lines": []}
    with pdfplumber.open(args.pdf) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            structure["pages"].append({"page_number": i, "pdf_width": page.width, "pdf_height": page.height})
            for w in page.extract_words() or []:
                structure["labels"].append(
                    {
                        "page": i,
                        "text": w["text"],
                        "x0": round(float(w["x0"]), 2),
                        "top": round(float(w["top"]), 2),
                        "x1": round(float(w["x1"]), 2),
                        "bottom": round(float(w["bottom"]), 2),
                    }
                )
            for ln in page.lines or []:
                if abs(float(ln["y0"]) - float(ln["y1"])) < 2.0:
                    structure["lines"].append(
                        {
                            "page": i,
                            "y": round(float(ln["top"]), 2),
                            "x0": round(float(ln["x0"]), 2),
                            "x1": round(float(ln["x1"]), 2),
                        }
                    )
    Path(args.output_json).write_text(json.dumps(structure, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK: Extracted {len(structure['labels'])} label(s) & {len(structure['lines'])} horizontal line(s) -> {args.output_json}")
    return 0


def cmd_fill_annotations(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    from pypdf.annotations import FreeText  # type: ignore

    spec = json.loads(Path(args.fields_json).read_text(encoding="utf-8"))
    pages_meta = {p["page_number"]: p for p in spec.get("pages", [])}
    reader = pypdf.PdfReader(args.pdf)
    writer = pypdf.PdfWriter()
    writer.append(reader)

    count = 0
    for f in spec.get("form_fields", []):
        pnum = int(f["page_number"])
        page = writer.pages[pnum - 1]
        pw, ph = float(page.mediabox.width), float(page.mediabox.height)
        x0, top, x1, bottom = [float(v) for v in f["entry_bounding_box"]]
        meta = pages_meta.get(pnum, {})
        if "image_width" in meta and "image_height" in meta:
            sx = pw / float(meta["image_width"])
            sy = ph / float(meta["image_height"])
            pdf_rect = (x0 * sx, ph - bottom * sy, x1 * sx, ph - top * sy)
        else:
            pdf_rect = (x0, ph - bottom, x1, ph - top)

        et = f.get("entry_text", {})
        annot = FreeText(
            text=str(et.get("text", "")),
            rect=pdf_rect,
            font=str(et.get("font", "Helvetica")),
            font_size=f"{et.get('font_size', 10)}pt",
            font_color=str(et.get("font_color", "000000")),
            border_color=None,
            background_color=None,
        )
        writer.add_annotation(page_number=pnum - 1, annotation=annot)
        count += 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    print(f"OK: Added {count} text annotation(s) -> {out_path}")
    return 0


def cmd_decrypt(args: argparse.Namespace) -> int:
    pypdf = _require_module("pypdf")
    reader = pypdf.PdfReader(args.pdf)
    if reader.is_encrypted:
        ok = reader.decrypt(args.password)
        if not ok:
            print("ERROR: Incorrect PDF password.", file=sys.stderr)
            return 2
    writer = pypdf.PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        writer.write(fh)
    print(f"OK: Saved decrypted copy -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="NZ Visa PDF, Photo & INZ Form Toolkit")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("check-photo", help="Validate digital NZ visa photo specs")
    sp.add_argument("photo")
    sp.add_argument("--min-width", type=int, default=540)
    sp.add_argument("--min-height", type=int, default=720)
    sp.add_argument("--max-width", type=int, default=2250)
    sp.add_argument("--max-height", type=int, default=3000)
    sp.add_argument("--min-kb", type=float, default=50.0)
    sp.add_argument("--max-mb", type=float, default=10.0)
    sp.set_defaults(func=cmd_check_photo)

    sp = sub.add_parser("images-to-pdf", help="Convert JPG/PNG scans into an A4 upload-ready PDF")
    sp.add_argument("images", nargs="+")
    sp.add_argument("--output", required=True)
    sp.add_argument("--dpi", type=int, default=150)
    sp.add_argument("--quality", type=int, default=85)
    sp.add_argument("--max-mb", type=float, default=9.5)
    sp.add_argument("--rotate", type=int, default=0, choices=[0, 90, 180, 270])
    sp.set_defaults(func=cmd_images_to_pdf)

    sp = sub.add_parser("check-boxes", help="Validate bounding boxes in fields.json before flat-PDF filling")
    sp.add_argument("fields_json")
    sp.set_defaults(func=cmd_check_boxes)

    sp = sub.add_parser("info", help="Inspect PDF metadata, page count, encryption, AcroForm status")
    sp.add_argument("pdf")
    sp.set_defaults(func=cmd_info)

    sp = sub.add_parser("merge", help="Merge multiple PDFs into one Immigration Online PDF")
    sp.add_argument("pdfs", nargs="+")
    sp.add_argument("--output", required=True)
    sp.set_defaults(func=cmd_merge)

    sp = sub.add_parser("split", help="Extract selected 1-based pages (e.g. 1-3,5)")
    sp.add_argument("pdf")
    sp.add_argument("--pages", required=True)
    sp.add_argument("--output", required=True)
    sp.set_defaults(func=cmd_split)

    sp = sub.add_parser("rotate", help="Rotate pages clockwise (90/180/270)")
    sp.add_argument("pdf")
    sp.add_argument("--angle", type=int, required=True, choices=[90, 180, 270])
    sp.add_argument("--pages", default=None, help="Optional 1-based page list (e.g. 1,3-4); default all")
    sp.add_argument("--output", required=True)
    sp.set_defaults(func=cmd_rotate)

    sp = sub.add_parser("extract-text", help="Extract text from PDF")
    sp.add_argument("pdf")
    sp.add_argument("--output", default=None)
    sp.set_defaults(func=cmd_extract_text)

    sp = sub.add_parser("extract-tables", help="Extract tables from PDF to JSON")
    sp.add_argument("pdf")
    sp.add_argument("--output", default=None)
    sp.set_defaults(func=cmd_extract_tables)

    sp = sub.add_parser("check-fillable", help="Detect whether INZ PDF has fillable AcroForm fields")
    sp.add_argument("pdf")
    sp.set_defaults(func=cmd_check_fillable)

    sp = sub.add_parser("extract-fields", help="Extract AcroForm field metadata to JSON")
    sp.add_argument("pdf")
    sp.add_argument("output_json")
    sp.set_defaults(func=cmd_extract_fields)

    sp = sub.add_parser("fill-fillable", help="Fill AcroForm fields from field_values.json")
    sp.add_argument("pdf")
    sp.add_argument("values_json")
    sp.add_argument("output")
    sp.set_defaults(func=cmd_fill_fillable)

    sp = sub.add_parser("extract-structure", help="Extract labels and horizontal lines from flat PDF")
    sp.add_argument("pdf")
    sp.add_argument("output_json")
    sp.set_defaults(func=cmd_extract_structure)

    sp = sub.add_parser("fill-annotations", help="Fill flat PDF with FreeText annotations from fields.json")
    sp.add_argument("pdf")
    sp.add_argument("fields_json")
    sp.add_argument("output")
    sp.set_defaults(func=cmd_fill_annotations)

    sp = sub.add_parser("decrypt", help="Decrypt a password-protected bank statement PDF into a new copy")
    sp.add_argument("pdf")
    sp.add_argument("--password", required=True)
    sp.add_argument("--output", required=True)
    sp.set_defaults(func=cmd_decrypt)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
