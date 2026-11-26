# Integrated PDF & INZ Official Forms Guide (NZ Visa Edition)

Integrates Anthropic's `pdf` + `FORMS.md` workflows with DeepSeek Harness's bundled `Pillow` (`PIL`) and `office_render` / `office_convert` tools, tailored specifically for **Immigration New Zealand (INZ)** supporting documents and PDF forms (`INZ 1025`, `INZ 1027`, `INZ 1146`, `INZ 1200`, `INZ 1017`, etc.).

---

## 1. Runtime Capabilities & Bundled Toolkit (`scripts/pdf_toolkit.py`)

Our bundled script `scripts/pdf_toolkit.py` operates in two layers:
- **Zero-extra-dependency layer (always available with DSH bundled `Pillow`)**:
  - `check-photo`: Validates NZ digital visa photo format (JPEG), pixel resolution, aspect ratio (~3:4 portrait), color mode, and file size against live INZ limits.
  - `images-to-pdf`: Converts phone/scanner JPG/PNG photos (passport pages, stamped employment letters, household register, certified translations) into a clean, EXIF-auto-oriented, A4-fitted, size-controlled multi-page PDF ready for `05-upload-ready-pdf/`.
- **Full PDF layer (uses `pypdf`, `pdfplumber`, `reportlab` when installed; if missing, install via `pip install pypdf pdfplumber reportlab`)**:
  - `info`: Inspect page count, dimensions, encryption, AcroForm status, and file size (MB).
  - `merge`: Combine multiple PDFs (e.g., Chinese original PDF + Certified English Translation PDF) into one INZ upload bundle.
  - `split`: Extract specific page ranges (e.g., extract only relevant bank statement pages or visa stamp pages).
  - `rotate`: Fix upside-down or sideways scanned pages (`90`, `180`, `270`).
  - `extract-text` / `extract-tables`: Read bank statements, flight itineraries, and existing PDFs (exports extracted tables directly to `.csv`/`.xlsx` if needed).
  - `check-fillable` / `extract-fields` / `fill-fillable`: Complete AcroForm workflow for fillable INZ PDFs.
  - `extract-structure` / `check-boxes` / `fill-annotations`: Complete coordinate-annotation workflow for flat/non-fillable INZ PDFs.
  - `watermark` / `decrypt`: Apply `"FOR NEW ZEALAND VISA APPLICATION ONLY"` watermarks or decrypt password-protected bank statements (using user-supplied password only!).

> **Visual inspection in DeepSeek Harness**: Load the `office` skill and call `office_render` to turn any PDF into PNG page images, then inspect every page directly with `read_image`.

---

## 2. Common New Zealand INZ PDF Forms

*(Always verify live form version & applicability on `https://www.immigration.govt.nz/forms-and-guides` during Stage 2 — never rely on outdated PDF copies!)*

| Form Code | Official Purpose | Typical Use Case |
|---|---|---|
| **`INZ 1025`** | Sponsorship Form for Temporary Entry | NZ citizen/resident host sponsoring visitor accommodation, maintenance, and/or repatriation |
| **`INZ 1027`** | Supplementary Information Form for Chinese Visitors, Students and Workers | Frequently required for Mainland China (PRC) citizens — verify live applicability in Stage 2 |
| **`INZ 1146`** | Form for Partners Supporting Partnership-Based Temporary Entry Applications | NZ partner supporting Partner Visitor/Work Visa |
| **`INZ 1200`** | Employer Supplementary Form | Employer-supported work visa applications where applicable |
| **`INZ 1224`** | Visitor Visa Declaration Form | Required when applying online on behalf of another person (e.g., non-dependent adult children) |
| **`INZ 1017`** | Visitor Visa Application (Paper) | Only when paper submission is used (most applicants apply online via `apply.immigration.govt.nz`) |
| **`INZ 1096` / `INZ 1007`** | Chest X-ray / General Medical Certificates | Typically submitted electronically via eMedical panel physician; paper only where instructed |

---

## 3. Mandatory Two-Track INZ PDF Form Filling Protocol (Adapted from Anthropic `FORMS.md`)

**CRITICAL**: Complete these steps in exact order. Every field value MUST come verbatim from user-confirmed facts (Truthfulness Protocol — never guess dates, military/employment history, passport details, or declarations!).

### Step 0 — Check Whether the INZ Form Has Fillable AcroForm Fields
```bash
python scripts/pdf_toolkit.py check-fillable path/to/INZ1027.pdf
```

### Track A — Fillable PDF (AcroForm Fields Present)
1. **Extract exact field schema**:
   ```bash
   python scripts/pdf_toolkit.py extract-fields path/to/INZ1027.pdf field_info.json
   ```
   Outputs `field_id`, 1-based `page`, PDF `rect`, `type` (`text`, `checkbox`, `radio_group`, `choice`), plus exact allowed values (`checked_value`, `radio_options`, `choice_options`).
2. **Render PDF pages to PNG** (via DSH `office_render` or `pdftoppm`/`pypdfium2`) and inspect each page with `read_image` so you map every `field_id` to its exact visual label on the form.
3. **Build `field_values.json`** strictly from user-confirmed facts:
   ```json
   [
     {"field_id": "FamilyName", "description": "Applicant surname (MRZ)", "page": 1, "value": "ZHANG"},
     {"field_id": "GenderMale", "description": "Sex checkbox", "page": 1, "value": "/Yes"}
   ]
   ```
   - Never fill signature fields or declaration checkboxes requiring personal attestation unless the user explicitly confirmed each declaration; leave wet-signature lines blank for the user to sign.
4. **Fill & validate**:
   ```bash
   python scripts/pdf_toolkit.py fill-fillable path/to/INZ1027.pdf field_values.json 04-drafts/INZ1027_filled.pdf
   ```
5. **Visual QA (mandatory)**: Render every filled page to PNG (`office_render`) and inspect with `read_image` to confirm every checkbox, radio button, and text string sits cleanly inside its box with zero clipping or garbled encoding.

### Track B — Non-Fillable / Flat PDF (No AcroForm Fields)
1. **Extract structure coordinates first**:
   ```bash
   python scripts/pdf_toolkit.py extract-structure path/to/form.pdf form_structure.json
   ```
   - If meaningful text labels & line coordinates exist → use **Structure-Based PDF Coordinates** (`pdf_width`, `pdf_height`).
   - If the PDF is scanned/image-only (no text labels) → render to PNG (`office_render`), visually locate fields, crop zoomed regions with Pillow to measure exact entry pixel coordinates (`image_width`, `image_height`), and convert back to full-image coordinates.
2. **Create `fields.json`** specifying each field's `page_number`, `label_bounding_box`, `entry_bounding_box`, and `entry_text` (`text`, `font_size`).
3. **Validate bounding boxes BEFORE filling** (catches overlapping text and boxes too small for `font_size`):
   ```bash
   python scripts/pdf_toolkit.py check-boxes fields.json
   ```
   Fix every reported overlap or height error before proceeding.
4. **Stamp annotations onto the PDF**:
   ```bash
   python scripts/pdf_toolkit.py fill-annotations path/to/form.pdf fields.json 04-drafts/form_filled.pdf
   ```
5. **Visual QA (mandatory)**: Render every page to PNG and inspect via `read_image`. If any text drifts off its line or box, adjust coordinates and re-verify until crisp.

---

## 4. Packaging Scans & Translations for Immigration Online (`05-upload-ready-pdf/`)

### Best Practices for INZ Online Uploads
- **Check live per-file MB limit in Stage 2** (commonly 10 MB per uploaded file on Immigration Online — always verify live!).
- **Pair original + certified English translation in the same PDF**: Immigration officers review faster when Page 1 is the certified English translation (or original followed immediately by certified translation) in one clean, upright PDF.
- **Fix rotated phone photos before merging**:
  ```bash
  # Convert multiple JPG/PNG scans into one clean A4 PDF, auto-orienting EXIF & capping JPEG quality to keep size small:
  python scripts/pdf_toolkit.py images-to-pdf scan1.jpg scan2.jpg --output 05-upload-ready-pdf/03_Employment_and_Translation.pdf --max-mb 8 --dpi 150
  ```
- **Never use Unicode subscript/superscript characters** (`₀₁₂₃`, `⁰¹²³`) when generating PDFs via ReportLab — built-in PDF fonts render them as black boxes; use ReportLab XML `<sub>`/`<super>` tags instead.
- **Never silently decrypt or alter original bank statements**: If a bank PDF is password-protected, Immigration Online often rejects encrypted PDFs — ask the user for the open password, save an unencrypted copy in `05-upload-ready-pdf/` while leaving the original untouched in `01-required/`, and do not log or persist the password.
- **OCR on scanned PDFs**: When a bank statement or Chinese certificate is image-only and needs auditing, render pages via `office_render` and inspect directly with `read_image` (or run `pytesseract` when installed).
