# AGENT_STATUS.md

## Active

- PR: https://github.com/jravinder/hd-research-agent/pull/207 (merged + live)
- Session: 2026-07-23

## What Landed (PR #207) — Outlook + Collaborate pages, nav trim

- `outlook.html` — opinionated-but-grounded "State of HD research" (ranked good science, skeptic's ceiling-check, confidence-tagged predictions, "not a prognosis")
- `collaborate.html` — concrete open-R&D collaboration paths for researchers (reproduce/critique, test a falsifiable hypothesis, contribute data/agent, co-design, validate in lab/cohort) + how-it-works + real channels (GitHub Discussions + LinkedIn)
- Nav trimmed 7 → 5 in both homepage (`src/build_site.py`) and universal (`shared.js`): Start Here / Trials / Experiments / Outlook / Collaborate
- Dropped items (Drug Ideas, Resources, Our Work, About) still reachable via CTAs/sections/footer
- Verified: `build_site.py --no-deploy` clean, `scripts/check_site_links.py --local .` passed, Playwright screenshots, live curl 200 on both pages

---

## Prior (PR #137)

## What Landed (PR #137)

### Data refresh
- `data/data.json` updated: 20 papers, 30 trials (21 recruiting), 10 HDBuzz articles
- Was stale since 2026-05-30; now current as of 2026-06-27

### Experiment #6 (EXP-006-JUNE2026)
- Script: `src/run_experiment_6_june2026.py`
- Results: `data/experiment_006_june2026_results.json`
- Report: `data/experiment_006_june2026_report.md`
- 28 papers analyzed, 713,607 chars read via Gemma 4 local
- Top hypothesis: mHTT lipid raft hijacking [95/100] — new vs Exp 5
- Top drug candidate: anle138b (oligomer inhibitor, preclinical, 90/100)

### Workflow fixes (`.github/workflows/daily-update.yml`)
- `continue-on-error` on all non-critical steps
- PR step: deletes stale branch + closes duplicate PRs before re-creating
- Node.js 20 → 24 (deprecation fix)
- Monthly keep-alive job: commits `.github/keepalive` on 1st of month
- Root cause of May 23 failure + Apr cluster: "Create PR" step failing on
  stale branch / duplicate PR; now handled explicitly

## Verification

```bash
# Confirm data freshness
python3 -c "import json; d=json.load(open('data/data.json')); print(d['last_updated'])"
# → 2026-06-27T...

# Confirm Exp 6 results exist
ls -lh data/experiment_006_june2026_results.json data/experiment_006_june2026_report.md

# Trigger workflow manually to test fixes
gh workflow run daily-update.yml --repo jravinder/hd-research-agent
```

## GitHub Issues Updated

- #43 (HF ML Intern): commented — blocked on litellm CVE, parked
- #29 (disease-research-agent template): commented — M1 is next step

## Next Step

- Monitor next daily run (2026-06-28 ~8am UTC) to confirm workflow fix holds
- Consider Experiment #7 based on Exp 6 recommendation (see report)
- Deploy PR #137 to Vercel once merged

---

## Session Update — 2026-06-27 (PR #138)

### Improvements shipped
- **EXP-007-LIPID-PROTEOSTASIS**: 30 papers, verdict = lipid disruption first (85% confidence)
  - Cascade: mHTT → lipid raft disruption → mitochondrial/copper stress → proteostasis collapse
  - Best intervention: early, pre-aggregation (CYP46A1 activation)
- **hypotheses_tracker.json**: 3 new candidates (h012–h014)
  - h012: CYP46A1 activators / efavirenz [88/100]
  - h013: Somatic CRISPR Msh3 editing [82/100]
  - h014: HTT1a-selective ASO [85/100]
- **experiment-7.html**: site page with cascade diagram, drugs by stage, Exp 8 recommendation

### Cloud routine running
- `trig_01TLB5vDDNm7dfLTtbNoce66` — every 6h, improves app + updates issues + loop log
- https://claude.ai/code/routines/trig_01TLB5vDDNm7dfLTtbNoce66

### Next
- Merge PR #138
- Experiment #8: CYP46A1 × copper × proteostasis cascade
