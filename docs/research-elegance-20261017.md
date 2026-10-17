# Research browser refinement

Base: origin/main 2513935b1a663b0abe85b7f8a48ed177d53bfd34. Production matches this revision; scheduled refresh 39030457974 succeeded. PR #326 owns homepage spacing. PRs #192 and #311 remain separate. This pass changes only the research browser, not generated data or homepage builders.

## Design plan

Keep Sunrise Hope's established identity rather than introduce a second theme. Palette: parchment #fdf9e9, white #ffffff, ink #292524, secondary ink #57534e, amber #92400e, rule #e7dfcf. Inter throughout: 36px page heading, 28px selected title, 18px study prose, 16px list titles, 13–14px metadata. Left alignment and a 68-character reading measure.

Desktop: a quiet experiment index beside a single white reading panel. Amber marks selection and actions; a lightly tinted limitations section makes research boundaries visible without suggesting clinical confidence. Avoid decorative charts: this surface contains study narratives, not comparable quantitative results.

    Heading                         Publication record
    Educational scope
    Search                    Run type       Order
    Experiment index          Selected study
                              Findings
                              Method
                              Limitations
                              Source artifacts
    Paper collection

Mobile: one column, discoverable collapsible experiment index, 48px controls, readable study sections. Selecting a study closes the list and moves focus; changing a filter reopens results. Direct links keep the selected study prominent. No automatic motion.

## Brief review

The warm palette is an existing explicit brand requirement, not a new generic aesthetic. A single reading panel replaces a dense split by hairline dividers; repeated rounded cards and oversized statistics would obscure the actual research, so they are excluded. Scientific statements and source artifacts remain unchanged. Absolute quality target: legible reading at narrow widths, no clipped content at 320px or enlarged text, visible keyboard focus, preserved source access, and predictable mobile discovery. Clinical correctness and user comprehension still require subject-matter/user evaluation.

## Completed implementation and validation

- Scoped CSS changes to research-workspace.css. Inter, established parchment/amber colors, stronger type scale, single reading surface, amber selection marker, quiet limitations panel, 48px controls and visible focus. Study prose now 18px desktop / 17px mobile (previously 15px).
- Mobile discovery regression reproduced before the fix. Initial deep-link intent is now preserved before rendering changes the URL. Search/filter changes reveal results; selection collapses the index and transfers focus. Responsive behavior matches the 760px single-column breakpoint.
- Expanded tests/test_research_workspace.js covers initial mobile discovery, collapsed-list filtering, valid/invalid direct links, tablet selection, keyboard focus and visible focus outline. Existing search/history/empty/error recovery/XSS and overflow tests remain passing. RESEARCH_STATIC_ROOT=public permits the same regression against packaged assets.
- Passed workspace browser suite on source and packaged files, ten shared navigation checks, source and packaged links, publication workspace freshness, JS syntax and git diff whitespace checks.
- Styled Chromium captures inspected at 320, 390, 768 and 1440 pixels, plus a selected study at 720px. No page overflow. Evidence index: docs/evidence/research-elegance-20261017/index.html.
- Independent read-only diff review found no concrete blockers. No datasets, claims, generated homepage, shared navigation, other worktrees or open PR branches changed. Packaging-generated sitemap timestamp was restored.

## Review limits and deferred work

No external publication or CI dispatch. No actual browser zoom or assistive-technology/user evaluation. A CSS zoom experiment was excluded because it does not emulate browser zoom correctly. Third-party font/Tailwind delivery remains an existing dependency; offline interaction tests pass, but shared chrome still depends on its existing styling resources. The legacy dashboard has a different visual vocabulary; harmonizing it is separate from this research-browser pass. No new charts were appropriate because study summaries are not comparable quantitative measurements.

Local branch: codex/research-elegance-20261017. Preview: http://127.0.0.1:8774/research.html. Review gallery: http://127.0.0.1:8774/docs/evidence/research-elegance-20261017/.
