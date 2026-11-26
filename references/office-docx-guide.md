# Integrated DOCX Engineering Guide (NZ Visa Edition)

Integrates Anthropic's DOCX creation/editing/XML-redlining best practices with DeepSeek Harness's bundled `python-docx` / `lxml` and `office` / `office-docx` tools, tailored to Immigration New Zealand formal letters and statements.

---

## 1. Choose the Right Approach

| NZ Visa Task | Recommended Approach |
|---|---|
| **Create** a new Cover Letter, Invitation Letter, Itinerary, Source-of-Funds Statement, or Employer Leave Draft | Use `scripts/build_nz_letter_docx.py` (bundled `python-docx`, A4 NZ standard, built-in `【NEEDS USER INPUT】` gate) OR `docx` (npm) for bespoke layouts |
| **Edit** an existing `.docx` (e.g., user's company letterhead template, existing employment letter, or lawyer-drafted Word file) | Unpack ZIP → coalesce fragmented `<w:r>` runs → edit `word/document.xml` in place (with tracked changes/comments if reviewing) → repack → validate OOXML |
| **Read / Inspect** an existing `.docx` | Read text via `python-docx` or `pandoc -t markdown file.docx`; visually verify layout via `office_convert` + `office_render` (or LibreOffice + `pdftoppm`) and `read_image` |

> In DeepSeek Harness: load the built-in `office` and `office-docx` skills when you need `office_convert` (DOCX → PDF) or `office_render` (PDF/DOCX → PNG), and use `load_workspace_dependencies` for bundled Python (`python-docx`, `lxml`).

---

## 2. NZ Visa DOCX Formatting & Engineering Rules

### Standard Page & Typography Rules (New Zealand = A4!)
- **Page size**: Always **A4** (`210mm × 297mm`, i.e., `11906 × 16838` DXA; margins `22–25mm` ≈ `1250–1440` DXA). Do NOT default to US Letter unless explicitly requested.
- **Typography**: Clean, universally readable immigration-officer-friendly fonts: `Arial` or `Calibri` (`10.5pt`–`11pt` body, `14pt`–`16pt` document title, `11.5pt`–`12pt` section headings), with CJK fallback (`Microsoft YaHei` / `SimSun` / `Noto Sans CJK SC`) only when bilingual text is required.
- **No `\n` inside paragraph runs**: Use separate Paragraph elements for clean spacing and pagination.
- **Keep headings with next paragraph**: Set `keep_with_next = True` (`keepNext: true`) on every heading so headings never orphan at the bottom of a page.
- **Tables (Itineraries, Financial Breakdowns, Attachment Schedules)**:
  - Always set explicit column widths AND individual cell widths (in `DXA` / `mm` — avoid percentage widths that break across viewers).
  - Repeat header row across page breaks (`<w:tblHeader/>`) and prevent rows from splitting awkwardly (`<w:cantSplit/>`).
  - Use subtle muted shading (`#F2F5F8` / `#E8EEF5`) with `ShadingType.CLEAR` (never `SOLID`, which renders black in Word).
  - Never use a table to draw a horizontal divider rule — use a paragraph bottom border (`w:pBdr`).
- **Lists**: Use proper Word numbering/bullet styles rather than hand-typed `•` characters with manual spaces.
- **Right-aligned header/date blocks**: Use tab stops / positional tabs (`PositionalTab` right-aligned) or a clean borderless two-column layout, never space-padding.
- **ZIP hygiene**: Avoid empty directory entries in manually repacked `.docx` archives (`zip -d output.docx '*/'`), as cloud Word viewers can reject them.

---

## 3. Using the Bundled NZ Letter Builder (`scripts/build_nz_letter_docx.py`)

`scripts/build_nz_letter_docx.py` converts a clean Markdown draft (from `04-drafts/`) or structured JSON spec into a polished A4 `.docx`:

```bash
# Draft preview mode (allows placeholders, stamps a visible DRAFT warning banner):
python scripts/build_nz_letter_docx.py --input 04-drafts/cover-letter-draft-v1.md --output 04-drafts/cover-letter-draft-v1.docx

# Final submission mode (HARD FAIL if any 【NEEDS USER INPUT: ...】 remains!):
python scripts/build_nz_letter_docx.py --input 04-drafts/cover-letter-draft-v2.md --output 02-recommended/01-cover-letter/cover-letter-final.docx --final
```

Features enforced automatically:
- Scans input for `【NEEDS USER INPUT` markers; refuses `--final` export with exit code `2` if any placeholder remains.
- Formats A4 margins, top header metadata block, recipient block (`Immigration Officer, Immigration New Zealand`), bold subject line, numbered headings with `keep_with_next`, clean Markdown pipe tables (e.g., Day-by-Day NZ Itinerary or Funds Breakdown) with repeating header rows, and a clean handwritten signature block.

---

## 4. Editing Existing `.docx` Templates Safely (XML / Tracked Changes / Comments)

When the user provides an existing Word file (e.g., their company's official employment letter `.docx` template or a previously drafted statement):

1. **Legacy `.doc` conversion**: Convert `.doc` → `.docx` first via `office_convert` or `soffice --headless --convert-to docx`.
2. **Safe unpack (never blindly run `unzip` on untrusted external files)**:
   ```python
   import zipfile
   with zipfile.ZipFile("input.docx") as zf:
       zf.extractall("unpacked")
   ```
3. **Coalesce fragmented `<w:r>` runs**: Word often splits a single word across multiple `<w:r>` XML elements due to `rsid` or spellcheck tags. Merge adjacent identically formatted runs before searching/replacing text in `word/document.xml`, and do NOT pretty-print `document.xml` (extra whitespace alters rendering).
4. **Tracked Changes (Redlining)** when reviewing a user's existing visa statement:
   - Wrap additions in `<w:ins w:id="..." w:author="..." w:date="...">` and deletions in `<w:del ...><w:r>...<w:delText>...</w:delText></w:r></w:del>` (use `<w:delText>`, never `<w:t>`, inside `<w:del>`).
   - Deleting a whole paragraph requires `<w:del/>` as the first child of `<w:pPr><w:rPr>` plus `<w:del>` around every run.
5. **Comments**: Require synchronized `comments.xml`, `commentsExtended.xml`, `commentsIds.xml`, `commentsExtensible.xml`, relationship entries, content-type overrides, AND `<w:commentRangeStart>`/`<w:commentRangeEnd>`/`<w:commentReference>` anchors in `word/document.xml`.
6. **Repack & Validate**: Repack with `zipfile` (files only, no directory entries), verify XML well-formedness via `lxml`, and convert to PDF/PNG for visual QA.

---

## 5. Mandatory Visual QA Gate Before Delivery

Never hand over a `.docx` without visually inspecting its rendered pages:
1. Convert `.docx` → `.pdf` via DSH `office_convert` (or `soffice --headless --convert-to pdf`).
2. Render `.pdf` → `.png` pages via DSH `office_render` (or `pdftoppm -png -r 150`).
3. Open **every rendered page** with `read_image` and verify:
   - Zero clipped tables, zero orphan headings, zero awkward page breaks before the signature line
   - Zero `【NEEDS USER INPUT:` placeholders in final exports
   - Names, passport numbers, dates, and financial amounts match source materials verbatim
