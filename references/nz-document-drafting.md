# Stage 4b — Fact-First NZ Document Drafting Protocol

## Master Rule

**100% of factual details must come from explicit user input or verified user-supplied documents.** Never invent dates, attractions, employer descriptions, incomes, relationships, or guarantee amounts. Every missing fact uses `【NEEDS USER INPUT: xxx】`.

---

## Standard Drafting Loop (Run Independently Per Document)

1. Identify which document the user wants to draft (or suggest the highest-priority draft from Stage 4).
2. Collect required facts in focused rounds (**3–4 questions per round** via `ask_user_question`). Never dump 20 questions at once.
3. If any required fact is missing or fuzzy (e.g., "relative" instead of exact blood/in-law relation, or "around 10 days" instead of exact dates), ask again — never fill in plausibly.
4. Generate **v1 Markdown draft** in `04-drafts/<doc-name>-draft-v1.md` (English is standard for Immigration New Zealand; keep bilingual only when drafting a Chinese-employer template that will be sealed and translated).
5. Always remind the user after each draft:
   - Review every sentence and number word-for-word.
   - Flag any factual inaccuracy so we revise to `v2`.
   - Every `【NEEDS USER INPUT: xxx】` marker MUST be cleared before exporting final DOCX/PDF, printing, or signing.
   - **The applicant / inviter / employer signs the final document themselves** — this Skill never signs on anyone's behalf.
6. Once the user approves the clean draft (zero placeholders), generate the formal A4 `.docx` via `scripts/build_nz_letter_docx.py --final`, convert to PDF (via DSH `office_convert` or LibreOffice), and visually inspect the rendered PNG pages (`office_render` + `read_image`) before placing the signed PDF into `05-upload-ready-pdf/`.

---

## Required Facts & NZ-Specific Templates

### 1. Cover Letter / Bona Fide & Return-Ties Statement (`cover-letter`)

**Addressed to**: `Immigration Officer, Immigration New Zealand`

**Required facts**:
- Applicant full name (matching passport MRZ), passport number (or last 4 for draft until final fill), date of birth, current residential address, phone, email
- Exact NZ visa category/stream being applied for + intended arrival & departure dates
- Current occupation / employer / tenure / exact salary (or student/retired/business owner facts verbatim)
- Exact purpose of visit (user's wording — no embellishment)
- Funding source & exact liquid funds available (matching bank statements; reference `Budget_and_Funds` sheet if included)
- Concrete home-country ties (spouse/children, parents, employer leave approval & return-to-work date, property/business commitments)
- Honest, factual explanation of any potential risk point (e.g., blank passport, freelance work, recent job change, prior visa refusal — **never defensive, never omitted**)
- Prior visa/overstay compliance statement (ONLY include "no prior visa refusals or overstays in any country" if explicitly confirmed true by the user)

**Structure**:
```markdown
[Applicant Full Name]
[Applicant Residential Address]
[Phone] | [Email]
[Date: DD Month YYYY]

To: Immigration Officer
Immigration New Zealand

Subject: Supporting Cover Letter — [NZ Visa Category] Application
Applicant: [Full Name as in Passport] | Passport No.: [Number] | DOB: [DD Month YYYY]

Dear Immigration Officer,

I am writing to provide a concise overview of my background, travel purpose, funding, and ties to my home country in support of my application for a New Zealand [Visa Category].

1. Background and Employment
[User-provided facts only]

2. Purpose of Travel and Planned Stay
[User-provided facts only; reference attached Day-by-Day Itinerary if applicable]

3. Financial Capacity and Trip Funding
[Exact user-provided amounts and sources; reference attached bank statements / sponsor INZ 1025]

4. Strong Ties to Home Country (Bona Fide Return Intent)
[Exact user-provided family, employment leave & return date, and asset ties]

[Optional 5. Additional Clarification — factual, calm explanation of any weak point or prior refusal]

[Include ONLY if confirmed true: I confirm that I have never been refused a visa, deported, or overstayed in New Zealand or any other country.]

Thank you for your time and consideration of my application.

Yours faithfully,

___________________________
[Applicant Full Name]
[Date]
```

---

### 2. NZ Invitation / Hosting Letter (`invitation-letter`)

**Use cases**: Visiting NZ citizen/resident family or friends; business visit.
*(Note: If the NZ host is formally guaranteeing accommodation, living costs, or repatriation, check Stage 2 on whether official form **`INZ 1025` (Sponsorship Form for Temporary Entry)** is also required alongside this letter.)*

**Required facts**:
- **Host / Inviter**: full legal name, NZ immigration status (NZ Citizen / Permanent Resident / Resident Visa / Work Visa + expiry), passport or visa number, full NZ street address, phone, email, occupation, employer, annual income (exact figure if sponsoring)
- **Applicant**: full legal name (passport MRZ), DOB, passport number, nationality
- **Exact relationship**: exact blood/in-law/friendship tie + when/how established
- **Visit dates**: exact start date, end date, total days
- **Hosting & financial split**: who pays airfare, accommodation (staying at host's home vs hotel), daily living expenses, travel/medical insurance
- **Attachments list**: host's NZ passport/visa copy, proof of NZ address (rates/utility/tenancy), host employment/bank statements (if funding), `INZ 1025` (if formally sponsoring)

---

### 3. Day-by-Day NZ Travel Itinerary (`travel-itinerary`)

**Required facts**:
- Entry airport & date, exit airport & date
- Per day: Date, City/Region, Accommodation (hotel/host name & address or booking ref if booked), Main Planned Activity (strictly user-provided — **never invent tourist attractions**), Inter-city Transport (flight / rental car / InterCity bus / ferry)
- Sync daily estimates with the `Itinerary_Planner` sheet in `NZ_Visa_Master_Workbook.xlsx`.

**Markdown / DOCX Table Structure**:
```markdown
| Day | Date | City / Region | Accommodation | Planned Activity | Transport |
|---|---|---|---|---|---|
| Day 1 | YYYY-MM-DD | 【NEEDS USER INPUT: arrival city】 | 【NEEDS USER INPUT: hotel/host】 | 【NEEDS USER INPUT: user's plan】 | 【NEEDS USER INPUT: flight/car】 |
```

---

### 4. Source of Funds & Bank Statement Explanation (`source-of-funds`)

**Use cases**: Explaining recent lump-sum deposits (bonus, maturing term deposit, property sale, parental gift, stock sale, freelance client invoices) so INZ does not mistake them for artificial "statement padding".

**Required facts**:
- Bank name, account holder name, account last 4 digits, statement period
- Exact date, amount, and currency of each unusual/large inflow
- Exact origin of each inflow + documentary proof attached (e.g., tax slip, bonus payroll, matured deposit receipt, sales contract, parent's bank transfer + parent's income proof)
- Total available liquid funds (must tie out **to the cent** with bank statements and `Budget_and_Funds` sheet)

---

### 5. Relationship / Partnership Statement (`relationship-statement`)

**Use cases**: Visiting partner/distant family, or Partnership-based NZ visas (`INZ 1146` companion statement).

**Required facts**:
- How, when, and where the parties first met
- Chronological milestones (dating, living together dates & shared addresses, travel together, engagement/marriage)
- Financial & household sharing (joint lease, joint bank account, shared bills — for Partnership visas)
- Ongoing communication & social recognition evidence (photos with dates/locations, family/friend supporting letters)

---

### 6. Employer Leave & Employment Verification Draft (`employment-letter`)

**Use case**: Drafted for the user's HR to print on **company letterhead**, stamp with official company seal, and sign (plus certified English translation if issued in Chinese).

**Required facts**:
- Company full legal name (English + local), address, phone, business registration/unified credit code
- Employee full name, ID/passport number, job title, department, start date, exact pre-tax monthly/annual salary
- Exact approved leave dates (matching NZ trip dates) + explicit confirmation that the employee's position is held open and they are expected to resume work on `[return date]`
- Signatory HR/manager full name, title, direct phone/email

---

## Pre-Finalization Checklist (Mandatory Before `--final` DOCX Export)

- [ ] Every fact verified against explicit user answers or uploaded source documents?
- [ ] Dates across Cover Letter, Itinerary, Employment Leave Letter, Bookings, and `NZ_Visa_Master_Workbook.xlsx` match 100%?
- [ ] Monetary amounts match bank statements verbatim (no rounding/inflation)?
- [ ] `scripts/build_nz_letter_docx.py --final` passes with **0** `【NEEDS USER INPUT:` occurrences?
- [ ] Rendered PDF/PNG visually verified via `read_image` (clean A4 margins, no clipped tables, clean signature block)?
