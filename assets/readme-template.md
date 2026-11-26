# New Zealand Visa Application — {VISA_TYPE}

> Maintained by the `nz-visa` Skill. Statuses update automatically/manually after each Stage 5 compliance audit.
> Synced companion workbook: `NZ_Visa_Master_Workbook.xlsx`

---

## 📋 Application Summary

| Field | Value |
|---|---|
| Destination | New Zealand (Immigration New Zealand / INZ) |
| Visa Category / Stream | {VISA_SUBCLASS} |
| Applicant | {APPLICANT_NAME} (Passport last 4: `{PASSPORT_LAST4}`) |
| Passport Nationality / Residence | {NATIONALITY} / {RESIDENCE_COUNTRY} |
| Intended Arrival / Departure | {ENTRY_DATE} → {EXIT_DATE} ({DURATION}) |
| Entry Type | {ENTRY_TYPE} |
| Application Portal | {APPLY_METHOD} `[source: {PORTAL_URL}, fetched {FETCH_DATE}]` |
| Official Visa Fee + IVL | {FEE_SUMMARY} `[source: {FEE_URL}, fetched {FETCH_DATE}]` |
| Published Processing Time | {PROCESSING_TIME} `[source: {TIME_URL}, fetched {FETCH_DATE}]` |
| Risk / Bona Fide Tier | {RISK_TIER} |
| Case Folder Created | {CREATED_DATE} |
| Current Stage | Stage {N} — {STAGE_NAME} |

---

## 🔴 Required Materials (`01-required/`)

| # | Material | Acquisition Tag | Certified Translation? | Status | Notes |
|---|---|---|---|---|---|
| 1 | Valid Passport (Bio Page + Prior Visas/Stamps) | `[original]` | No (already English/bilingual) | ⬜ not submitted | Check ≥ 3 months beyond intended departure (verify live INZ rule) |
| 2 | Digital Visa Photo (INZ Spec) | `[photo-spec]` | N/A | ⬜ not submitted | Run `pdf_toolkit.py check-photo` before upload |
| 3 | Proof of Funds / Sponsorship (`INZ 1025` if sponsored) | `[third-party-issued]` / `[INZ-PDF-form]` | Yes if non-English | ⬜ not submitted | Verify live NZD threshold in `research/research-summary.md` |
| 4 | Evidence of Genuine Intent / Home-Country Ties | `[third-party-issued]` / `[🖋 Skill-drafted]` | Yes if non-English | ⬜ not submitted | Employment letter, leave approval, family/property ties |

---

## 🟡 Highly Recommended Materials (`02-recommended/`)

| # | Material | Acquisition Tag | Certified Translation? | Status | Notes |
|---|---|---|---|---|---|
| 1 | Cover Letter / Bona Fide Statement | `[🖋 Skill-drafted]` | Draft in English | ⬜ not submitted | Clear all `【NEEDS USER INPUT】` before signing |
| 2 | Day-by-Day NZ Travel Itinerary | `[🖋 Skill-drafted]` | Draft in English | ⬜ not submitted | Keep dates synced with `Itinerary_Planner` sheet |
| 3 | Return Flight / Accommodation Plans | `[original]` | Yes if non-English | ⬜ not submitted | Check INZ guidance before buying non-refundable tickets |
| 4 | Supplementary Form (`INZ 1027` if applicable) | `[INZ-PDF-form]` | English | ⬜ not submitted | Verify applicability in Stage 2 |

---

## 🟢 Optional / Strengthening Materials (`03-optional/`)

| # | Material | Acquisition Tag | Certified Translation? | Status | Notes |
|---|---|---|---|---|---|
| 1 | Prior Travel History (Developed-Country Visas/Stamps) | `[original]` | No | ⬜ not submitted | Merge clearly into a single PDF |
| 2 | Source-of-Funds / Lump-Sum Deposit Explanation | `[🖋 Skill-drafted]` | English + translated evidence | ⬜ not submitted | Strongly advised if recent large deposits appear |
| 3 | Property / Vehicle / Additional Asset Evidence | `[original]` | Yes if non-English | ⬜ not submitted | Strengthens Bona Fide return ties |

---

## 🖋 Drafted Documents & INZ Forms (`04-drafts/` & `05-upload-ready-pdf/`)

| Document / Form | Draft Version | Placeholders Left | Signed / Final PDF | Status |
|---|---|---|---|---|
| Cover Letter (Bona Fide & Return Ties) | v0 | — | No | ⬜ pending |
| Travel Itinerary Statement | v0 | — | No | ⬜ pending |
| Invitation / Hosting Letter (if visiting) | v0 | — | No | ⬜ pending |
| Source of Funds Statement (if needed) | v0 | — | No | ⬜ pending |
| INZ Official PDF Forms (`INZ 1025` / `INZ 1027` / etc.) | v0 | — | No | ⬜ pending |

---

## 📅 Case Timeline

| Date | Milestone |
|---|---|
| {CREATED_DATE} | Case workspace & `NZ_Visa_Master_Workbook.xlsx` initialized |

---

## 🔗 Verified Official INZ Sources (Mandatory Priority First)

> Always fetch & re-verify these four mandatory official INZ pages immediately before clicking Submit:

- `https://www.immigration.govt.nz/` — fetched {FETCH_DATE}
- `https://www.immigration.govt.nz/visas/visitor-visa/` — fetched {FETCH_DATE}
- `https://www.immigration.govt.nz/visas/group-visitor-visa/` — fetched {FETCH_DATE}
- `https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/including-family-in-your-online-application/` — fetched {FETCH_DATE}

---

## Status Legend

| Marker | Meaning |
|---|---|
| `⬜ not submitted` | Not yet collected in the matching folder |
| `✅ collected & compliant` | Verified in Stage 5 (format, clarity, translation, consistency) |
| `⚠️ collected, needs fix` | File present but has issues listed in Notes |
| `❌ non-compliant, redo` | Must be reissued, retranslated, or rescanned |
| `🚫 N/A` | Not applicable to this applicant |

---

## Post-Submission Record (Fill After Stage 6)

- RealMe / Immigration Online Application Reference: —
- Submission Date (NZST/NZDT & Local): —
- Total Paid (Visa Fee + IVL): —
- Official Status Portal: `https://www.immigration.govt.nz/`
