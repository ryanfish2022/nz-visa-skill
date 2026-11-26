# Stage 1 (NZ Visa Intake) & Stage 2 (Live INZ Research)

---

## Stage 1 — NZ Visa Intake

### Goal
Lock down the exact Immigration New Zealand (INZ) visa category and stream in **one concise Q&A batch** before doing any policy lookup or checklist generation.

### Core Intake Questions (ask 3–5 in one batch via `ask_user_question`)

1. **Passport nationality & current country of residence**
   - Passport held (e.g., Mainland China PRC, Hong Kong SAR, Taiwan, Macau, Malaysia, Singapore, UK, US, etc.) — critical because:
     - Visa-waiver nationalities may only need an **NZeTA** instead of a Visitor Visa.
     - Mainland China passport holders have specific INZ forms/rules (e.g., check live applicability of `INZ 1027` Supplementary Information Form, 5-year multiple-entry Visitor Visa eligibility, China VAC/online channels, and TB chest X-ray thresholds).
   - Country where the applicant is currently living & applying from (affects VAC, medical panel physicians, and local ties assessment).
2. **Primary purpose in New Zealand**
   - Sightseeing / Tourism (`Visitor Visa – General`)
   - Visiting NZ citizen/resident family or friends (`Visitor Visa – Visiting family/friends` or `Parent and Grandparent Visitor Visa`)
   - Business meetings / conferences / negotiations without NZ employment (`Business Visitor Visa`)
   - Studying (`Fee Paying Student Visa` / short course ≤ 3 months on Visitor Visa)
   - Working (`Accredited Employer Work Visa (AEWV)`, `Working Holiday Visa (WHV)`, `Post Study Work Visa`, `Specific Purpose Work Visa`)
   - Joining a partner (`Partner of a New Zealander Visitor/Work/Resident Visa`, `Partner of a Worker/Student`)
   - Transit (`Transit Visa` / `NZeTA Transit`)
   - Residence (`Skilled Migrant Category`, `Straight to Residence`, `Work to Residence`, `Parent Resident`)
3. **Intended arrival date, stay length & entry type**
   - Single vs multiple entry, longest planned stay, total days/months.
   - Note: stay duration (> 6 months or > 12 months) directly triggers INZ **Chest X-ray** and **General Medical Certificate** / **Police Certificate** rules (verify live in Stage 2).
4. **Prior NZ & global visa / refusal / compliance history**
   - First time applying for NZ or previously held an NZ visa?
   - Any visa refusal, cancellation, deportation, or overstay in **any country** (not just NZ)?
5. **Conditional follow-ups (only ask if triggered)**
   - Travelling with spouse or dependent children? (Can sometimes be included on one Visitor Visa application — verify live INZ family inclusion rules.)
   - Any NZ sponsor/inviter (`INZ 1025`) or NZ accredited employer (Job Check token)?
   - Applicant age (minors < 18 need parental consent/custody docs; elderly applicants may face health/medical checks).

### Stage 1 Confirmation Format (Required Before Stage 2)

```markdown
Based on your answers, here is your target NZ visa profile:

- **Destination**: New Zealand (Immigration New Zealand / INZ)
- **Target Pathway**: Visitor Visa (General / Tourism) *(or exact stream)*
- **Trip Scope**: Single / Multiple entry, {X} days (planned {YYYY-MM-DD} to {YYYY-MM-DD})
- **Applicant**: {Passport nationality}, residing in {Country}, {first-time / repeat NZ applicant}, {no / disclosed prior refusal history}
- **Travelling Party / Sponsor**: {Solo / With spouse & child / Invited by NZ citizen/PR}

Please confirm this profile is accurate. Once confirmed, I will fetch the live rules, fees, IVL, and processing times from `immigration.govt.nz`.
```

**Do NOT quote fees, processing times, or checklists yet.** Wait for confirmation → Stage 2.

---

## Stage 2 — Live Official INZ Policy Research

### Goal
Produce a fully cited **NZ Visa Research Brief** grounded 100% in official `immigration.govt.nz` pages fetched in the current session.

### Mandatory Priority Official Sources (Fetch FIRST via `web_fetch`)

Before consulting any secondary source or giving any policy, fee, stay-length, group, or family-inclusion guidance, **always `web_fetch` these four canonical official INZ URLs first**:

1. **`https://www.immigration.govt.nz/`** — Official INZ homepage & latest policy announcements (`/about-us/news-centre/`)
2. **`https://www.immigration.govt.nz/visas/visitor-visa/`** — Official Visitor Visa rules, fees, processing time, remote-work / study conditions, and stay limits
3. **`https://www.immigration.govt.nz/visas/group-visitor-visa/`** — Official Group Visitor Visa rules (≤ 1 month group travel, per-member fee rule vs single family Visitor Visa)
4. **`https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/including-family-in-your-online-application/`** — Official rules for including partner & dependent children in one online application, fee differences (general Visitor Visa vs Group Visitor Visa), and non-dependent children requiring their own application / `INZ 1224` declaration

> Always strip tracking query parameters (such as `?utm_source=...`) and cite the clean canonical `https://www.immigration.govt.nz/...` URL with today's `fetched YYYY-MM-DD` date.

### The 6 Pillars to Verify

| Pillar | What to Extract Verbatim | Primary Source |
|---|---|---|
| **1. Official Policy & Eligibility** | Exact stream eligibility, Bona Fide criteria, work/study conditions, family inclusion rules, minimum funds (e.g., NZD/month with vs without prepaid accommodation) | `immigration.govt.nz` visa page |
| **2. Last-12-Month Policy Updates** | Fee/IVL revisions, portal changes (e.g., migration to Enhanced Immigration Online), translation rule updates, AEWV/Student/Visitor rule updates | `immigration.govt.nz/about-us/media-centre` & `news` |
| **3. Application Channel & Portal** | Enhanced Immigration Online vs Immigration Online (`RealMe`), paper option, VFS Global VAC (if biometrics/passport handling needed) | `immigration.govt.nz` "How to apply" |
| **4. Official Fees + IVL** | Visa application fee (NZD) + **IVL** (International Visitor Conservation and Tourism Levy) + VAC fee (if any) + accepted payment methods | `immigration.govt.nz` Fees Finder |
| **5. Processing Times** | Current published timeframe (median / 80% / typical days or weeks) | `immigration.govt.nz` Processing Times |
| **6. Health, Character, Translations & Refusal Risks** | Chest X-ray / General Medical thresholds, Police Certificate rules, Certified English Translation rules, digital photo specs, PDF upload limits, common INZ refusal grounds | `immigration.govt.nz` Health / Character / Translations / Photos pages |

### Search Query Templates + Direct Official Anchor URLs

When `web_search` is available, run targeted queries:
- `"<visa name>" site:immigration.govt.nz`
- `site:immigration.govt.nz fees "<visa name>"`
- `site:immigration.govt.nz processing times "<visa name>"`
- `site:immigration.govt.nz "certified translation" OR "translating supporting documents"`
- `site:immigration.govt.nz "acceptable photos" visa`
- `site:immigration.govt.nz news 2025 OR 2026 "<visa name>"`

**Verified Official INZ Secondary Anchor URLs** (follow after fetching the 4 Mandatory Priority URLs above, based on the applicant's exact visa stream):
- Online Application Portal: `https://apply.immigration.govt.nz/`
- Latest INZ Policy Announcements: `https://www.immigration.govt.nz/about-us/news-centre/`
- NZeTA: `https://www.immigration.govt.nz/visas/new-zealand-electronic-travel-authority-nzeta/`
- Business Visitor Visa: `https://www.immigration.govt.nz/visas/business-visitor-visa/`
- Transit Visa: `https://www.immigration.govt.nz/visas/transit-visa/`
- Visa & NZeTA Acceptable Photos: `https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/uploading-documents-and-photos/visa-and-nzeta-photos/`
- File Formats for Uploading Documents & Photos: `https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/uploading-documents-and-photos/file-formats-for-uploading-documents-and-photos/`
- Bringing Family to New Zealand: `https://www.immigration.govt.nz/process-to-apply/once-you-have-a-visa/bringing-family-to-new-zealand/`
- Visitor Visa Declaration Form (`INZ 1224`, applying on behalf): `https://www.immigration.govt.nz/assets/inz/documents/forms-and-guides/Visitor-Visa-Declaration-Form-INZ-1224.pdf`
- Licensed Advisers Register (IAA): `https://www.iaa.govt.nz/`

*(Note: For Student, AEWV Work, Partner, or Residence visas, follow the official `/visas/` navigation from `https://www.immigration.govt.nz/` so you always cite the live canonical URL.)*

### Research Summary Template (Save to `research/research-summary.md`)

```markdown
# NZ Visa Research Brief — {Visa Category / Stream}

## 1. Snapshot
- **Visa**: {Official INZ Visa Name} `[source: <url>, fetched YYYY-MM-DD]`
- **Application Portal**: {Enhanced Immigration Online / Immigration Online (RealMe) / Paper} `[source: <url>, fetched YYYY-MM-DD]`
- **Visa Fee**: {NZD exact figure} `[source: <url>, fetched YYYY-MM-DD]`
- **IVL (Tourism Levy)**: {NZD exact figure / exempt} `[source: <url>, fetched YYYY-MM-DD]`
- **Published Processing Time**: {exact INZ wording} `[source: <url>, fetched YYYY-MM-DD]`
- **Medical / Chest X-Ray**: {exact rule for stay length & TB list} `[source: <url>, fetched YYYY-MM-DD]`
- **Police Certificate**: {exact rule} `[source: <url>, fetched YYYY-MM-DD]`

## 2. Eligibility & Bona Fide Criteria
- {Verbatim or faithfully summarized criteria with citations}

## 3. Official Documentary, Translation & Upload Rules
- **Core documents**: ... `[source: <url>, fetched YYYY-MM-DD]`
- **English translation rule**: ... `[source: <url>, fetched YYYY-MM-DD]`
- **Digital photo spec**: ... `[source: <url>, fetched YYYY-MM-DD]`
- **Online PDF upload format / size limit**: ... `[source: <url>, fetched YYYY-MM-DD]`

## 4. Recent INZ Policy Updates (Last 12 Months)
- {YYYY-MM-DD}: ... `[source: <url>, fetched YYYY-MM-DD]`

## 5. Common NZ Refusal Drivers (Bona Fide / Funds / Character)
1. **Bona Fide Applicant concerns** — weak home-country ties (employment, family, assets) relative to proposed stay
2. **Funds / unexplained lump-sum inflows** — bank balance lacks 3–6 month continuity or clear lawful source
3. **Undisclosed prior refusals / inconsistent answers** — failing to declare any country's refusal or contradicting prior applications
4. **Missing certified English translations** — submitting untranslated or self-translated non-English evidence
5. **Unconvincing itinerary or incomplete sponsor documents (`INZ 1025`)**

## 6. ⚠ Unverified / Requires Direct INZ Confirmation
- {List any gray zones or pages that failed to fetch, with explicit next step}

---
*Fetched on YYYY-MM-DD. INZ policy, fees, and processing times change without notice; re-verify immediately prior to submission.*
```

### Stage 2 Exit Gate
Ask the user to confirm they have reviewed the brief and have no open policy questions → proceed to **Stage 3**.
