# SC_CC_1 Demo 2

English presentation for October 27, 2026. Research facts remain the October 24
evidence snapshot. Three application screenshots were captured on October 25 using
authored examples and retained read-only failure metadata. No fresh source capture,
model attempt, reserved-data access or research execution was needed for this deck.

## Presentation files

- `final/SC_CC_1_demo2_slides.pptx`: editable text, diagrams,14 native tables, one
  native chart with an embedded literal-data workbook, three genuine screenshots,
  and36 English speaker-note sections with technical detail and source references.
- `final/SC_CC_1_demo2_slides.pdf`:36 reviewed visual pages, searchable text,
  36 English bookmarks and the English speaker-notes Markdown embedded as an attachment.
- `final/SC_CC_1_demo2_speaker_notes.md`: accessible copy of the same talk/Q&A notes.
- `SC_CC_1_demo2_outline.md`: reviewed content base, visual specifications and timing.

The first24 pages are the talk. The12 technical backups follow Thank You / Questions.
For the20-minute route, omit main slides08,10,15,17. The25-minute preparation route
includes them. Sai Ujwal presents01–12, then Aravind Adari presents13–24, with one
handoff. Rehearsal targets are10:00 each or12:30 each; the demo is2:40 in both routes.
The later two-week windows are proposed planning, not an approved deadline extension.
The next compute milestone qualifies the secured ISU Linux/Nova access; no target run is claimed.

## Codex Slides workspace

Project: `ba657680-7e19-4dfe-a3de-b3a037ea7273`.

Local preview: http://127.0.0.1:4311/project/ba657680-7e19-4dfe-a3de-b3a037ea7273

The project contains all36 reviewed page images, the source outline, English native
notes and design rules. Its UI export produces page-image presentations. Use the
delivered native PPTX when editing individual text, diagrams, tables or the chart.

The plugin's automatic text/image route returned unsupported-model HTTP400 for its
hard-coded gpt-5.4. No plugin source or credentials were changed. Supported outline,
notes and image-upload tools populated the same project. A cached render-finalization
run completed without generating new page content: run-6c240dda-5dd8-427d-8831-978a31037ed0.
Its run counter retained0/36 because all pages were already rendered; canonical project
state and the visible workspace both verified36/36 ready. Future AI edits may still
encounter that model compatibility issue.

## Reproduction and validation

Sources: `build/prepare_content.py`, `build/build_deck.mjs`, `build/main_slides.mjs`, `build/export_pdf.py`.
The native deck uses the bundled `@oai/artifact-tool`; the PDF packages reviewed
1920×1080 slide renders with an invisible English search layer. This avoids a missing
Helvetica module in this runtime's direct PDF exporter. Arial is installed locally.
No extra runtime dependency was installed. The temporary screenshot server was stopped.

Run `prepare_content.py`, then `build_deck.mjs` with the documented bundled Node runtime
and its node_modules available, then `export_pdf.py` with bundled Python. The native
finalizer requires a new final and receipt filename; archive previous candidates
before rebuilding. `RENDER_ONLY=N` or a comma-separated list selects pages. Use `RENDER_REFRESH_ONLY=1`
to refresh PNG/layout files without refinalizing the same native model; omit both
for a full build. The default build exports into `revised/`; copy validated bytes
to `final/` after visual review.

`build/validation.json` records the exact final PPTX hash,36 pages, zero package/layout
findings or warnings, the Arial policy, successful first-party import, and native
chart/workbook verification. All36 renderings were visually reviewed; appendix table
overflow and arrow direction defects found during the original review were corrected.
The annotation revision also corrected source-block rule warnings, crowded screenshot
labels and chart data-label duplication. PDF pages20/21
was independently rasterized and reviewed after export. English checks include slide
XML, note XML, PDF text/bookmarks and manual review of screenshot labels. See
`build/delivery_manifest.json` for hashes and scope. Native PowerPoint application
opening and target-server execution were not performed or inferred from these checks.

The installed Codex Slides skill now defaults this user's titles, text, labels,
captions, references, notes and exports to English. Its versioned plugin-cache edit
can be overwritten by a plugin update. The official skill validator was unavailable
because PyYAML was absent; the narrow preference/frontmatter edit was manually checked.

## Annotation revision — October 25

All 11 comments are mapped in `REVIEW_CHANGES.md`. Every slide uses a pure white
background. The main talk now centers on new features, distinct workflows, major
bug fixes, practical test protections and constructive integration milestones.
The old Zone A–D table is replaced by a guarded transaction diagram; a detailed
real Iowa road-work comparison appears separately. ADD is explicitly explained.
Bug fixes on20 and tests on21 remain in the required20-minute route.
The prior native deck and receipt are retained under `revisions/v1/`; Git retains
the original PDF and render set. All 26 feature,14 bug/instrumentation and8 risk
IDs remain in the technical backups and notes. Research gates have not changed.
