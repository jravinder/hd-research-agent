# Publication categories

Issue #364 implements the category-separation gate in the whole-site readiness audit (#333), on integration PR #363.

## Contract

- `analysis`: a saved analysis of research inputs or a transcription of saved scientific synthesis. This does not establish correctness, independence, clinical efficacy or validation.
- `concept`: a design study. Completion of a concept is not construction or testing of a device.
- `project_note`: repository investigations, access probes, pipeline repair, failed-run audits and accounts of scripts that did not execute.
- Category is independent of publication status and run state. A completed project note is not a completed scientific analysis.
- The catalog defaults to analyses. Concepts and project notes remain accessible through explicit navigation and existing record deep links.
- Homepage experiments contain analyses; concepts have their own view. Notes have a catalog link, not scientific-result cards.
- Chat source cards preserve the category rather than inferring it from completion status.
- Original reports, result artifacts and review hashes remain unchanged.

## Source observations

`experiment_012_blocked_report.md` explicitly records no papers fetched, no model calls, and no biological findings. Similar unexecuted plans cannot become analyses merely because writing their reports was completed.

`experiment_024_hdinhd_report.md` records an unauthenticated access probe and zero ingested catalog rows. `experiment_026_shoe_tiein_report.md` records repository searches and expressly says no shoe was designed or built in that run. These belong to project notes.

## Classification

All 29 source reports were reviewed: 12 analysis records (including two historical partial attempts), one footwear concept, and 16 project notes. The canonical homepage selection contains ten analyses and one concept; note records are not scientific-result cards. EXP-003-V2 audits a failed run and is a note. EXP-004-V2 transcribes saved scientific synthesis and is an analysis, with its no-rerun limitation retained.

When adding a registry record, set `category` explicitly to one of the three values. Missing/invalid values fail registry validation; malformed browser records show a load error instead of being treated as analyses. Rebuild the workspace and homepage after editing registry metadata.

## Verification

Executed on 2026-10-24 in the combined integration worktree:

```sh
python3 src/build_site.py --no-deploy
python3 scripts/prepare_vercel_static.py
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/build_research_workspace.py --check
python3 scripts/check_site_links.py --local public --source-root . --skip-api
export PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright
node tests/test_publication_categories.cjs
RESEARCH_STATIC_ROOT=public node tests/test_research_workspace.js --browser
EXPERIMENT_STATIC_ROOT=public node tests/test_experiment_layout.cjs
HOME_STATIC_ROOT=public node tests/test_home_workspace.cjs
node tests/test_chat_rendering.js --browser
git diff --check
```

All passed. Python discovery: 343 tests. Layout: 25 pages at 390px and 1440px. Workspace: eight viewport widths, categories, history, search, invalid metadata, retry and keyboard focus. An additional browser check followed all 24 report publication-record links and confirmed exact record/category selection.

Independent review found a conflicting-search deep-link edge case and missing contributor guidance. Both were fixed: valid explicit record links discard only incompatible restored search text, matching searches remain, and load/Back/Forward regressions cover both. README publishing instructions now require category for drafts too.

`analysis-390.png`, `concept-390.png`, `project_note-390.png` and their `1440` counterparts are real-registry packaged-preview captures. Mobile analyses and desktop project notes were visually inspected. Source and packaged chat HTML match.

No production merge, deployment, new scientific run or license grant is represented here. Remote CI billing and the other issue #333 launch gates remain open.
