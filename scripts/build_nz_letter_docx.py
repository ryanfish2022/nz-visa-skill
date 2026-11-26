#!/usr/bin/env python3
"""Build clean A4 Immigration New Zealand formal letters/statements (.docx) from Markdown.

Enforces the Truthfulness Protocol placeholder gate:
  - Scans for any `【NEEDS USER INPUT` markers.
  - In draft mode (default), adds a visible red DRAFT banner at the top when markers exist.
  - In `--final` mode, FAILS with exit code 2 if ANY placeholder marker remains.

Usage:
    python build_nz_letter_docx.py --input draft.md --output draft.docx
    python build_nz_letter_docx.py --input clean.md --output final.docx --final
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor


PLACEHOLDER_RE = re.compile(r"【NEEDS USER INPUT[^】]*】")


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for name, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = "BFBFBF") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def mark_row_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))


def mark_row_cant_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_paragraph_bottom_border(paragraph, color: str = "1F3864", size: str = "10") -> None:
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="{size}" w:space="4" w:color="{color}"/>'
        f"</w:pBdr>"
    )
    pPr.append(pBdr)


def configure_run_font(run, font_name: str = "Arial", east_asia: str = "Microsoft YaHei", size_pt: float | None = None, bold: bool | None = None, color: RGBColor | None = None) -> None:
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:eastAsia"), east_asia)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_inline_formatted_runs(paragraph, text: str, base_size: float = 10.5) -> None:
    """Render **bold** spans and highlight any remaining 【NEEDS USER INPUT】 markers in red."""
    token_re = re.compile(r"(【NEEDS USER INPUT[^】]*】|\*\*[^*]+\*\*)")
    pos = 0
    for m in token_re.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            configure_run_font(r, size_pt=base_size)
        tok = m.group(0)
        if tok.startswith("【NEEDS USER INPUT"):
            r = paragraph.add_run(tok)
            configure_run_font(r, size_pt=base_size, bold=True, color=RGBColor(0xC0, 0x00, 0x00))
        else:
            r = paragraph.add_run(tok[2:-2])
            configure_run_font(r, size_pt=base_size, bold=True)
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        configure_run_font(r, size_pt=base_size)


def parse_pipe_table(lines: list[str], start_idx: int) -> tuple[list[list[str]], int]:
    rows: list[list[str]] = []
    idx = start_idx
    while idx < len(lines) and lines[idx].strip().startswith("|") and lines[idx].strip().endswith("|"):
        raw = [cell.strip() for cell in lines[idx].strip().strip("|").split("|")]
        # Skip separator row like |---|---|
        if not all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in raw):
            rows.append(raw)
        idx += 1
    return rows, idx


def build_docx_from_markdown(
    markdown_text: str,
    output_path: Path,
    title: str | None = None,
    final_mode: bool = False,
) -> tuple[int, list[str]]:
    placeholders = PLACEHOLDER_RE.findall(markdown_text)
    if final_mode and placeholders:
        return len(placeholders), placeholders

    doc = Document()

    # Configure A4 page layout (NZ standard: 210mm x 297mm)
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(22)
        section.bottom_margin = Mm(22)
        section.left_margin = Mm(22)
        section.right_margin = Mm(22)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(10.5)
    normal_style.paragraph_format.space_after = Pt(5)
    normal_style.paragraph_format.line_spacing = 1.18

    # Draft warning banner if placeholders exist
    if placeholders:
        warn_p = doc.add_paragraph()
        warn_p.paragraph_format.space_before = Pt(0)
        warn_p.paragraph_format.space_after = Pt(8)
        set_paragraph_bottom_border(warn_p, color="C00000", size="12")
        r = warn_p.add_run(
            f"DRAFT — DO NOT SIGN OR SUBMIT ({len(placeholders)} unfilled 【NEEDS USER INPUT】 field(s) remain)"
        )
        configure_run_font(r, size_pt=10, bold=True, color=RGBColor(0xC0, 0x00, 0x00))

    if title:
        tp = doc.add_paragraph()
        tp.paragraph_format.space_before = Pt(0)
        tp.paragraph_format.space_after = Pt(8)
        tp.paragraph_format.keep_with_next = True
        set_paragraph_bottom_border(tp, color="1F3864", size="10")
        tr = tp.add_run(title)
        configure_run_font(tr, size_pt=14, bold=True, color=RGBColor(0x1F, 0x38, 0x64))

    lines = markdown_text.splitlines()
    usable_width_mm = 210 - 44  # 166 mm usable A4 width
    idx = 0
    while idx < len(lines):
        line = lines[idx].rstrip()
        stripped = line.strip()

        if not stripped:
            idx += 1
            continue

        # Horizontal divider
        if stripped in ("---", "***", "___"):
            div = doc.add_paragraph()
            div.paragraph_format.space_before = Pt(2)
            div.paragraph_format.space_after = Pt(6)
            set_paragraph_bottom_border(div, color="BFBFBF", size="6")
            idx += 1
            continue

        # Pipe table
        if stripped.startswith("|") and stripped.endswith("|"):
            table_rows, next_idx = parse_pipe_table(lines, idx)
            if table_rows:
                ncols = max(len(r) for r in table_rows)
                tbl = doc.add_table(rows=len(table_rows), cols=ncols)
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                tbl.autofit = False
                set_table_borders(tbl)
                col_w = Mm(usable_width_mm / ncols)
                for r_i, row_data in enumerate(table_rows):
                    row = tbl.rows[r_i]
                    if r_i == 0:
                        mark_row_header(row)
                    else:
                        mark_row_cant_split(row)
                    for c_i in range(ncols):
                        cell = row.cells[c_i]
                        cell.width = col_w
                        set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
                        text_val = row_data[c_i] if c_i < len(row_data) else ""
                        p = cell.paragraphs[0]
                        p.paragraph_format.space_before = Pt(1)
                        p.paragraph_format.space_after = Pt(1)
                        if r_i == 0:
                            set_cell_shading(cell, "1F3864")
                            run = p.add_run(text_val)
                            configure_run_font(run, size_pt=9.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
                        else:
                            if r_i % 2 == 0:
                                set_cell_shading(cell, "F5F7FA")
                            add_inline_formatted_runs(p, text_val, base_size=9.5)
                spacer = doc.add_paragraph()
                spacer.paragraph_format.space_before = Pt(0)
                spacer.paragraph_format.space_after = Pt(4)
            idx = next_idx
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            set_paragraph_bottom_border(p, color="1F3864", size="10")
            r = p.add_run(stripped[2:].strip())
            configure_run_font(r, size_pt=14, bold=True, color=RGBColor(0x1F, 0x38, 0x64))
            idx += 1
            continue

        if stripped.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[3:].strip())
            configure_run_font(r, size_pt=11.5, bold=True, color=RGBColor(0x1F, 0x38, 0x64))
            idx += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(stripped[4:].strip())
            configure_run_font(r, size_pt=10.5, bold=True, color=RGBColor(0x2F, 0x55, 0x97))
            idx += 1
            continue

        # Bullet list items
        if stripped.startswith("- ") or stripped.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            add_inline_formatted_runs(p, stripped[2:].strip(), base_size=10.5)
            idx += 1
            continue

        # Subject line emphasis
        if stripped.lower().startswith("subject:") or stripped.lower().startswith("re:"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(stripped)
            configure_run_font(r, size_pt=11, bold=True, color=RGBColor(0x1F, 0x38, 0x64))
            idx += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        if stripped.startswith("___"):
            p.paragraph_format.space_before = Pt(14)
        add_inline_formatted_runs(p, stripped, base_size=10.5)
        idx += 1

    # Subtle page footer with right-aligned note
    footer_p = doc.sections[0].footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr = footer_p.add_run("Supporting Document — New Zealand Visa Application")
    configure_run_font(fr, size_pt=8.5, color=RGBColor(0x7F, 0x7F, 0x7F))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)
    return len(placeholders), placeholders


def main() -> int:
    parser = argparse.ArgumentParser(description="Build A4 NZ Visa formal DOCX from Markdown draft.")
    parser.add_argument("--input", required=True, help="Input Markdown draft path")
    parser.add_argument("--output", required=True, help="Output .docx path")
    parser.add_argument("--title", default=None, help="Optional document title banner")
    parser.add_argument(
        "--final",
        action="store_true",
        help="Enforce zero 【NEEDS USER INPUT】 placeholders; abort with exit code 2 if any remain.",
    )
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    text = in_path.read_text(encoding="utf-8")
    out_path = Path(args.output)
    count, found = build_docx_from_markdown(text, out_path, title=args.title, final_mode=args.final)

    if args.final and count > 0:
        print(f"BLOCKED (--final gate): {count} unfilled placeholder(s) found in {in_path}:", file=sys.stderr)
        for item in found:
            print(f"  - {item}", file=sys.stderr)
        return 2

    status = "FINAL" if args.final else (f"DRAFT ({count} placeholder(s))" if count else "CLEAN DRAFT")
    print(f"OK [{status}]: Wrote A4 DOCX to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
