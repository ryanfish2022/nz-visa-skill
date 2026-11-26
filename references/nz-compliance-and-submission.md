# Stage 5 (Compliance Audit & INZ PDF Packaging) & Stage 6 (RealMe / Immigration Online Submission)

---

## Stage 5 — File Sort, Compliance Audit & INZ Upload Packaging

### Goal
Audit every collected document in the case folder against live INZ requirements, flag defects early, package clean upload-ready PDFs in `05-upload-ready-pdf/`, and update both `README.md` and `NZ_Visa_Master_Workbook.xlsx`. Re-entrant until 100% ready for Stage 6.

### Step 1 — Automated Case Scan
Run the bundled audit script first:
```bash
python scripts/audit_case.py applications/NZ-<VisaType>-<YYYYMMDD>
```
This checks:
- Full file inventory across `01-required/`, `02-recommended/`, `03-optional/`, `04-drafts/`, `05-upload-ready-pdf/`
- Any remaining `【NEEDS USER INPUT:` placeholders inside `.md`, `.txt`, or `.docx` files
- File-size warnings against INZ per-file upload limits (default warning threshold 10 MB; override with live Stage 2 INZ limit via `--max-mb`)
- Digital visa photo dimensions, aspect ratio, format, and file size (for files in `01-required/02-visa-photo/`)

### Step 2 — Content & NZ-Specific Compliance Inspection
Inspect every new or modified file with `read` (text/docx/md) or `read_image` (images / rendered PDF pages via `office_render` or `pdf_toolkit.py`):

#### A. Passport (`01-passport/`)
- [ ] Full color scan of bio page (MRZ machine-readable lines sharp, zero glare/cropping)
- [ ] Validity meets live INZ rule (verify Stage 2 — typically ≥ 3 months beyond intended NZ departure date; some transit/home rules require ≥ 6 months)
- [ ] Prior visa pages & entry/exit stamps included clearly if demonstrating travel history

#### B. Digital Visa Photo (`02-visa-photo/`)
- [ ] Run `python scripts/pdf_toolkit.py check-photo <photo.jpg>` and verify against live Stage 2 `immigration.govt.nz` acceptable-photo rules:
  - Format: JPEG (`.jpg` / `.jpeg`), portrait aspect ratio (typically 3:4), pixel dimensions & file size within INZ min/max bounds
  - Plain light-colored (not stark white glare, no shadows/patterns) background, neutral expression, mouth closed, eyes open, no glasses glare, taken within last 6 months

#### C. Proof of Funds & Bank Statements (`03-funds-or-sponsorship/`)
- [ ] Official bank-stamped or digitally verifiable statements covering the full required window (typically 6 months)
- [ ] Closing balance & ongoing cash flow clearly meet or exceed Stage 2 INZ funds requirement (cross-checked in `Budget_and_Funds` sheet)
- [ ] **Lump-sum inflow check**: inspect for sudden large deposits in the last 1–3 months → if found, flag `⚠️` and draft a `Source of Funds` explanation + proof
- [ ] Non-English statements accompanied by a **certified English translation** (verify exact INZ translation rule in Stage 2)

#### D. Certified English Translations (Critical INZ Requirement!)
- [ ] Check every non-English document (hukou, marriage/birth certificate, Chinese employment letter, business licence, property deed, bank statements if Chinese-only) against live Stage 2 `immigration.govt.nz` translation rules:
  - Must be translated by a recognized/certified translation service (official translation company stamp, translator signature, date, contact details, accuracy statement — **never** self-translated by the applicant, spouse, or family member)
  - Translation matches original page-for-page with exact spelling of names/dates/numbers matching passport MRZ

#### E. Employment / Leave / Business Evidence (`04-employment-and-ties/`)
- [ ] Company letterhead, address, phone, official seal, signatory name & contact
- [ ] Exact job title, start date, salary, approved leave dates matching itinerary, explicit return-to-work confirmation
- [ ] Certified English translation attached if not issued in English

#### F. Invitation / Sponsorship / INZ Forms (`02-recommended/`)
- [ ] `INZ 1025` / `INZ 1027` / `INZ 1146` / `INZ 1200`: every required section complete, dates & spelling match passport MRZ, signed & dated by the appropriate party
- [ ] Rendered filled PDF pages visually inspected via `read_image` (zero overlapping text, zero cut-off fields)

#### G. Cross-Document Consistency Check
Verify these match identically across **every** file:
- Full name spelling (Surname / Given Names matching passport MRZ)
- Date of birth & passport number
- Arrival date, departure date, total days
- Leave approval dates vs flight/itinerary dates
- Bank balance & salary figures across statements, employment letter, cover letter, and `Budget_and_Funds` Excel sheet

### Step 3 — Moving Misplaced Files (Confirmation Required)
Never silently move or delete user files. Always ask first:
> "I found `02-recommended/passport.pdf`, which belongs in `01-required/01-passport/`. May I move it there?"

### Step 4 — Assemble INZ Online Upload PDFs (`05-upload-ready-pdf/`)
Immigration Online accepts clean, single PDF bundles per upload slot (subject to live INZ per-file MB limits verified in Stage 2). Use `scripts/pdf_toolkit.py` (see `references/office-pdf-and-forms-guide.md`) to:
1. Convert raw JPG/PNG scans (e.g., passport pages, stamped letters, certificates) to properly oriented A4 PDFs (`images-to-pdf`, auto-fixing EXIF rotation and compressing cleanly).
2. Pair each non-English original **together with its certified English translation** in one logical PDF (e.g., `04_Employment_Letter_Original_and_Translation.pdf`).
3. Keep filenames ASCII, descriptive, and short (no special symbols):
   - `01_Passport_Bio_and_Prior_Visas.pdf`
   - `02_Funds_BankStatements_and_Explanation.pdf`
   - `03_Employment_Leave_and_Ties.pdf`
   - `04_Cover_Letter_and_Itinerary.pdf`
   - `05_Invitation_and_INZ1025_SponsorPack.pdf`
   - `06_INZ1027_Supplementary_Form.pdf`
4. Verify every packaged PDF is under INZ's file-size limit and visually legible by rendering key pages to PNG and inspecting via `read_image`.

### Step 5 — Update Status Trackers
Update both `README.md` and `NZ_Visa_Master_Workbook.xlsx` (`Checklist_Tracker` sheet) using standard markers (`⬜`, `✅`, `⚠️`, `❌`, `🚫`), recalculate Excel formulas, and present a crisp progress report + prioritized next steps.

---

## Stage 6 — RealMe / Immigration Online Submission Walkthrough

### Goal
Guide the user step-by-step through the live INZ online portal (`RealMe` → `Enhanced Immigration Online` / `Immigration Online`), verifying every critical screen before final submission.

### First: Choose Submission Mode (via `ask_user_question`)
- **Mode A — Manual Guidance + Screenshot Verification (Default / Recommended)**
  - Best for `RealMe` 2FA login, payment security, and full user control.
- **Mode B — Browser / Chrome MCP Semi-Automated Assistance**
  - Only when a browser automation MCP tool is connected AND user explicitly opts in.
  - **Mandatory pauses**: NEVER type passwords, 2FA codes, passport numbers, DOB, ID numbers, bank/card details, or check character/refusal declarations automatically. Pause and let the user enter/confirm every sensitive field manually.

### Typical Immigration Online Flow (Re-verify live screens from Stage 2!)
1. **RealMe login / account creation** (user handles password & 2FA privately)
2. **Start new application & select exact NZ visa type**
3. **Applicant Identity & Passport details** *(Mandatory Screenshot)*
4. **Contact details & Immigration Adviser disclosure** (select "No" if DIY without a licensed adviser)
5. **Travel dates, purpose & NZ address / host details** *(Mandatory Screenshot)*
6. **Employment, education & home-country ties**
7. **Funds / Sponsorship details** *(Mandatory Screenshot)*
8. **Health declarations** (medical/TB travel history — user confirms) *(Mandatory Screenshot)*
9. **Character & prior visa refusal/overstay declarations** (user selects manually — **zero omission**) *(Mandatory Screenshot)*
10. **Upload supporting documents** (upload files from `05-upload-ready-pdf/` + verified digital photo) *(Mandatory Screenshot)*
11. **Final Summary / Review Page** *(Mandatory End-to-End Verification Table)*
12. **Payment (Visa Fee + IVL)** — pure user manual operation; Skill stops all automation and never reads/stores card data.

### Mandatory Final Pre-Submission Consistency Table (Before Clicking Submit!)

Before allowing the user to click Submit, inspect the full Review page screenshot(s) and output:

| Field | Immigration Online Value | Verified Source Document | Match? |
|---|---|---|---|
| Surname & Given Names | ... | Passport MRZ | ✅ / ❌ |
| Passport Number & Expiry | ... | Passport Bio Page | ✅ / ❌ |
| Date of Birth | ... | Passport Bio Page | ✅ / ❌ |
| Intended Arrival / Departure | ... | Itinerary & Leave Letter | ✅ / ❌ |
| Funds / Sponsor Details | ... | Bank Statements / `INZ 1025` | ✅ / ❌ |
| Refusal / Health / Character Answers | ... | User Confirmed Facts | ✅ / ❌ |
| Uploaded Files List | ... | `05-upload-ready-pdf/` | ✅ / ❌ |
| Payable Fee + IVL | ... | Stage 2 Official Citation | ✅ / ❌ |

- If **any** row is ❌ → STOP; guide the user back to fix and send a fresh screenshot.
- If **all** rows are ✅ → explicitly tell the user:
  > "All fields match your verified source documents. Certain identity fields cannot be edited after submission. Please give the screen one final look yourself, then **you** click Submit and complete payment."

### Universal Hard Stop
**This Skill NEVER clicks Submit, Pay, or Confirm on the user's behalf.**

### Post-Submission Wrap-Up
1. Ask the user to save the submission confirmation screen (reference number, excluding card digits) to `submission/confirmation-YYYYMMDD.png`.
2. Record application reference number, submission date, and fee paid in `submission/submission-log.md` and `README.md`.
3. Remind the user of the published INZ processing timeframe (Stage 2 citation), how to watch their `RealMe` / email inbox for **RFI (Request for Further Information)** or **PPI (Potentially Prejudicial Information)** letters, and note that post-submission status tracking ends the Skill workflow.
