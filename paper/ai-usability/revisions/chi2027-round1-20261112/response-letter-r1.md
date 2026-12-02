# CHI 2027 Paper #7561 — Point-by-Point Response Letter (Round-1 Major Revision)

**Title:** *Can AI Find What Developers Need? Defining and Measuring Knowledge Availability for AI in Developer Ecosystems*  
**Submission ID:** #7561

Dear Associate Chair and Reviewers,

We sincerely thank the AC and all three reviewers (R1, R2, R3) for your exceptionally thoughtful, constructive, and rigorous feedback. Your critiques directly sharpened the paper's construct boundaries, mathematical formulation, empirical transparency, and HCI contribution.

Below we first summarize how we addressed each of the **four AC Required Changes**, followed by point-by-point responses to **R1**, **R2**, and **R3**.

---

## Executive Summary of Revisions (AC Required Changes #1–#4)

| AC Requirement | Summary of Revisions Implemented | Manuscript Location |
|---|---|---|
| **AC #1: Reformulate M11, fix M1 normalization, run sensitivity analyses, and foreground M1–M10** | (1) Removed `M7` (model prior knowledge) from the primary composite (`M11_ext`) and reported `M7` separately as an internal-prior covariate. (2) Fixed `M1` normalization to `(M1 - 1)/4` so `M1 = 1` contributes `0` official support. (3) Reported all 10 individual indicators (`M1–M10`) with paired bootstrap 95% CIs (Table 4, Fig. 2). (4) Verified robustness across **8 composite formulations** (including equal-weight additive, uniform `(s-1)/4`, observed-support `SEC=0`, and halved/doubled/zeroed penalties) and **4 band-threshold schemes** (Fig. 4, Appendix B). Also confirmed the same directional result on the Round-1 baseline data (`58.14` vs. `83.03`, archived in supplement). | Section 3.3 (Eq. 1), Section 5.1 & 5.3, Table 4, Figs. 2 & 4, Appendix B |
| **AC #2: Bounded reliability & transparent provenance** | (1) Explicitly mapped every indicator (`M1–M10`) to its analytic layer and coding provenance (*Log/Rule-Derived* vs. *Interpretive Judgment*, Table 2). (2) Enforced a strict non-imputation rule across all 1,560 cells (preserving 12 audited unresolved cells = 0.77% rather than fabricating scores). (3) Conducted a blind independent human reliability study on **15 stratified episodes (`E01–E15`)** across `M3, M6, M9, M10` with **two independent human evaluators** (an industry AI training/inference engineer, H1, and a graduate student developer specializing in custom operator development, H2, both unaffiliated with the study with no prior knowledge of its hypotheses): H1 achieved **65.5% exact / 94.8% within-1** ($\kappa_w = 0.409/0.485$, $\alpha = 0.486$, bias $-0.12$; M3 $\alpha = 0.784$); H2 achieved **63.8% exact / 94.8% within-1** ($\kappa_w = 0.372/0.392$, $\alpha = 0.397$, bias $-0.02$; M9 $\kappa_w = 0.727$); **human–human (H1 vs. H2)** reached **71.7% exact / 93.3% within-1** ($\kappa_w = 0.423$, M10 $\kappa_w = 0.762$); 3-way $\alpha = 0.437$ overall (`0.638` on M3), with all >1-point discrepancies adjudicated in the supplement. (4) Prominently acknowledged in Methods and Limitations that the full 156-episode corpus was not double-coded. | Section 3.2 (Table 2), Section 4.2, Section 7 (Limitation 2) |
| **AC #3: Limit empirical claims & separate source vs. tool/model effects** | (1) Expanded the empirical evaluation to **three domestic retrieval-capable models** (`DeepSeek-V4.1-Flash`, `GLM-5.3`, `Kimi-K3.2`; 26 tasks × 2 ecosystems × 3 models = **156 frozen episodes**) under our single-point evidence-first rubric (`point-rubric-20260922-v1`), replacing the single-model Round-1 dataset. (2) Framed all CANN vs. CUDA comparisons strictly as conditional on these models, tools, Chinese prompts, and September 21, 2026 retrieval snapshots—explicitly avoiding generalized ecosystem rankings. (3) Empirically separated **hosting-surface effects** (CANN web portals return 32.8% score-2 title shells vs. 1.9% on CUDA despite near-equal M2 means, driving M8 retry costs; Fig. 3) and **model–ecosystem interactions** (`ΔM11_ext`: `+1.93` on DeepSeek, `+4.56` on GLM, `+8.98*` on Kimi; Fig. 4A). | Section 4.1, Section 5.2–5.4, Figs. 3–5, Section 7 (Limitation 1) |
| **AC #4: Clarify conceptual/HCI contribution, scope design illustrations, and tighten length** | (1) Upgraded Table 1 to contrast our construct against IR/RAG evaluation, human documentation usability, and coding-agent benchmarks. (2) Mapped `M1–M10` to source, hosting-surface, tool-interaction, prior, and response layers (Table 2). (3) Positioned the method explicitly as an exploratory diagnostic contribution (`Wobbrock & Kientz 2016`), restored the core conceptual phrasing praised by R2 (*"internal model knowledge cannot make an inaccessible external source accessible"* and *"availability profile with an evidence trail"*), and kept the condensed design illustrations (reduced from 6 figures to 2) explicitly framed as potential, unevaluated applications. (4) Tightened prose and replaced the 3-page task matrix with one high-density 26-task dumbbell plot (Fig. 5), reducing overall manuscript length by >20%. | Section 1, Section 2 (Table 1), Section 3 (Table 2), Section 6 (Figs. 6–7) |

---

## Response to Associate Chair (Meta-Review)

> **AC Comment 1 (Composite M11 & M7 / M1 normalization / sensitivity):** Remove M7 from the primary composite, fix M1 normalization so M1 = 1 contributes 0, recalculate main results, run weighting and band-threshold sensitivity analyses, and foreground individual indicators.

**Response:** We implemented every part of this requirement:
1. **Structural reformulation (Section 3.3, Eq. 1):** `M11_ext` now excludes `M7` entirely (with `M7` reported separately in Table 4 and Fig. 2) and normalizes `M1` via `x1 = (M1 - 1) / 4` so an undiscoverable official source contributes `0` to the official channel.
2. **Consistency on both datasets:** To ensure complete transparency, we first verified the AC's reformulation on the frozen Round-1 baseline dataset (`m11_submitted_sensitivity.py`, included in the supplement): removing `M7` and remapping `M1` yielded `58.14` (CANN) vs. `83.03` (CUDA), preserving the directional finding. On our revised 3-model dataset (`N = 150` primary episodes, Tasks A–Y), `M11_ext` yields `58.07` (CANN) vs. `63.09` (CUDA), paired `Δ = +5.01` (95% bootstrap CI `[+0.70, +9.14]`). Notably, removing `M7` *sharpened* the external contrast compared with the M7-inclusive legacy formula (`Δ = +2.61`), empirically confirming the reviewers' concern about construct conflation.
3. **Full sensitivity suite (Fig. 4B & Appendix B):** Across all eight composite variants—including an equal-weight additive average with zero multiplicative assumptions (`Δ = +4.09 [+1.26, +6.86]`), observed-support `SEC=0` (`89.3%` coverage, `Δ = +4.65 [+0.36, +8.83]`), uniform `(s-1)/4` scaling (`+6.26`), and halved/doubled/zeroed `(a, b)` penalties (`+5.51 / +4.00 / +5.99`)—and across all four band-threshold schemes, the direction and qualitative interpretation remain invariant.
4. **Individual indicators foregrounded (Section 5.1, Table 4, Fig. 2):** All ten indicators `M1–M10` are reported in full before the composite, showing that gaps concentrate specifically in `M8` (`+0.56`), `M3` (`+0.48`), `M7` (`+0.27`), and `M10` (`+0.19`), while `M1, M2, M4, M5, M6, M9` show near-parity or slight CANN edges.

> **AC Comment 2 (Bounded reliability & provenance):** Clearly identify who scored each indicator, distinguish log-derived vs. interpretive metrics, conduct an independent blind check on ~10–15 records for M3, M6, M9, M10, and acknowledge limits.

**Response:** Table 2 now explicitly labels every indicator as *Log/Rule-Derived* (`M1, M2, M5, M8`) or *Interpretive Judgment* (`M3, M4, M6, M7, M9, M10`). Section 4.2 documents our strict non-imputation audit (1,499/1,560 scored; 12 audited unresolved cells = 0.77%) and reports our blind independent human reliability study on 15 stratified episodes (`E01–E15`) rated independently by **two human evaluators** (an industry AI training/inference engineer, H1, and a graduate student developer specializing in custom operator development, H2, both unaffiliated with the study with no prior knowledge of its hypotheses):
- **Primary vs. H1**: **65.5% exact (38/58)**, **94.8% within-1 (55/58)**, linear $\kappa_w = 0.409$, quadratic $\kappa_w = 0.485$, $\alpha = 0.486$, bias $-0.12$ (M3 quadratic $\kappa_w = 0.778 / \alpha = 0.784$, M9 80.0% exact, M10 100% within-1).
- **Primary vs. H2**: **63.8% exact (37/58)**, **94.8% within-1 (55/58)**, linear $\kappa_w = 0.372$, quadratic $\kappa_w = 0.392$, $\alpha = 0.397$, bias $-0.02$ (M9 $\kappa_w = 0.727 / \alpha = 0.731$ at 86.7% exact, M3 $\alpha = 0.608$, M10 100% within-1).
- **Human–Human (H1 vs. H2, $N=60$)**: **71.7% exact (43/60)**, **93.3% within-1 (56/60)**, linear $\kappa_w = 0.423$, $\alpha = 0.413$, bias $+0.08$ (M10 $\kappa_w = 0.762 / \alpha = 0.768$ at 93.3% exact; M3 $\alpha = 0.513$). Three-way Krippendorff's $\alpha$ across Primary, H1, and H2 is `0.437` overall (`0.638` on M3). Both blind evaluators independently reproduced the directional CUDA advantage on M3 and M10, and all $>1$-point discrepancies and adjudications are archived in the supplement (`irr-final-report.md`). Section 7 explicitly notes that the full 156-episode corpus was not double-coded.

> **AC Comment 3 (Limit empirical claims & separate source vs. tool/model effects):** Avoid generalized CANN vs. CUDA rankings; separate source properties from tool/agent effects.

**Response:** We re-evaluated all 26 paired tasks across three distinct domestic models (`DeepSeek-V4.1-Flash`, `GLM-5.3`, `Kimi-K3.2`; 156 episodes) and reframed all empirical claims as strictly conditional on these models, tools, Chinese prompts, and snapshot date (Sections 1, 4.1, and 7). Two new empirical results directly separate source/hosting-surface properties from model/tool effects:
- **Hosting-surface disaggregation (Section 5.2, Fig. 3):** Disaggregating all 816 official fetched pages shows that CANN web portals exhibit a bimodal cliff—**32.8% score-2 title shells** vs. **1.9% on CUDA** (17× higher)—even though M2 means appear nearly equal (`3.54` vs. `3.63`). This directly explains CANN's steep M8 retrieval-cost penalty (`79%` of CANN runs hitting `M8 = 1`).
- **Model–ecosystem interaction (Section 5.3, Fig. 4A):** Under identical prompts, `ΔM11_ext` varies over fourfold across models (`+1.93` on DeepSeek, `+4.56` on GLM, `+8.98*` on Kimi), confirming the relational nature of the construct.

> **AC Comment 4 (Conceptual/HCI contribution, practitioner claims, & compression):** Add comparison table vs. IR/RAG/doc usability/agent benchmarks, map M1–M10 to layers, keep design implications scoped, and reduce length.

**Response:** Table 1 now contrasts our construct directly against IR/RAG evaluation, human documentation usability, and coding-agent benchmarks; Table 2 maps `M1–M10` to source, hosting-surface, tool-interaction, prior, and response layers; Section 6 condenses the six earlier design mockups into two clearly scoped, unevaluated illustrations (Figs. 6–7); and replacing the three-page matrix with Fig. 5 plus tightening prose cut overall manuscript length by over 20%.

---

## Point-by-Point Responses to Individual Reviewers

### Reviewer 1 (R1)
- **R1.1 (Construct conflation of M7 in M11 & M1 normalization):** Addressed via Eq. 1 (`M11_ext` excludes `M7` and maps `M1 = 1` to `0`) and the 8-variant sensitivity analysis (Fig. 4B).
- **R1.2 (Single-model dependence & generalizability):** Replaced the single-model dataset with 156 episodes across three domestic models (`DeepSeek-V4.1-Flash`, `GLM-5.3`, `Kimi-K3.2`), explicitly surfacing the model–ecosystem interaction (`+1.93` to `+8.98`) and bounding all claims in Section 7.
- **R1.3 (Reliability of interpretive scores):** Added provenance mapping (Table 2), non-imputation audit, and the 15-episode blind human reliability study (`E01–E15` on `M3, M6, M9, M10`; Section 4.2).

### Reviewer 2 (R2)
- **R2.1 (Ordinal-scale arithmetic & composite sensitivity):** Added explicit measurement-scale caveats citing Stevens (1946), Liddell & Kruschke (2018), and Jacobs & Wallach (2021); foregrounded `M1–M10` individual indicators (Table 4, Fig. 2) and verified invariance across additive, uniform-scaled, observed-support, and threshold-shifted variants (Fig. 4B, Appendix B).
- **R2.2 (Preserve strong conceptual framing & trim 15–20% length):** Restored the exact conceptual anchors you highlighted (*"internal model knowledge cannot make an inaccessible external source accessible"* and *"availability profile with an evidence trail"* in Section 1), condensed the 3-page matrix to Fig. 5, trimmed the 6 design figures to 2, and compressed total length by >20% while removing nominalized phrasing.
- **R2.3 (Literature on LLM self-calibration, LLM-as-judge, IRR, and debugging foraging):** Integrated Kadavath et al. (2022), Xiong et al. (2024), Zheng et al. (2023), Panickssery et al. (2024), McDonald et al. (2019), Krippendorff (2018), Lawrance et al. (2013), Wobbrock & Kientz (2016), and Howard (2024, `/llms.txt`).

### Reviewer 3 (R3)
- **R3.1 (Distinguishing source quality vs. hosting/tool barriers):** Added the official hosting-surface breakdown (Section 5.2, Fig. 3), separating vendor web portals (~95% of official fetches) from official GitCode/GitHub/Gitee repositories (~5%) and uncovering the 32.8% vs. 1.9% title-shell cliff.
- **R3.2 (Unverified practitioner benefits & design illustrations):** Scoped all practitioner use cases and Figs. 6–7 explicitly as potential, unevaluated applications (Sections 1, 6, and 7), positioning the paper cleanly as an exploratory diagnostic method and empirical study.
- **R3.3 (Transparency of missing/unresolved cells):** Documented our strict non-imputation rule and full status ledger (1,499 scored, 21 N/A, 28 insufficient evidence, 12 audited unresolved = 0.77%) in Section 4.2 and the supplement.

We thank the committee again for helping us make this revision substantially stronger, tighter, and more transparent.
