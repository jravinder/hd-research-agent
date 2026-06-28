# HD Research Agent — Autonomous Loop Log

Each entry summarizes one 6-hour run of the autonomous research agent.

---

## 2026-06-28 00:06 UTC

**Run type:** Scheduled (every 6 hours)

### Data Status
- data.json last updated: 2026-06-27T10:05:46 (>6 hours old)
- Data refresh attempted — external APIs blocked by proxy (403 Forbidden on PubMed, ClinicalTrials.gov, HDBuzz, Open Targets). Worked from cached data.
- Papers in cache: 20 (from prior fetch on 2026-06-27)

### New Signals Found
Experiment #6 (June 2026, anle138b, UCHL3, membrane lipids) produced three drug candidates not yet tracked in hypotheses_tracker.json:

1. **anle138b** (target: mHTT oligomers, stage: preclinical, confidence: 90/100)
   - Broad phenotypic rescue in mouse + C. elegans HD models
   - Targets oligomeric species upstream of membrane disruption

2. **Lipid Modulators / Cholesterol Regulators** (target: membrane POPC/POPE balance, stage: concept, confidence: 72/100)
   - Multiple quantitative biophysics papers show lipid composition directly gates mHTT membrane binding
   - Earliest step in proposed lipid→DUB→proteostasis cascade

3. **Msh3 Pathway Modulators** (target: DNA mismatch repair / somatic CAG expansion, stage: concept, confidence: 68/100)
   - Somatic CRISPR Msh3 rescue in mouse models confirmed in Exp 6
   - Addresses root cause of expansion

Proposed cascade (from Exp 6 synthesis):
> mHTT membrane binding (lipid-gated, POPC/POPE) → oligomerization → UCHL3/DUB failure → proteostasis collapse → neuronal death

### What Was Implemented

| File | Action | Description |
|------|--------|-------------|
| `data/hypotheses_tracker.json` | Updated | Added h006 (anle138b, 90/100), h007 (Lipid Modulators, 72/100), h008 (Msh3 modulators, 68/100) from Exp 6 findings |
| `src/run_experiment_7_lipid_dub.py` | Created | Experiment #7 script — tests the lipid→DUB→proteostasis cascade hypothesis with 5 targeted PubMed queries |

PR #139 opened against main: https://github.com/jravinder/hd-research-agent/pull/139

### Top Drug Candidates (All-Time)

| Rank | Drug | Target | Score | Source |
|------|------|--------|-------|--------|
| 1 | anle138b | mHTT oligomers | 90/100 | Exp 6 |
| 2 | Tocilizumab | IL-6 / neuroinflammation | 80/100 | Exp 1 |
| 3 | Lipid Modulators | Membrane POPC/POPE | 72/100 | Exp 6 |
| 4 | Metformin | mTOR/AMPK/autophagy | 72/100 | Exp 1 |
| 5 | UCHL3 inhibitor (Tcid) | UCHL3/proteostasis DUB | 75/100 | Exp 6 (not yet in tracker) |

### What To Try Next

- **Run Experiment #7** on local Jetson: `cd src && python3 run_experiment_7_lipid_dub.py`
  - Will test the lipid→DUB cascade hypothesis with 5 targeted queries (anle138b, UCHL3, membrane lipids, BAF/TET1, DUB-lipid cascade)
- **Add UCHL3 inhibitor (Tcid)** to hypotheses_tracker.json once Experiment #7 confirms or scores it
- **Unblock external APIs**: proxy is blocking all HTTPS to PubMed/ClinicalTrials. This needs to be resolved in the cloud runner or data should be pre-staged.
- **Issue #29** (disease-research-agent template): M1 milestone (config.yaml schema) is the next concrete step — worth opening a PR with a starter `config.yaml` for HD

---
