#!/usr/bin/env python3
"""End-to-end automated verification suite for the nz-visa Skill.

Validates:
  1. SKILL.md frontmatter and every referenced file under references/, assets/, scripts/.
  2. init_nz_visa_case.py workspace layout, README.md, and Excel Master Workbook formula integrity.
  3. build_nz_letter_docx.py draft mode + strict --final placeholder rejection & clean acceptance.
  4. pdf_toolkit.py check-photo, images-to-pdf, and check-boxes.
  5. audit_case.py folder audit & placeholder detection.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image


SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
PY = sys.executable


def run_cmd(cmd: list[str], expect_code: int = 0) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != expect_code:
        raise AssertionError(
            f"Command failed (expected exit {expect_code}, got {proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def test_skill_structure() -> None:
    skill_md = SKILL_DIR / "SKILL.md"
    assert skill_md.exists(), "SKILL.md missing"
    content = skill_md.read_text(encoding="utf-8")
    assert content.startswith("---\n"), "SKILL.md missing YAML frontmatter"
    assert "name: nz-visa" in content, "SKILL.md name must be nz-visa"

    # Verify every references/*.md and scripts/*.py mentioned in SKILL.md exists
    refs = set(re.findall(r"(?:references|scripts|assets)/[A-Za-z0-9_.-]+", content))
    assert refs, "No relative resource references found in SKILL.md"
    for rel in sorted(refs):
        target = SKILL_DIR / rel
        assert target.exists(), f"Referenced resource missing: {rel}"

    # Verify all 4 mandatory priority official INZ URLs exist in SKILL.md and Stage 2 reference
    mandatory_urls = [
        "https://www.immigration.govt.nz/",
        "https://www.immigration.govt.nz/visas/visitor-visa/",
        "https://www.immigration.govt.nz/visas/group-visitor-visa/",
        "https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/including-family-in-your-online-application/",
    ]
    stage2_content = (SKILL_DIR / "references" / "nz-visa-intake-and-research.md").read_text(encoding="utf-8")
    for url in mandatory_urls:
        assert url in content, f"Mandatory INZ URL missing from SKILL.md: {url}"
        assert url in stage2_content, f"Mandatory INZ URL missing from nz-visa-intake-and-research.md: {url}"

    print(f"[PASS] Skill structure, {len(refs)} referenced files & 4 mandatory official INZ URLs verified.")


def test_end_to_end_case_pipeline() -> None:
    tmp_path = SKILL_DIR / ".verify_tmp"
    if tmp_path.exists():
        shutil.rmtree(tmp_path)
    tmp_path.mkdir(parents=True, exist_ok=True)
    try:
        apps_root = tmp_path / "applications"

        # 1. Initialize case
        run_cmd(
            [
                PY,
                str(SCRIPTS_DIR / "init_nz_visa_case.py"),
                "--visa-type",
                "Visitor-General",
                "--visa-subclass",
                "Visitor Visa (General / Tourism)",
                "--applicant",
                "TEST APPLICANT",
                "--passport-last4",
                "9876",
                "--nationality",
                "China (PRC)",
                "--residence",
                "China",
                "--date",
                "20261126",
                "--out-root",
                str(apps_root),
            ]
        )

        case_dir = apps_root / "NZ-Visitor-General-20261126"
        assert (case_dir / "README.md").exists(), "README.md not generated"
        wb_path = case_dir / "NZ_Visa_Master_Workbook.xlsx"
        assert wb_path.exists(), "NZ_Visa_Master_Workbook.xlsx not generated"

        # Verify Excel formulas exist (no hardcoded totals) and zero unsupported functions
        wb = load_workbook(wb_path, data_only=False)
        assert wb.sheetnames == ["Checklist_Tracker", "Budget_and_Funds", "Itinerary_Planner"]
        formula_count = 0
        banned = ("XLOOKUP(", "XMATCH(", "FILTER(", "UNIQUE(", "SORT(", "SEQUENCE(")
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("="):
                        formula_count += 1
                        for b in banned:
                            assert b not in val.upper(), f"Banned formula {b} found: {val}"
        assert formula_count >= 35, f"Expected >= 35 dynamic formulas, found {formula_count}"
        print(f"[PASS] Case initializer & Excel Master Workbook verified ({formula_count} safe formulas).")

        # 2. Test DOCX builder placeholder gate (draft vs --final fail vs --final pass)
        draft_md = case_dir / "04-drafts" / "cover-letter-draft-v1.md"
        draft_md.write_text(
            "# Supporting Cover Letter\n\n"
            "Subject: New Zealand Visitor Visa Application\n\n"
            "## 1. Background\n"
            "Applicant salary: 【NEEDS USER INPUT: exact monthly salary】.\n\n"
            "| Day | Date | City |\n"
            "|---|---|---|\n"
            "| Day 1 | 2026-12-01 | Auckland |\n",
            encoding="utf-8",
        )
        draft_docx = case_dir / "04-drafts" / "cover-letter-draft-v1.docx"
        run_cmd([PY, str(SCRIPTS_DIR / "build_nz_letter_docx.py"), "--input", str(draft_md), "--output", str(draft_docx)], expect_code=0)
        assert draft_docx.exists(), "Draft DOCX not created"

        # --final must fail with exit code 2 when placeholder remains
        final_docx = case_dir / "02-recommended" / "01-cover-letter" / "cover-letter-final.docx"
        run_cmd([PY, str(SCRIPTS_DIR / "build_nz_letter_docx.py"), "--input", str(draft_md), "--output", str(final_docx), "--final"], expect_code=2)
        assert not final_docx.exists(), "Final DOCX should NOT be created when placeholders exist"

        # Clean version must pass --final
        clean_md = case_dir / "04-drafts" / "cover-letter-clean.md"
        clean_md.write_text(
            "# Supporting Cover Letter\n\n"
            "Subject: New Zealand Visitor Visa Application\n\n"
            "## 1. Background\n"
            "Applicant salary: RMB 18,000 pre-tax per month.\n\n"
            "| Day | Date | City |\n"
            "|---|---|---|\n"
            "| Day 1 | 2026-12-01 | Auckland |\n",
            encoding="utf-8",
        )
        run_cmd([PY, str(SCRIPTS_DIR / "build_nz_letter_docx.py"), "--input", str(clean_md), "--output", str(final_docx), "--final"], expect_code=0)
        assert final_docx.exists(), "Clean final DOCX not created"
        print("[PASS] DOCX builder & --final placeholder gate verified.")

        # 3. Test pdf_toolkit.py (check-photo, images-to-pdf, check-boxes)
        photo_path = case_dir / "01-required" / "02-visa-photo" / "nz_photo.jpg"
        Image.new("RGB", (900, 1200), (235, 240, 245)).save(photo_path, format="JPEG", quality=92)
        res_photo = run_cmd([PY, str(SCRIPTS_DIR / "pdf_toolkit.py"), "check-photo", str(photo_path), "--min-kb", "1"])
        photo_json = json.loads(res_photo.stdout)
        assert photo_json["status"] == "PASS", f"Expected photo PASS, got {photo_json}"

        scan1 = tmp_path / "scan1.png"
        scan2 = tmp_path / "scan2.png"
        Image.new("RGB", (1200, 1600), (250, 250, 250)).save(scan1)
        Image.new("RGB", (1600, 1200), (245, 248, 252)).save(scan2)
        bundled_pdf = case_dir / "05-upload-ready-pdf" / "01_Passport_Scan.pdf"
        run_cmd([PY, str(SCRIPTS_DIR / "pdf_toolkit.py"), "images-to-pdf", str(scan1), str(scan2), "--output", str(bundled_pdf), "--max-mb", "8"])
        assert bundled_pdf.exists() and bundled_pdf.stat().st_size > 1000, "Bundled A4 PDF missing or empty"

        boxes_json = tmp_path / "fields.json"
        boxes_json.write_text(
            json.dumps(
                {
                    "pages": [{"page_number": 1, "pdf_width": 595, "pdf_height": 842}],
                    "form_fields": [
                        {
                            "page_number": 1,
                            "description": "Family Name",
                            "label_bounding_box": [40, 100, 140, 118],
                            "entry_bounding_box": [150, 100, 350, 120],
                            "entry_text": {"text": "ZHANG", "font_size": 10},
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        run_cmd([PY, str(SCRIPTS_DIR / "pdf_toolkit.py"), "check-boxes", str(boxes_json)], expect_code=0)
        print("[PASS] pdf_toolkit.py (check-photo, images-to-pdf, check-boxes) verified.")

        # 4. Test audit_case.py
        res_audit = run_cmd([PY, str(SCRIPTS_DIR / "audit_case.py"), str(case_dir), "--json"])
        audit = json.loads(res_audit.stdout)
        assert audit["has_readme"] is True
        assert audit["has_master_workbook"] is True
        assert len(audit["placeholder_hits"]) >= 1, "Auditor should detect draft placeholder"
        assert len(audit["photo_checks"]) == 1 and audit["photo_checks"][0]["ok"] is True
        assert audit["upload_warnings"] == []
        print("[PASS] audit_case.py workspace compliance scanner verified.")
    finally:
        if tmp_path.exists():
            shutil.rmtree(tmp_path, ignore_errors=True)


def main() -> int:
    test_skill_structure()
    test_end_to_end_case_pipeline()
    print("\nALL NZ VISA SKILL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
