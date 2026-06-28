# HD Research Hub — Autonomous Loop Log

This file is appended by the autonomous research agent every 6 hours.
Each entry records what was found, what was implemented, and what to try next.

---

## 2026-06-28 12:02 UTC — Run #1 (Initial)

### Data State
- `data/data.json` last updated: 2026-06-28T10:22:55 UTC (fresh, no re-fetch needed)
- Papers in corpus: 17 (June 2026 PubMed)
- Latest experiment: #6 (June 27, 2026) — analyzed 28 papers, 8 full-text
- Hypotheses tracker before this run: 5 entries (h001–h005), last updated 2026-05-05

### New Signals Found

1. **anle138b (emrusolmin)** — PMID 42362792, EMBO Mol Med June 2026
   - Oligomer-modifying small molecule with preclinical efficacy in cell culture + 2 HD mouse models
   - Experiment #6 rated 90/100 confidence; strongest new therapeutic signal this cycle
   - Not previously in hypotheses tracker

2. **UCHL3 inhibition** — PMID 41578740, Brain June 2026
   - UCHL3 (deubiquitinase) identified as novel negative regulator of neuronal health in HD
   - Targeting UCHL3 attenuates pathological markers in iPSC neuronal models
   - More precise than prior general autophagy/proteasome strategies (h003, h004)

3. **Lipid/cholesterol modulators** — PMID 42280266 + 42132143, June 2026
   - Two independent papers show lipid composition (POPC/POPE) quantitatively drives mHTT membrane association and dimerization
   - Statins or lipid-targeting agents could modulate this upstream pathology step
   - Concept stage; biophysical evidence strong but no in vivo validation yet

4. **HTT1a transcript specificity** — PMID 42265016, Trends Pharmacol Sci June 2026
   - RNA therapeutic strategies targeting full-length HTT may miss the disease-relevant HTT1a transcript
   - Implications for tominersen/siRNA strategies — HTT1a coverage is a key pharmacology variable
   - Signal for future experiment: compare HTT1a-targeting vs full-length lowering outcomes

5. **Dual oscillatory DBS signals in HD** — PMID 41937711, Movement Disorders June 2026
   - Pallidal LFP patterns differ for hyper- vs hypokinetic symptoms in same HD patients
   - Personalized DBS frequency optimization is feasible
   - Not a drug repurposing signal but a precision medicine/biomarker opportunity

### What Was Implemented

- **File:** `data/hypotheses_tracker.json`
  - Added h006: anle138b (score 85, preclinical, source PMID 42362792)
  - Added h007: UCHL3 inhibitor (score 72, concept stage, PMID 41578740)
  - Added h008: Cholesterol/lipid modulators (score 65, concept, PMID 42280266+42132143)
  - Updated `last_run` and `total_refinements`
- **File:** `data/loop_log.md` (this file — initialized)
- **Branch:** `auto/improve-20260628-120207`
- **PR:** Opened against `main`

### Top Drug Candidates (All Hypotheses, Ranked by Score)

| Rank | ID | Drug | Target | Score | Status |
|------|----|------|--------|-------|--------|
| 1 | h001 | Tocilizumab | IL-6 / neuroinflammation | 80 | exploring |
| 2 | h006 | anle138b (emrusolmin) | HTT oligomers | 85 | exploring |
| 3 | h003 | Metformin | mTOR/AMPK/autophagy | 72 | exploring |
| 4 | h007 | UCHL3 inhibitor | DUB / proteostasis | 72 | exploring |
| 5 | h004 | Rapamycin | mTOR | 68 | exploring |
| 6 | h008 | Cholesterol modulators | Neuronal membrane lipids | 65 | exploring |
| 7 | h005 | Riluzole | Glutamate excitotoxicity | 60 | known_tested |
| 8 | h002 | Lithium | TDP-43 / GSK-3β | 55 | exploring |

*Note: anle138b scores highest (85) due to multi-model preclinical validation.*

### What to Try Next

- **Experiment #7** (recommended by Exp #6): Combined lipidomics + proteomics analysis — map which membrane lipids are depleted before aggregate accumulation and correlate with UCHL3 activity
- **HTT1a transcript analysis**: Fetch papers on HTT1a-specific RNA therapeutic approaches; score their coverage vs. full-length HTT lowering strategies (PMID 42265016 is the entry point)
- **anle138b clinical status**: Check if anle138b is in any active HD clinical trials (INN: emrusolmin) — currently classified as preclinical but Phase 1 may be imminent given EMBO Mol Med publication
- **Votoplam (PTC518) update**: Active Phase 2 extension (NCT06254482, Novartis) — consider adding to tracker as h009
- **RG6496 (Roche)**: Phase 1 recruiting (NCT07246941) — unknown mechanism, worth monitoring

---
