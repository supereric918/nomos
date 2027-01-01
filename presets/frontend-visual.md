# Preset: Frontend & Visual QA

> Append this module when working on websites, landing pages, apps, components, or visual assets.
> Pairs directly with [`supereric918/visual-qa`](https://github.com/supereric918/visual-qa) for fast headless multi-viewport screenshot capture and contact-sheet inspection.

## Hard Rules

- **Never declare CSS/HTML done blind**: Editing markup or styles without inspecting rendered output counts as unverified work. Render actual screenshots and open them before claiming completion.
- **Inspect multiple viewports**: Check mobile (~390px), tablet (~768px), and desktop (~1440px) widths at minimum. Catch horizontal overflow, clipped buttons, collapsed grids, overlapping sticky headers, and unreadable contrast.
- **Keep headless runs quiet**: Use a headless Chromium shell (`chrome-headless-shell` or headless Playwright) so browser windows never bounce in the dock or steal focus from the user. Close every temporary context when done.
- **Three-point visual sanity pass**:
  1. **Context consistency**: Imagery matches the copy (lighting, season, language, aspect ratio).
  2. **Visual coherence**: Typography scale, spacing rhythm, palette, and border radii stay uniform across sections.
  3. **Crispness & proportion**: No stretched images, blurry low-res logos, truncated headlines, or garbled text inside graphics.
- **Protect the approved visual baseline**: On targeted UI tweaks, edit only the requested region and its immediate spacing neighbors. Never restyle the whole page or swap layouts unasked.
- **Sample one page before a full redesign**: Build and inspect 1 representative screen or section first. Confirm visual direction before propagating across 10+ pages.
- **Keep temp captures tidy**: Store contact sheets and scratch screenshots in a temporary directory (or move them to OS Trash when finished) so repositories stay spotless.

## Lightweight Verification Loop

1. Run your visual capture tool (for example, [`visual-qa`](https://github.com/supereric918/visual-qa)) on the changed route or local HTML file.
2. Visually inspect the generated contact sheet and zoomed problem regions.
3. Fix root CSS/layout causes in place—avoid stacking `!important` overrides or magic pixel offsets.
4. Re-capture and confirm zero regressions before handing back to the user.
5. Include rendered screenshot previews (or key visual findings) when asking the user to approve.

## Stop Conditions

- After two failed layout tweaks on the same element, step back and inspect computed box sizing, flex/grid constraints, and inherited styles before making another edit.
- Keep local static checks lightweight (one run at a time); avoid spinning up heavy video encoders or parallel headless browser fleets on a laptop.
