# Truthfulness Protocol (New Zealand Visa Edition)

Under New Zealand's Immigration Act 2009 (Character / Provision of False or Misleading Information — e.g. INZ character & bona fide rules), **any false, misleading, or withheld information can cause refusal, visa cancellation, or a long-term character/misrepresentation bar**. This protocol overrides training memory in every stage.

---

## 1. Policy Claims Must Be Verified at Runtime

### What counts as a policy claim
- NZ visa category / stream name and eligibility criteria (including NZeTA vs Visitor Visa)
- Application portal (`Enhanced Immigration Online`, `Immigration Online`, `RealMe`, paper, VFS Global VAC)
- Official visa fee, **IVL (International Visitor Conservation and Tourism Levy)**, and VAC service fee
- Official processing time (median / 80th percentile / INZ published range)
- Required supporting documents & specific INZ form numbers (`INZ 1025`, `INZ 1027`, `INZ 1146`, `INZ 1200`, `INZ 1017`, etc.)
- Minimum funds thresholds (e.g., per month NZD requirement, sponsor threshold, tuition/living funds for Student Visas)
- Health requirements (General Medical Certificate, Chest X-ray TB thresholds & panel physician rules) and Character requirements (police certificates)
- Certified English translation rules, photo specifications, and online PDF file-size limits

### Runtime verification rule
- Always use `web_fetch` (and `web_search` when available) during the current session to inspect live official pages.
- **Never quote fees, IVL amounts, processing times, or document rules from memory** — INZ regularly adjusts fees, IVL, portal migrations, and documentary requirements.

### New Zealand Official Source Whitelist (Priority Order)
0. **Tier 0 — Mandatory First-Priority Official INZ Pages (ALWAYS `web_fetch` first in every NZ visa session)**
   - `https://www.immigration.govt.nz/` — Official INZ hub & latest announcements (`/about-us/news-centre/`)
   - `https://www.immigration.govt.nz/visas/visitor-visa/` — Official Visitor Visa eligibility, fees, stay length & processing time
   - `https://www.immigration.govt.nz/visas/group-visitor-visa/` — Official Group Visitor Visa rules & fee structure vs individual/family Visitor Visa
   - `https://www.immigration.govt.nz/process-to-apply/applying-for-a-visa/applying-online/including-family-in-your-online-application/` — Official rules for including partners & dependent children online, fee exemptions vs Group Visitor Visa, and non-dependent children (`INZ 1224`)
1. **Tier 1 — Primary New Zealand Government Authorities**
   - `immigration.govt.nz` & `apply.immigration.govt.nz` (Immigration New Zealand — primary authority for all NZ visas, fees, processing times, forms, translations, photo specs, upload formats, operational manual)
   - `nzeta.immigration.govt.nz` (Official NZeTA portal)
   - `realme.govt.nz` (RealMe identity verification)
   - `iaa.govt.nz` (Immigration Advisers Authority — licensed adviser register & legal advice rules)
   - `nzqa.govt.nz` (NZQA — international qualification assessments for Skilled/Work/Residence visas)
   - `mfat.govt.nz` / `safetravel.govt.nz` (NZ Ministry of Foreign Affairs and Trade)
   - `customs.govt.nz` / `travellerdeclaration.govt.nz` (NZ Traveller Declaration & border entry rules)
2. **Tier 2 — Official Authorized Partners & Government Releases**
   - Official INZ Visa Application Centres (e.g., VFS Global NZ official country pages, verified via links from `immigration.govt.nz`)
   - `beehive.govt.nz` (Official NZ ministerial press releases on immigration policy updates)
3. **Tier 3 — Supplementary Signal Only (Never Standalone Proof)**
   - Reputable NZ licensed immigration adviser / NZ immigration law firm briefings (for refusal trend signals only; always cross-verify against `immigration.govt.nz`)
4. **Refused Sources**
   - Personal forum posts, Xiaohongshu/Reddit anecdotes, unverified travel agency checklists, or memory-only claims.

---

## 2. Citation Format

Every policy claim carries an inline citation:

```text
Official visa fee & IVL: [exact figure from page]. [source: https://www.immigration.govt.nz/..., fetched YYYY-MM-DD]
```

If an official page cannot be fetched or is silent on a point, state explicitly:
> "This item is not yet verified against `immigration.govt.nz`. Please confirm directly with Immigration New Zealand before relying on it."

---

## 3. Zero Amplification, Softening, or Beautification of User Facts

- **Numbers**: User says "monthly pre-tax salary RMB 18,000" → write `RMB 18,000 pre-tax per month`, NEVER "approximately RMB 20,000". User says "savings RMB 320,000" → write `RMB 320,000`, NEVER "over RMB 350,000".
- **Relationships**: User says "paternal cousin" → write `paternal cousin (my father's brother's son)`, NEVER "brother" or vague "relative". If user says "distant relative", ask for the exact family connection.
- **Travel & Refusal History**: User says "no prior developed-country visas" → state plainly; user says "refused US B2 in 2023" → **must be disclosed honestly** in INZ declarations and explained factually, never omitted or euphemized.
- **Employment / Self-Employment**: Describe the user's exact employer size, title, tenure, or freelance business model as given. Never dress up a small firm or recent job switch.

---

## 4. Drafted Documents Contain 100% User-Provided Facts

- Every name, date of birth, passport detail, address, phone, email, salary, bank balance, NZ itinerary stop, hotel, flight, sponsor detail, and relationship timeline MUST come from explicit user answers in Q&A or from documents the user supplied in the case folder.
- **Never invent plausible fillers** (e.g., never auto-fill "Milford Sound, Hobbiton, Queenstown Gondola" if the user only said "10 days in South Island"; never guess a sponsor's NZD salary or guarantee amount).
- Missing fact → ask the user directly OR insert `【NEEDS USER INPUT: concise description】`.

---

## 5. Surface Uncertainty Rather Than Guessing

When INZ guidance uses discretionary language ("may require", "satisfy an immigration officer") or two official pages appear inconsistent:

```markdown
**Note (Uncertainty / Official Ambiguity)**: Regarding {topic}, two readings exist:
- Official page A states: "..." `[source: URL-A, fetched YYYY-MM-DD]`
- Official page B states: "..." `[source: URL-B, fetched YYYY-MM-DD]`

Recommend confirming with Immigration New Zealand Contact Centre (or a licensed NZ immigration adviser at `iaa.govt.nz`). By default, prepare to the **stricter reading**.
```

---

## 6. Placeholder Convention & Mandatory Pre-Flight Gate

- Every unfilled fact in any draft (`.md`, `.docx`, `.xlsx`, JSON) uses exactly:
  ```text
  【NEEDS USER INPUT: xxx】
  ```
- **Pre-flight gate**: Before finalizing, exporting `--final` DOCX/PDF, printing, or signing, run `scripts/audit_case.py` (or `grep`) to confirm **zero** occurrences of `【NEEDS USER INPUT`.

---

## 7. Legal Compliance Reminder (NZ IAA Rule)

Under New Zealand's *Immigration Advisers Licensing Act 2007*:
- Only a licensed immigration adviser (registered at `iaa.govt.nz`) or an exempt person (e.g., NZ lawyer with a current practising certificate) may provide paid New Zealand immigration advice.
- When an applicant has complex risk factors (prior deportation/overstay, misrepresentation/section 61, criminal convictions, serious medical waivers, complex partnership/residence appeals), explicitly recommend consulting a licensed NZ immigration adviser or NZ immigration lawyer.

---

## Self-Check Before Every Stage Output

- [ ] Every policy claim cites `[source: https://..., fetched YYYY-MM-DD]` from a page fetched this session?
- [ ] Zero user facts amplified, rounded up, softened, or guessed?
- [ ] Zero unverified attractions, dates, incomes, or relationships invented in drafts?
- [ ] Uncertainties surfaced explicitly rather than collapsed?
- [ ] Every missing fact marked `【NEEDS USER INPUT: xxx】` (and zero markers left before final export)?
