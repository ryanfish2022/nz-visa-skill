#!/usr/bin/env python3
"""Initialize a New Zealand Visa case workspace, README.md, and dynamic Excel Master Workbook.

Usage:
    python init_nz_visa_case.py \
        --visa-type Visitor-General \
        --visa-subclass "Visitor Visa (General / Tourism)" \
        --applicant "ZHANG SAN" \
        --passport-last4 5678 \
        --nationality "China (PRC)" \
        --residence "China" \
        --out-root applications
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


SUBDIRS = [
    "01-required/01-passport",
    "01-required/02-visa-photo",
    "01-required/03-funds-or-sponsorship",
    "01-required/04-employment-and-ties",
    "02-recommended/01-cover-letter",
    "02-recommended/02-itinerary-and-bookings",
    "02-recommended/03-invitation-or-sponsor",
    "02-recommended/04-inz-forms",
    "03-optional/01-travel-history",
    "03-optional/02-assets",
    "03-optional/03-source-of-funds",
    "04-drafts",
    "05-upload-ready-pdf",
    "research/snapshots",
    "submission/screenshots",
]


def sanitize_slug(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "-", value.strip()).strip("-")
    return cleaned or "Visitor"


def build_master_workbook(
    output_path: Path,
    visa_subclass: str,
    applicant: str,
    passport_last4: str,
    created_date: str,
) -> None:
    wb = Workbook()

    # Reusable styles (Excel-2007-safe, clean Arial typography, financial color coding)
    font_title = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    font_section = Font(name="Arial", size=11, bold=True, color="1F3864")
    font_header = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    font_body = Font(name="Arial", size=10, bold=False, color="000000")
    font_bold = Font(name="Arial", size=10, bold=True, color="000000")
    font_input = Font(name="Arial", size=10, bold=False, color="0000FF")
    font_link = Font(name="Arial", size=10, bold=False, color="008000")
    font_note = Font(name="Arial", size=9, italic=True, color="595959")

    fill_navy = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
    fill_slate = PatternFill(start_color="2F5597", end_color="2F5597", fill_type="solid")
    fill_sub = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    fill_input = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
    fill_total = PatternFill(start_color="EDF2F8", end_color="EDF2F8", fill_type="solid")

    thin = Side(style="thin", color="BFBFBF")
    med_navy = Side(style="medium", color="1F3864")
    border_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    border_total = Border(top=thin, bottom=med_navy, left=thin, right=thin)

    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_right = Alignment(horizontal="right", vertical="center", wrap_text=True)

    fmt_nzd = '"NZ$"#,##0;("NZ$"#,##0);"-"'
    fmt_cny = '"¥"#,##0;("¥"#,##0);"-"'
    fmt_pct = "0.0%"
    fmt_ratio = '0.0"x"'
    fmt_rate = "0.0000"
    fmt_int = "#,##0"

    # =========================================================================
    # SHEET 1: Checklist_Tracker
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Checklist_Tracker"
    ws1.views.sheetView[0].showGridLines = True

    ws1.merge_cells("A1:H1")
    ws1["A1"] = f"New Zealand Visa Application — Master Checklist ({visa_subclass})"
    ws1["A1"].font = font_title
    ws1["A1"].fill = fill_navy
    ws1["A1"].alignment = align_left
    ws1.row_dimensions[1].height = 28

    ws1.merge_cells("A2:H2")
    ws1["A2"] = (
        f"Applicant: {applicant} (Passport last 4: {passport_last4}) | Created: {created_date} | "
        "Legend: Blue text + Yellow fill = user editable; Black = formula; Status values: Pending / Compliant / Needs Fix / Redo / N/A"
    )
    ws1["A2"].font = font_note
    ws1["A2"].alignment = align_left
    ws1.row_dimensions[2].height = 20

    # Dashboard summary block (rows 4-8)
    dash_headers = ["Tier", "Total Items", "Compliant", "Needs Fix / Redo", "Pending", "Completion %", "Notes", "Target Folder"]
    for col_idx, text in enumerate(dash_headers, start=1):
        cell = ws1.cell(row=4, column=col_idx, value=text)
        cell.font = font_header
        cell.fill = fill_slate
        cell.alignment = align_center
        cell.border = border_cell
    ws1.row_dimensions[4].height = 22

    # Checklist data rows start at row 12 and end at row 23 (12 default rows)
    data_start, data_end = 12, 23
    tiers = [
        ("Required", "Must be Compliant before Stage 6 submission", "01-required/"),
        ("Recommended", "Strongly improves NZ Bona Fide & approval clarity", "02-recommended/"),
        ("Optional", "Reinforces weak profile areas if applicable", "03-optional/"),
    ]
    for idx, (tier_name, tier_note, folder_hint) in enumerate(tiers, start=5):
        ws1.cell(row=idx, column=1, value=tier_name).font = font_bold
        ws1.cell(row=idx, column=2, value=f'=COUNTIF($B${data_start}:$B${data_end},A{idx})').number_format = fmt_int
        ws1.cell(row=idx, column=3, value=f'=COUNTIFS($B${data_start}:$B${data_end},A{idx},$F${data_start}:$F${data_end},"Compliant")').number_format = fmt_int
        ws1.cell(
            row=idx,
            column=4,
            value=(
                f'=COUNTIFS($B${data_start}:$B${data_end},A{idx},$F${data_start}:$F${data_end},"Needs Fix")'
                f'+COUNTIFS($B${data_start}:$B${data_end},A{idx},$F${data_start}:$F${data_end},"Redo")'
            ),
        ).number_format = fmt_int
        ws1.cell(row=idx, column=5, value=f'=COUNTIFS($B${data_start}:$B${data_end},A{idx},$F${data_start}:$F${data_end},"Pending")').number_format = fmt_int
        ws1.cell(row=idx, column=6, value=f"=IF(B{idx}>0,C{idx}/B{idx},0)").number_format = fmt_pct
        ws1.cell(row=idx, column=7, value=tier_note).font = font_note
        ws1.cell(row=idx, column=8, value=folder_hint).font = font_body
        for c in range(1, 9):
            cell = ws1.cell(row=idx, column=c)
            if c in (2, 3, 4, 5, 6):
                cell.font = font_body
                cell.alignment = align_right
            elif c == 1:
                cell.alignment = align_center
            else:
                cell.alignment = align_left
            cell.border = border_cell
        ws1.row_dimensions[idx].height = 20

    # Total dashboard row (row 8)
    ws1.cell(row=8, column=1, value="TOTAL").font = font_bold
    for c in (2, 3, 4, 5):
        col_ltr = get_column_letter(c)
        cell = ws1.cell(row=8, column=c, value=f"=SUM({col_ltr}5:{col_ltr}7)")
        cell.font = font_bold
        cell.number_format = fmt_int
        cell.alignment = align_right
    c_pct = ws1.cell(row=8, column=6, value="=IF(B8>0,C8/B8,0)")
    c_pct.font = font_bold
    c_pct.number_format = fmt_pct
    c_pct.alignment = align_right
    ws1.cell(row=8, column=7, value="All items excluding N/A should reach 100% Required").font = font_note
    ws1.cell(row=8, column=8, value="05-upload-ready-pdf/").font = font_bold
    for c in range(1, 9):
        ws1.cell(row=8, column=c).fill = fill_total
        ws1.cell(row=8, column=c).border = border_total
    ws1.row_dimensions[8].height = 22

    # Checklist table header (row 11)
    ws1.cell(row=10, column=1, value="Document Checklist (Update Status Column in Yellow Cells)").font = font_section
    item_headers = [
        "ID",
        "Tier",
        "Material / Evidence Item",
        "Acquisition Tag",
        "Certified EN Translation?",
        "Status",
        "Upload PDF Filename",
        "Notes & Official INZ Citation",
    ]
    for col_idx, text in enumerate(item_headers, start=1):
        cell = ws1.cell(row=11, column=col_idx, value=text)
        cell.font = font_header
        cell.fill = fill_navy
        cell.alignment = align_center
        cell.border = border_cell
    ws1.row_dimensions[11].height = 24

    default_items = [
        ("R-01", "Required", "Valid Passport (Bio Page + Prior Visas)", "[original]", "No", "Pending", "01_Passport_Bio_and_Prior_Visas.pdf", "Verify live passport validity rule on immigration.govt.nz"),
        ("R-02", "Required", "Digital Visa Photo (INZ Spec)", "[photo-spec]", "N/A", "Pending", "02_Digital_Photo.jpg", "Run pdf_toolkit.py check-photo before upload"),
        ("R-03", "Required", "Proof of Funds (6-Month Bank Statements)", "[third-party-issued]", "Yes if non-EN", "Pending", "02_Funds_BankStatements.pdf", "Verify live NZD/month requirement in Stage 2"),
        ("R-04", "Required", "Employment & Approved Leave Letter / Ties", "[third-party-issued]", "Yes if non-EN", "Pending", "03_Employment_and_Leave.pdf", "Company letterhead, official seal, exact leave dates"),
        ("M-01", "Recommended", "Cover Letter (Bona Fide & Return Ties)", "[Skill-drafted]", "Draft in EN", "Pending", "04_Cover_Letter_and_Itinerary.pdf", "Clear all 【NEEDS USER INPUT】 before signing"),
        ("M-02", "Recommended", "Day-by-Day NZ Travel Itinerary", "[Skill-drafted]", "Draft in EN", "Pending", "04_Cover_Letter_and_Itinerary.pdf", "Keep dates synced with Itinerary_Planner sheet"),
        ("M-03", "Recommended", "Return Flight & Accommodation Plans", "[original]", "Yes if non-EN", "Pending", "05_Travel_Bookings.pdf", "Verify INZ guidance before buying non-refundable fares"),
        ("M-04", "Recommended", "Supplementary Form (e.g., INZ 1027)", "[INZ-PDF-form]", "EN Form", "Pending", "06_INZ1027_Supplementary.pdf", "Verify live nationality applicability in Stage 2"),
        ("M-05", "Recommended", "Invitation Letter / INZ 1025 Sponsorship", "[INZ-PDF-form]", "EN Form", "N/A", "07_Invitation_and_INZ1025.pdf", "Change from N/A to Pending if visiting NZ host/sponsor"),
        ("O-01", "Optional", "Prior Developed-Country Visas & Stamps", "[original]", "No", "Pending", "01_Passport_Bio_and_Prior_Visas.pdf", "Strengthens Bona Fide compliance record"),
        ("O-02", "Optional", "Source-of-Funds / Lump-Sum Explanation", "[Skill-drafted]", "Draft in EN", "N/A", "02_Funds_BankStatements.pdf", "Use if any recent large bank deposits appear"),
        ("O-03", "Optional", "Property Deed / Family / Additional Assets", "[original]", "Yes if non-EN", "Pending", "08_Additional_Ties_Assets.pdf", "Certified translation required for non-English deeds"),
    ]

    for row_idx, row_vals in enumerate(default_items, start=data_start):
        for col_idx, val in enumerate(row_vals, start=1):
            cell = ws1.cell(row=row_idx, column=col_idx, value=val)
            cell.border = border_cell
            if col_idx == 6:
                cell.font = font_input
                cell.fill = fill_input
                cell.alignment = align_center
            elif col_idx in (1, 2, 4, 5):
                cell.font = font_body
                cell.alignment = align_center
            else:
                cell.font = font_body
                cell.alignment = align_left
        ws1.row_dimensions[row_idx].height = 24

    col_widths_1 = [8, 15, 36, 20, 20, 14, 34, 44]
    for i, w in enumerate(col_widths_1, start=1):
        ws1.column_dimensions[get_column_letter(i)].width = w
    ws1.freeze_panes = "A12"

    # =========================================================================
    # SHEET 3 FIRST (reference targets for Budget_and_Funds): Itinerary_Planner
    # =========================================================================
    ws3 = wb.create_sheet(title="Itinerary_Planner")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:I1")
    ws3["A1"] = "New Zealand Day-by-Day Travel Itinerary & Daily Cost Planner"
    ws3["A1"].font = font_title
    ws3["A1"].fill = fill_navy
    ws3["A1"].alignment = align_left
    ws3.row_dimensions[1].height = 28

    ws3.merge_cells("A2:I2")
    ws3["A2"] = (
        "Truthfulness Rule: Fill ONLY user-confirmed cities, hotels, and activities. Never invent attractions. "
        "Row 5 is an example format row — replace with your actual trip dates."
    )
    ws3["A2"].font = font_note
    ws3["A2"].alignment = align_left
    ws3.row_dimensions[2].height = 20

    itin_headers = [
        "Day #",
        "Date (YYYY-MM-DD)",
        "City / Region",
        "Accommodation & Booking Ref",
        "Planned Activity (User-Provided)",
        "Inter-City Transport",
        "Est. Accommodation (NZD)",
        "Est. Daily Living & Activity (NZD)",
        "Daily Total (NZD)",
    ]
    for col_idx, text in enumerate(itin_headers, start=1):
        cell = ws3.cell(row=4, column=col_idx, value=text)
        cell.font = font_header
        cell.fill = fill_navy
        cell.alignment = align_center
        cell.border = border_cell
    ws3.row_dimensions[4].height = 26

    # Rows 5..18 = 14 editable itinerary slots; Row 19 = Total row
    itin_start, itin_end, itin_total = 5, 18, 19
    example_row = [
        1,
        "2026-10-01",
        "【NEEDS USER INPUT: city】",
        "【NEEDS USER INPUT: hotel/host】",
        "【NEEDS USER INPUT: planned activity】",
        "【NEEDS USER INPUT: flight/car】",
        0,
        0,
    ]
    for r in range(itin_start, itin_end + 1):
        if r == itin_start:
            vals = example_row
        else:
            vals = [None, None, None, None, None, None, 0, 0]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws3.cell(row=r, column=c_idx, value=val)
            cell.font = font_input
            cell.fill = fill_input
            cell.border = border_cell
            if c_idx == 1:
                cell.alignment = align_center
                cell.number_format = fmt_int
            elif c_idx == 2:
                cell.alignment = align_center
                cell.number_format = "yyyy-mm-dd"
            elif c_idx in (7, 8):
                cell.alignment = align_right
                cell.number_format = fmt_nzd
            else:
                cell.alignment = align_left
        tot_cell = ws3.cell(row=r, column=9, value=f"=G{r}+H{r}")
        tot_cell.font = font_body
        tot_cell.alignment = align_right
        tot_cell.number_format = fmt_nzd
        tot_cell.border = border_cell
        ws3.row_dimensions[r].height = 22

    # Total row (row 19)
    ws3.cell(row=itin_total, column=1, value="TOTAL").font = font_bold
    ws3.cell(row=itin_total, column=2, value=f"=COUNTA(B{itin_start}:B{itin_end})").number_format = '0" days"'
    ws3.cell(row=itin_total, column=3, value="Planned itinerary days & NZD subtotal").font = font_note
    ws3.cell(row=itin_total, column=7, value=f"=SUM(G{itin_start}:G{itin_end})").number_format = fmt_nzd
    ws3.cell(row=itin_total, column=8, value=f"=SUM(H{itin_start}:H{itin_end})").number_format = fmt_nzd
    ws3.cell(row=itin_total, column=9, value=f"=SUM(I{itin_start}:I{itin_end})").number_format = fmt_nzd
    for c in range(1, 10):
        cell = ws3.cell(row=itin_total, column=c)
        cell.fill = fill_total
        cell.border = border_total
        if c in (2, 7, 8, 9):
            cell.font = font_bold
            cell.alignment = align_right
        elif c == 1:
            cell.alignment = align_center
    ws3.row_dimensions[itin_total].height = 24

    col_widths_3 = [8, 18, 22, 28, 36, 22, 22, 24, 18]
    for i, w in enumerate(col_widths_3, start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w
    ws3.freeze_panes = "A5"

    # =========================================================================
    # SHEET 2: Budget_and_Funds (placed as 2nd tab)
    # =========================================================================
    ws2 = wb.create_sheet(title="Budget_and_Funds", index=1)
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:F1")
    ws2["A1"] = "New Zealand Visa — Trip Budget, Available Funds & INZ Threshold Reconciliation"
    ws2["A1"].font = font_title
    ws2["A1"].fill = fill_navy
    ws2["A1"].alignment = align_left
    ws2.row_dimensions[1].height = 28

    ws2.merge_cells("A2:F2")
    ws2["A2"] = (
        "Color Key: Blue + Yellow = User/Stage-2 verified input | Black = Formula | Green = Cross-sheet link. "
        "Update Stage-2 INZ fees, IVL, and living-funds threshold from live immigration.govt.nz citations."
    )
    ws2["A2"].font = font_note
    ws2["A2"].alignment = align_left
    ws2.row_dimensions[2].height = 20

    # Section 1: Key Assumptions (rows 4-10)
    ws2.cell(row=4, column=1, value="1. Key Assumptions & Verified INZ Parameters").font = font_section
    assump_headers = ["Parameter", "Value", "Unit", "Source / Verification Citation", "", ""]
    for c_idx in range(1, 5):
        cell = ws2.cell(row=5, column=c_idx, value=assump_headers[c_idx - 1])
        cell.font = font_header
        cell.fill = fill_slate
        cell.alignment = align_center
        cell.border = border_cell

    assumptions = [
        ("Exchange Rate (CNY per 1 NZD)", 4.30, "CNY/NZD", "【NEEDS USER INPUT: live FX rate & date】", fmt_rate, True),
        ("Planned Stay Duration (from Itinerary)", "=Itinerary_Planner!B19", "Days", "Auto-linked from Itinerary_Planner", fmt_int, False),
        ("INZ Official Visa Application Fee", 0, "NZD", "【NEEDS USER INPUT: Stage 2 immigration.govt.nz citation】", fmt_nzd, True),
        ("INZ IVL (International Visitor Levy)", 0, "NZD", "【NEEDS USER INPUT: Stage 2 immigration.govt.nz citation】", fmt_nzd, True),
        ("INZ Guideline Funds per Month", 1000, "NZD/month", "Verify live INZ threshold (e.g. NZ$1,000 or NZ$400 if prepaid accom) in Stage 2", fmt_nzd, True),
    ]
    for offset, (param, val, unit, src, num_fmt, is_input) in enumerate(assumptions, start=6):
        c1 = ws2.cell(row=offset, column=1, value=param)
        c2 = ws2.cell(row=offset, column=2, value=val)
        c3 = ws2.cell(row=offset, column=3, value=unit)
        c4 = ws2.cell(row=offset, column=4, value=src)
        c1.font = font_body
        c1.alignment = align_left
        c2.number_format = num_fmt
        c2.alignment = align_right
        if is_input:
            c2.font = font_input
            c2.fill = fill_input
        else:
            c2.font = font_link
        c3.font = font_body
        c3.alignment = align_center
        c4.font = font_note
        c4.alignment = align_left
        for col_i in range(1, 5):
            ws2.cell(row=offset, column=col_i).border = border_cell
        ws2.row_dimensions[offset].height = 22

    # Section 2: Trip Cost Breakdown (rows 12-20)
    ws2.cell(row=12, column=1, value="2. Estimated Trip Cost Breakdown").font = font_section
    cost_headers = ["Cost Category", "Amount (NZD)", "Amount (CNY)", "Share of Budget", "Notes / Evidence Reference"]
    for c_idx, text in enumerate(cost_headers, start=1):
        cell = ws2.cell(row=13, column=c_idx, value=text)
        cell.font = font_header
        cell.fill = fill_navy
        cell.alignment = align_center
        cell.border = border_cell

    cost_rows = [
        ("INZ Visa Fee + IVL", "=B8+B9", "=B14*$B$6", "=IF($B$20>0,B14/$B$20,0)", "Auto-summed from Section 1", False, False),
        ("Return International Airfare", 0, "=B15*$B$6", "=IF($B$20>0,B15/$B$20,0)", "User flight quote / booking", True, False),
        ("Accommodation (Linked from Itinerary)", "=Itinerary_Planner!G19", "=B16*$B$6", "=IF($B$20>0,B16/$B$20,0)", "Cross-sheet link from Itinerary_Planner", False, True),
        ("Daily Living, Food & Local Transport (Linked)", "=Itinerary_Planner!H19", "=B17*$B$6", "=IF($B$20>0,B17/$B$20,0)", "Cross-sheet link from Itinerary_Planner", False, True),
        ("Travel & Medical Insurance + Translations", 0, "=B18*$B$6", "=IF($B$20>0,B18/$B$20,0)", "User quote for insurance & certified translations", True, False),
        ("Contingency Buffer", 0, "=B19*$B$6", "=IF($B$20>0,B19/$B$20,0)", "Optional user-defined reserve", True, False),
    ]
    for r_idx, (cat, nzd_v, cny_f, share_f, note, is_inp, is_lnk) in enumerate(cost_rows, start=14):
        ws2.cell(row=r_idx, column=1, value=cat).font = font_body
        c_nzd = ws2.cell(row=r_idx, column=2, value=nzd_v)
        c_cny = ws2.cell(row=r_idx, column=3, value=cny_f)
        c_shr = ws2.cell(row=r_idx, column=4, value=share_f)
        c_nt = ws2.cell(row=r_idx, column=5, value=note)

        c_nzd.number_format = fmt_nzd
        c_cny.number_format = fmt_cny
        c_shr.number_format = fmt_pct
        c_nzd.alignment = align_right
        c_cny.alignment = align_right
        c_shr.alignment = align_right
        c_nt.alignment = align_left

        c_nzd.font = font_input if is_inp else (font_link if is_lnk else font_body)
        if is_inp:
            c_nzd.fill = fill_input
        c_cny.font = font_body
        c_shr.font = font_body
        c_nt.font = font_note
        for ci in range(1, 6):
            ws2.cell(row=r_idx, column=ci).border = border_cell
        ws2.row_dimensions[r_idx].height = 22

    # Total Trip Cost row (row 20)
    ws2.cell(row=20, column=1, value="TOTAL ESTIMATED TRIP COST").font = font_bold
    ws2.cell(row=20, column=2, value="=SUM(B14:B19)").number_format = fmt_nzd
    ws2.cell(row=20, column=3, value="=SUM(C14:C19)").number_format = fmt_cny
    ws2.cell(row=20, column=4, value="=SUM(D14:D19)").number_format = fmt_pct
    ws2.cell(row=20, column=5, value="Must align with Cover Letter & Statement of Funds").font = font_note
    for ci in range(1, 6):
        cell = ws2.cell(row=20, column=ci)
        cell.fill = fill_total
        cell.border = border_total
        if ci in (2, 3, 4):
            cell.font = font_bold
            cell.alignment = align_right
    ws2.row_dimensions[20].height = 24

    # Section 3: Available Liquid Funds & Coverage Check (rows 22-31)
    ws2.cell(row=22, column=1, value="3. Available Liquid Funds (Match Bank Statements Verbatim)").font = font_section
    fund_headers = ["Funding Source / Account", "Balance (CNY)", "Equivalent (NZD)", "Document File", "Verification Notes"]
    for c_idx, text in enumerate(fund_headers, start=1):
        cell = ws2.cell(row=23, column=c_idx, value=text)
        cell.font = font_header
        cell.fill = fill_navy
        cell.alignment = align_center
        cell.border = border_cell

    fund_rows = [
        ("Primary Salary Bank Account (Last 4: XXXX)", 0, "=IF($B$6>0,B24/$B$6,0)", "01-required/03-funds-or-sponsorship/", "6-month stamped bank statement"),
        ("Savings / Term Deposit Account", 0, "=IF($B$6>0,B25/$B$6,0)", "01-required/03-funds-or-sponsorship/", "Must be readily accessible / liquid"),
        ("Credit Card Available Limit (If Used)", 0, "=IF($B$6>0,B26/$B$6,0)", "01-required/03-funds-or-sponsorship/", "Recent statement showing limit"),
        ("NZ Sponsor Support (INZ 1025, if applicable)", 0, "=IF($B$6>0,B27/$B$6,0)", "02-recommended/03-invitation-or-sponsor/", "Include sponsor NZ bank/employment proof"),
    ]
    for r_idx, (src_name, bal_cny, nzd_f, doc_f, note) in enumerate(fund_rows, start=24):
        ws2.cell(row=r_idx, column=1, value=src_name).font = font_body
        c_cny = ws2.cell(row=r_idx, column=2, value=bal_cny)
        c_nzd = ws2.cell(row=r_idx, column=3, value=nzd_f)
        ws2.cell(row=r_idx, column=4, value=doc_f).font = font_body
        ws2.cell(row=r_idx, column=5, value=note).font = font_note
        c_cny.font = font_input
        c_cny.fill = fill_input
        c_cny.number_format = fmt_cny
        c_cny.alignment = align_right
        c_nzd.font = font_body
        c_nzd.number_format = fmt_nzd
        c_nzd.alignment = align_right
        for ci in range(1, 6):
            ws2.cell(row=r_idx, column=ci).border = border_cell
        ws2.row_dimensions[r_idx].height = 22

    # Total Available Funds (row 28)
    ws2.cell(row=28, column=1, value="TOTAL AVAILABLE LIQUID FUNDS").font = font_bold
    ws2.cell(row=28, column=2, value="=SUM(B24:B27)").number_format = fmt_cny
    ws2.cell(row=28, column=3, value="=SUM(C24:C27)").number_format = fmt_nzd
    ws2.cell(row=28, column=4, value="Reconciled Total").font = font_bold
    ws2.cell(row=28, column=5, value="Zero rounding vs official statements").font = font_note
    for ci in range(1, 6):
        cell = ws2.cell(row=28, column=ci)
        cell.fill = fill_total
        cell.border = border_total
        if ci in (2, 3):
            cell.font = font_bold
            cell.alignment = align_right
    ws2.row_dimensions[28].height = 24

    # Adequacy KPIs (rows 29-31)
    kpis = [
        ("Estimated INZ Minimum Funds Guideline (NZD)", "=MAX(1,ROUNDUP(B7/30,0))*B10", fmt_nzd, "Based on ceiling of stay months × Stage 2 INZ monthly guideline"),
        ("Surplus / (Shortfall) vs INZ Guideline (NZD)", "=C28-B29", fmt_nzd, "Positive = meets/exceeds INZ living-funds guideline"),
        ("Trip Cost Coverage Multiple (Available / Trip Cost)", "=IF(B20>0,C28/B20,0)", fmt_ratio, "Higher multiple indicates stronger financial comfort"),
    ]
    for r_idx, (label, formula, nfmt, note) in enumerate(kpis, start=29):
        ws2.cell(row=r_idx, column=1, value=label).font = font_bold
        c_val = ws2.cell(row=r_idx, column=2, value=formula)
        c_val.font = font_bold
        c_val.number_format = nfmt
        c_val.alignment = align_right
        ws2.cell(row=r_idx, column=3, value="").font = font_body
        ws2.cell(row=r_idx, column=4, value="Auto-calculated").font = font_note
        ws2.cell(row=r_idx, column=5, value=note).font = font_note
        for ci in range(1, 6):
            ws2.cell(row=r_idx, column=ci).fill = fill_sub
            ws2.cell(row=r_idx, column=ci).border = border_cell
        ws2.row_dimensions[r_idx].height = 22

    # Section 4: Lump-Sum Inflow Audit Log (rows 33-37)
    ws2.cell(row=33, column=1, value="4. Lump-Sum Inflow Audit Log (Flag Any Large Deposit Within Last 3-6 Months)").font = font_section
    lump_headers = ["Deposit Date", "Bank / Account", "Amount (CNY)", "Source Explanation", "Supporting Evidence File"]
    for c_idx, text in enumerate(lump_headers, start=1):
        cell = ws2.cell(row=34, column=c_idx, value=text)
        cell.font = font_header
        cell.fill = fill_slate
        cell.alignment = align_center
        cell.border = border_cell
    for r_idx in range(35, 38):
        for ci in range(1, 6):
            cell = ws2.cell(row=r_idx, column=ci, value=None)
            cell.font = font_input
            cell.fill = fill_input
            cell.border = border_cell
            if ci == 1:
                cell.number_format = "yyyy-mm-dd"
                cell.alignment = align_center
            elif ci == 3:
                cell.number_format = fmt_cny
                cell.alignment = align_right
            else:
                cell.alignment = align_left
        ws2.row_dimensions[r_idx].height = 20

    col_widths_2 = [42, 18, 18, 28, 44, 10]
    for i, w in enumerate(col_widths_2, start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "A4"

    # Page setup (A4 landscape for clean PDF export)
    for ws in (ws1, ws2, ws3):
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    wb.save(output_path)


def render_readme(
    template_path: Path,
    output_path: Path,
    replacements: dict[str, str],
) -> None:
    content = template_path.read_text(encoding="utf-8")
    for key, val in replacements.items():
        content = content.replace("{" + key + "}", val)
    output_path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a New Zealand Visa case workspace and Excel Master Workbook.")
    parser.add_argument("--visa-type", default="Visitor-General", help="Short slug for folder name (e.g., Visitor-General, Student, AEWV)")
    parser.add_argument("--visa-subclass", default="Visitor Visa (General / Tourism)", help="Exact official NZ visa stream name")
    parser.add_argument("--applicant", default="【NEEDS USER INPUT: Applicant Full Name】", help="Applicant full name (passport MRZ)")
    parser.add_argument("--passport-last4", default="XXXX", help="Last 4 digits of passport number only (never store full number)")
    parser.add_argument("--nationality", default="【NEEDS USER INPUT: Passport Nationality】", help="Passport nationality")
    parser.add_argument("--residence", default="【NEEDS USER INPUT: Residence Country】", help="Current country of residence")
    parser.add_argument("--entry-date", default="【NEEDS USER INPUT: YYYY-MM-DD】", help="Intended NZ arrival date")
    parser.add_argument("--exit-date", default="【NEEDS USER INPUT: YYYY-MM-DD】", help="Intended NZ departure date")
    parser.add_argument("--duration", default="【NEEDS USER INPUT: X days】", help="Stay length")
    parser.add_argument("--entry-type", default="Single / Multiple (confirm in Stage 1)", help="Single or Multiple entry")
    parser.add_argument("--date", default=dt.date.today().strftime("%Y%m%d"), help="Case start date YYYYMMDD")
    parser.add_argument("--out-root", default="applications", help="Parent directory for visa case folders")
    args = parser.parse_args()

    skill_dir = Path(__file__).resolve().parent.parent
    template_path = skill_dir / "assets" / "readme-template.md"

    slug = sanitize_slug(args.visa_type)
    case_dir = Path(args.out_root).resolve() / f"NZ-{slug}-{args.date}"
    case_dir.mkdir(parents=True, exist_ok=True)
    for rel in SUBDIRS:
        (case_dir / rel).mkdir(parents=True, exist_ok=True)

    iso_date = f"{args.date[:4]}-{args.date[4:6]}-{args.date[6:8]}" if len(args.date) == 8 else dt.date.today().isoformat()

    replacements = {
        "VISA_TYPE": args.visa_type,
        "VISA_SUBCLASS": args.visa_subclass,
        "APPLICANT_NAME": args.applicant,
        "PASSPORT_LAST4": args.passport_last4[-4:],
        "NATIONALITY": args.nationality,
        "RESIDENCE_COUNTRY": args.residence,
        "ENTRY_DATE": args.entry_date,
        "EXIT_DATE": args.exit_date,
        "DURATION": args.duration,
        "ENTRY_TYPE": args.entry_type,
        "APPLY_METHOD": "Verify live portal in Stage 2",
        "PORTAL_URL": "https://www.immigration.govt.nz/",
        "FEE_SUMMARY": "Verify live Visa Fee + IVL in Stage 2",
        "FEE_URL": "https://www.immigration.govt.nz/",
        "PROCESSING_TIME": "Verify live processing time in Stage 2",
        "TIME_URL": "https://www.immigration.govt.nz/",
        "RISK_TIER": "Pending Stage 3 assessment",
        "CREATED_DATE": iso_date,
        "FETCH_DATE": iso_date,
        "N": "4",
        "STAGE_NAME": "Materials Checklist & Preparation",
    }

    readme_path = case_dir / "README.md"
    if template_path.exists():
        render_readme(template_path, readme_path, replacements)
    else:
        readme_path.write_text(f"# New Zealand Visa Application — {args.visa_subclass}\n", encoding="utf-8")

    workbook_path = case_dir / "NZ_Visa_Master_Workbook.xlsx"
    build_master_workbook(
        output_path=workbook_path,
        visa_subclass=args.visa_subclass,
        applicant=args.applicant,
        passport_last4=args.passport_last4[-4:],
        created_date=iso_date,
    )

    research_placeholder = case_dir / "research" / "research-summary.md"
    if not research_placeholder.exists():
        research_placeholder.write_text(
            f"# NZ Visa Research Brief — {args.visa_subclass}\n\n"
            f"> Pending Stage 2 live fetch from `immigration.govt.nz`.\n",
            encoding="utf-8",
        )

    print(f"OK: Initialized NZ Visa workspace at {case_dir}")
    print(f"  - README:   {readme_path}")
    print(f"  - Workbook: {workbook_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
