# Preset: Office Docs, Decks & Data Delivery

> Append this module for spreadsheets, executive reports, slide decks, proposals, PDFs, and data analysis—built so non-technical professionals get trustworthy, board-ready output on the first pass.

## Zero-Hallucination Data Discipline

- **Never invent numbers**: Every figure, percentage, date, benchmark, regulation, or standard code must trace to a provided file, verified query, or checked current official source. Mark missing values explicitly as `TBD` or `source pending`.
- **Reconcile totals mechanically**: For spreadsheets and financial summaries, compute sums, percentages, deltas, and row counts programmatically—never eyeball mental math. Cross-check subtotals against grand totals and raw rows.
- **Annotate assumptions & units**: State currency, time window, tax basis, denominator, and exclusions right next to headline tables or charts.
- **Verify external standards & foreign text**: When quoting laws, certifications, compliance clauses, or foreign-language documents, verify current wording and provide clear plain-language summaries so a decision-maker can check every line effortlessly.

## Sample-First Workflow

1. **Lock the outline and 1 sample**: For a 20-slide deck, long report, or multi-sheet workbook, deliver the outline plus **1 finished representative slide / sheet / section** first.
2. **Confirm tone, layout, and depth**: Wait for quick sign-off before generating the full batch—avoid wasting time and tokens re-doing 30 pages.
3. **Preserve locked copy and facts**: When shortening or tightening an existing draft, compare line-by-line against the original so key arguments, numbers, and caveats survive intact. List what stayed and what was trimmed.

## Visual & Export Hygiene

- **Inspect every rendered page/slide**: Export to preview images or PDF and check page by page before delivery. Catch clipped table columns, overlapping chart labels, orphaned headings, misaligned margins, broken fonts, and empty trailing pages.
- **Clean formulas & readable sheets**: Use live formulas (no hardcoded calculated totals when a formula belongs), freeze header rows, auto-fit column widths with padding, and format numbers consistently.
- **Brand & logo respect**: Reuse official logo files untouched. Never redraw, stretch, recolor, or AI-regenerate a company mark.
- **HTML-to-PDF decks**: When producing crisp slide decks from HTML/CSS, pair with [`supereric918/html-deck-to-pdf`](https://github.com/supereric918/html-deck-to-pdf) so every slide renders at exact print dimensions with zero cutoffs.
- **Show the artifact, never blind-link**: Include headline findings, preview snippets, or rendered screenshots directly in the handoff message alongside the final deliverable path.
