# Stage 3 (NZ Risk & Bona Fide Assessment) & Stage 4 (Materials, Workspace & Workbook)

---

## Stage 3 — NZ Risk & Bona Fide Assessment

### Goal
Assess the specific applicant against Immigration New Zealand's **Bona Fide Applicant**, **Funds**, **Health**, and **Character** criteria. Output a clear risk tier, concrete reinforcement plan, total cost/time estimate, and a **DIY vs Licensed NZ Immigration Adviser (`iaa.govt.nz`) / NZ Lawyer** recommendation.

### Collect Applicant Profile Across 5 Dimensions (via `ask_user_question`)

1. **Dimension A — Financial Standing & Source of Funds**
   - Monthly/annual income (exact figures, no rounding)
   - Employment type & tenure (public sector / MNC / private company / business owner / freelance / student / retired)
   - Liquid savings & 6-month bank statement health (any recent large lump-sum deposits or transfers?)
   - Major assets (property, vehicles, investments) or NZ sponsor (`INZ 1025`)
2. **Dimension B — Travel & Immigration Compliance History**
   - Prior visas held (especially NZ, Australia, US, UK, Canada, Schengen, Japan) and on-time departures
   - Any prior visa refusal, cancellation, or overstay in **any country**
3. **Dimension C — Ties to Home Country (INZ Bona Fide Test)**
   - Marital status, spouse/children staying home or travelling together, parents/dependants in home country
   - Stable employment with approved leave / ongoing studies / business ownership
   - Property or long-term lease commitments at home
4. **Dimension D — Trip / Application Coherence**
   - Clarity of purpose, realistic stay length vs approved leave & budget
   - Completeness of NZ inviter/sponsor, school Offer of Place, or Accredited Employer Job Check details
5. **Dimension E — Hard Risk Flags (Any Hit = ⚠ Escalation Check)**
   - Prior visa refusal or overstay in NZ or any third country
   - Prior misrepresentation / false document finding
   - Criminal convictions, charges, or character disclosures
   - Significant medical history or TB-risk stay exceeding INZ medical/X-ray thresholds
   - Complex partnership evidence gaps (e.g., living-together timeline gaps for Partnership visas)

### Coarse-Grained Risk Tier (Do Not Invent Fake Percentage Odds)

| Tier | Meaning | Recommended Path |
|---|---|---|
| 🟢 **Low Difficulty** | Dimensions A/B/C medium or stronger; Dimension E clean; straightforward Visitor/Student/NZeTA case | DIY fully viable |
| 🟡 **Medium Difficulty** | One or two weaker areas (e.g., blank passport, freelance/recent job change, recent lump-sum deposit, long stay) that can be addressed transparently with strong evidence & cover letter | DIY viable with targeted reinforcement |
| 🔴 **High Difficulty** | Multiple weak dimensions OR any serious Dimension E flag (prior refusal/overstay, character/criminal history, medical waiver, complex AEWV/Partnership/Residence case) | Recommend a **Licensed NZ Immigration Adviser** (verify licence at `https://www.iaa.govt.nz/`) or **NZ Immigration Lawyer** |

### Assessment Output Structure
- **Risk Tier**: 🟢 / 🟡 / 🔴
- **Specific Risk Factors**: numbered, grounded strictly in user-stated facts
- **Targeted Reinforcement Actions**: e.g., source-of-funds letter for lump-sum inflow, stronger leave approval letter, sponsor `INZ 1025` + NZ bank/employment proof, structured day-by-day itinerary
- **Budget & Timeline Estimate**: official INZ fee + IVL (cited from Stage 2) + certified English translation estimate + medical/chest X-ray (only if triggered) + processing time buffer
- **Decision Prompt**:
  1. Do these risk points accurately reflect your situation?
  2. Are you proceeding DIY, or consulting a licensed NZ immigration adviser (`iaa.govt.nz`)?
  3. If DIY, ready to generate your case folder, checklist, and Excel Master Workbook (Stage 4)?

*(If the user chooses a licensed adviser/lawyer, give practical selection tips — verify IAA licence number on `iaa.govt.nz`, written agreement, transparent fee schedule — and end the Skill workflow cleanly.)*

---

## Stage 4 — Materials Checklist, Case Workspace & Master Workbook

### Goal
Turn the Stage 2 official INZ requirements + Stage 3 reinforcement plan into:
1. A three-tier checklist (**🔴 Required**, **🟡 Highly Recommended**, **🟢 Optional**)
2. A clean workspace directory under `applications/NZ-{VisaType}-{YYYYMMDD}/`
3. A human-readable `README.md` tracker
4. A dynamic, formula-driven **`NZ_Visa_Master_Workbook.xlsx`** (Checklist + Budget/Funds + Itinerary)

### Three-Tier Classification & Acquisition Tags

| Tag | Meaning |
|---|---|
| `[original]` | Applicant already holds it; scan in color or export original digital copy |
| `[third-party-issued]` | Issued by bank, employer, university, police, or panel physician |
| `[certified-translation]` | Non-English document requiring an **INZ-compliant certified English translation** (never self-translated by applicant/family) |
| `[🖋 Skill-drafted]` | Drafted in Stage 4b strictly from user facts (`.md` → A4 `.docx` → `.pdf`), reviewed & signed by user |
| `[INZ-PDF-form]` | Official INZ PDF form (e.g., `INZ 1025`, `INZ 1027`, `INZ 1146`, `INZ 1200`, `INZ 1017`), filled via `references/office-pdf-and-forms-guide.md` |
| `[photo-spec]` | Digital visa photo checked against live INZ specs with `scripts/pdf_toolkit.py check-photo` |

### NZ-Specific Material Skeletons (Always Override with Live Stage 2 Results!)

#### NZ Visitor Visa (General / Tourism)
- 🔴 Valid passport bio page (`[original]`)
- 🔴 Digital visa photo meeting live INZ spec (`[photo-spec]`)
- 🔴 Proof of funds (6-month bank statements / credit limit / deposit certificate) (`[third-party-issued]` + `[certified-translation]` if non-English)
- 🔴 Genuine intent / home-country ties (employment + approved leave letter / business licence / enrolment proof / family ties) (`[third-party-issued]` + `[certified-translation]`)
- 🟡 Cover Letter / Bona Fide & Return-Ties Statement (`[🖋 Skill-drafted]`)
- 🟡 Day-by-Day NZ Travel Itinerary (`[🖋 Skill-drafted]` + `Itinerary_Planner` sheet)
- 🟡 Return flight / onward travel & accommodation plans (`[original]` — check INZ advice on whether refundable/unpaid itinerary is acceptable)
- 🟡 `INZ 1027` Supplementary Information Form (verify live applicability for PRC/relevant citizens in Stage 2) (`[INZ-PDF-form]`)
- 🟢 Prior visas & entry/exit stamps from developed countries (`[original]`)
- 🟢 Source-of-funds explanation letter (if any lump-sum inflows or freelance income) (`[🖋 Skill-drafted]`)
- 🟢 Property deed / vehicle registration / marriage & household register (`[original]` + `[certified-translation]`)

#### NZ Visitor Visa (Visiting Family / Friends / Sponsored)
- All relevant General Visitor items above, plus:
- 🔴 Invitation / Hosting Letter from NZ host (`[🖋 Skill-drafted]` or host-provided)
- 🔴 Host's NZ status proof (NZ passport / residence visa / citizenship certificate) (`[original]`)
- 🟡 `INZ 1025` Sponsorship Form for Temporary Entry (if host is formally sponsoring maintenance/accommodation/repatriation) + sponsor's NZ bank/employment proof (`[INZ-PDF-form]` + `[third-party-issued]`)
- 🟡 Relationship evidence (birth/marriage certificate with certified translation, photos, communication history) (`[original]` + `[certified-translation]`)

#### NZ Student Visa / AEWV Work Visa / Partnership Visa
- Build strictly from the live Stage 2 `immigration.govt.nz` checklist (e.g., Offer of Place + tuition receipt + living funds / FTS for Student; Job Check token + employment agreement + NZQA/qualifications/work experience for AEWV; living-together evidence + `INZ 1146` Form for Partners + relationship statement for Partnership; eMedical / Chest X-ray & Police Certificates when triggered by duration/nationality).

### Workspace Folder Structure

Created automatically by `scripts/init_nz_visa_case.py`:

```text
applications/NZ-{VisaType}-{YYYYMMDD}/
├── README.md                          # Live checklist & stage tracker
├── NZ_Visa_Master_Workbook.xlsx       # 3-sheet formula-driven Excel tracker (Checklist, Budget_and_Funds, Itinerary_Planner)
├── 01-required/                       # 🔴 Required raw originals & certified translations
│   ├── 01-passport/
│   ├── 02-visa-photo/
│   ├── 03-funds-or-sponsorship/
│   └── 04-employment-and-ties/
├── 02-recommended/                    # 🟡 Recommended supporting files
│   ├── 01-cover-letter/
│   ├── 02-itinerary-and-bookings/
│   ├── 03-invitation-or-sponsor/
│   └── 04-inz-forms/
├── 03-optional/                       # 🟢 Optional strengthening evidence
│   ├── 01-travel-history/
│   ├── 02-assets/
│   └── 03-source-of-funds/
├── 04-drafts/                         # Working .md & .docx drafts (strict placeholder gate)
├── 05-upload-ready-pdf/               # Final merged, oriented, size-checked PDFs for Immigration Online
├── research/
│   ├── research-summary.md            # Stage 2 cited official brief
│   └── snapshots/                     # Optional fetched official text snapshots
└── submission/
    ├── screenshots/                   # Stage 6 per-page verification screenshots
    └── submission-log.md              # Reference number, timestamp, fee paid
```

### One-Command Initialization

Using the bundled DSH Python (from `load_workspace_dependencies`) or system Python:

```bash
python scripts/init_nz_visa_case.py \
  --visa-type Visitor-General \
  --visa-subclass "Visitor Visa (General / Tourism)" \
  --applicant "ZHANG SAN" \
  --passport-last4 5678 \
  --nationality "China (PRC)" \
  --residence "China" \
  --out-root applications
```

After generating `NZ_Visa_Master_Workbook.xlsx`, customize its checklist rows, Stage 2 verified fees/IVL, and user-provided budget/itinerary numbers (following `references/office-xlsx-guide.md`), and recalculate formulas via DSH `office_recalculate` (or LibreOffice) so every cached value is populated with zero errors!
