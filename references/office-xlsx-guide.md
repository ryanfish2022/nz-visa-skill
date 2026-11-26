# Integrated XLSX Engineering Guide (NZ Visa Edition)

Integrates Anthropic's XLSX financial-modeling & verification discipline with DeepSeek Harness's bundled `openpyxl` / `pandas` and `office` / `office-xlsx` (`office_recalculate`, `office_convert`, `office_render`) tools, applied directly to NZ Visa case trackers, financial/funds models, and travel budgets.

---

## 1. Where XLSX Shines in an NZ Visa Application

Every NZ Visa case initialized via `scripts/init_nz_visa_case.py` includes a 3-sheet dynamic workbook: **`NZ_Visa_Master_Workbook.xlsx`**:

1. **`Checklist_Tracker`**
   - Live dashboard at the top (`COUNTIF` / `COUNTA` formulas) showing completion rates for 🔴 Required, 🟡 Recommended, and 🟢 Optional items, plus Certified Translation & Compliance issue counts.
   - Row-by-row tracker synced with `README.md` (Tier, Item Name, Acquisition Tag, Certified Translation Needed?, Upload PDF Filename, Status, Notes / Official Citation).
2. **`Budget_and_Funds`**
   - **Assumptions block** (blue hardcoded inputs with yellow highlight for user-editable cells + source citation column):
     - Exchange rate (`CNY per 1 NZD`, dated source)
     - Stay duration (days, linked from `Itinerary_Planner` via green cross-sheet formula)
     - INZ minimum living funds guideline per month (verified in Stage 2, with citation!)
     - Official INZ Visa Fee + IVL (NZD, verified in Stage 2)
   - **Trip Cost Estimate** (airfare, visa+IVL, insurance, accommodation/daily living linked from `Itinerary_Planner`, contingency) — ALL totals computed with `=SUM(...)` and currency conversions with formulas, NEVER hardcoded numbers.
   - **Available Liquid Funds & Coverage Check**:
     - Lists each bank account / deposit / sponsor contribution (matching bank statements verbatim — zero rounding!).
     - Live formulas calculate Total Available Funds (CNY & NZD), **Funds vs Trip Cost Coverage Ratio** (`=IF(TripTotal>0, AvailableNZD/TripTotal, 0)`), and **Surplus / Shortfall vs INZ Guideline** (`=AvailableNZD - INZGuidelineNZD`).
   - **Lump-Sum Inflow Audit Log**: Tracks any recent large deposits (Date, Bank, Amount, Explained in Source-of-Funds Letter?, Supporting Evidence File).
3. **`Itinerary_Planner`**
   - Day-by-day NZ itinerary table (Day #, Date, City / Region, Accommodation & Booking Ref, Planned Activity — user-provided only!, Inter-City Transport, Est. Accommodation NZD, Est. Living/Activity NZD, Daily Total Formula `=G_row+H_row`).
   - Bottom summary row uses `=COUNTA(...)` for total days and `=SUM(...)` for total accommodation, daily living, and total NZ itinerary cost — linked back into `Budget_and_Funds`!

---

## 2. Hard Engineering Rules (Zero Exceptions)

1. **Formulas only — never hardcode calculated outputs.** Write `=SUM(E5:E12)`, not the Python-computed total, so every number recalculates dynamically when the user edits an input cell.
2. **Professional typography & financial color convention**:
   - Clean font throughout (`Arial` or `Calibri`).
   - **Blue text (`#0000FF`)**: hardcoded user inputs & assumptions.
   - **Black text (`#000000`)**: same-sheet formulas.
   - **Green text (`#008000`)**: cross-sheet links (e.g., `='Itinerary_Planner'!I20`).
   - **Yellow fill (`#FFF2CC` or `#FFFF00`)**: cells clearly designated for user input / key assumptions.
3. **Explicit `number_format` on every numeric, currency, percentage, and date cell**:
   - NZD currency: `"NZ$"#,##0;("NZ$"#,##0);"-"`
   - CNY currency: `"¥"#,##0;("¥"#,##0);"-"`
   - Percentages (stored as fractions, e.g., `0.15` for 15.0%): `0.0%`
   - Ratios / Multiples: `0.0"x"`
   - Dates: `yyyy-mm-dd`
   - Years / Passport last-4 / IDs: stored as text (`"2026"`, `"5678"`), never formatted with commas.
4. **Document every assumption & official citation**: Place the exact Stage 2 `[source: URL, fetched YYYY-MM-DD]` or `"User-provided"` in the adjacent Notes/Source column.
5. **Preserve existing files' conventions when editing**: If the user hands you an existing `.xlsx` (e.g., their personal expense sheet or employer payroll export), match its layout and edit designated input cells without overwriting existing formulas.

---

## 3. Formulas That Survive Verification (LibreOffice & Excel Compatibility)

- **Always prefer Excel-2007-era functions**: `SUM`, `SUMIF`, `SUMIFS`, `COUNTIF`, `COUNTIFS`, `COUNTA`, `IF`, `IFERROR`, `INDEX`, `MATCH`, `SUMPRODUCT`, `ROUND`, `MAX`, `MIN`.
- **Avoid dynamic array / modern spill functions** (`XLOOKUP`, `XMATCH`, `SORT`, `FILTER`, `UNIQUE`, `SEQUENCE`) because LibreOffice recalculation cannot evaluate them reliably and `openpyxl` lacks spill metadata. Use `INDEX`/`MATCH` instead.
- If using post-2007 functions (`IFS`, `TEXTJOIN`, `CONCAT`, `SWITCH`, `MAXIFS`, `MINIFS`), prefix with `_xlfn.` in `openpyxl` (e.g., `=_xlfn.IFS(...)`) — otherwise Excel/LibreOffice yields `#NAME?`.
- Always quote sheet names containing spaces in cross-sheet references (`='Budget and Funds'!$C$5`); better yet, use clean underscore sheet names (`Budget_and_Funds`).
- Guard every denominator against division by zero (`=IF(B10>0, B15/B10, 0)`).

---

## 4. `openpyxl` Pitfalls to Avoid

- **Two-pass reading**: `load_workbook(path, data_only=False)` gives formulas (no cached values); `load_workbook(path, data_only=True)` gives cached values (no formulas). **NEVER save a workbook loaded with `data_only=True`** — that permanently destroys every formula!
- **Freshly written files have `None` cached values** until recalculated by LibreOffice / `office_recalculate`.
- **Merged cells**: Write ONLY to the top-left anchor cell of a merged range; other cells in the range are read-only `MergedCell` objects.
- **Macros (`.xlsm`)**: Always pass `keep_vba=True` when modifying `.xlsm`.
- **Charts**: Explicitly set `chart.roundedCorners = False`, `chart.legend.overlay = False`, `chart.title.overlay = False`, and for axis charts set `chart.x_axis.delete = False` and `chart.y_axis.delete = False`.

---

## 5. Mandatory Recalculation & Visual Verification

Every time an `.xlsx` is created or modified:
1. **Recalculate all formulas** so cached values are populated and zero formula errors (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`) exist:
   - In DeepSeek Harness: load the `office` skill and call **`office_recalculate`** on the workbook!
   - Standalone (when LibreOffice is installed): convert/recalculate via headless LibreOffice (`soffice --headless --convert-to xlsx ...` or Anthropic's `recalc.py`) and inspect every cell with `openpyxl.load_workbook(..., data_only=True)`.
2. **Verify logic, not just syntax**: Check that every formula evaluates to the mathematically expected number (no off-by-one row ranges!).
3. **Visual QA**: Convert to PDF via `office_convert` and render PNGs via `office_render`, then inspect with `read_image` to confirm column widths fit cleanly with zero `###` truncation and clean print fit-to-page margins.
