# Full-Corpus Cross-Model Replication Check (`Qwen3.8-Flash`, N = 156)

Independent full-corpus replication of all 156 frozen episodes using a publicly named model from a separate vendor (`Qwen3.8-Flash`) under the identical single-point rubric and audit skill.

## 1. Per-Indicator Agreement: Primary Frozen Dataset vs. `Qwen3.8-Flash` (156 Episodes)

| Indicator | Paired n | Exact | Within-1 | Mean Bias (Qwen − Primary) | Interval α |
|---|--:|--:|--:|--:|--:|
| **M1** | 154 | 100.0% | 100.0% | +0.000 | 1.000 |
| **M2** | 153 | 100.0% | 100.0% | +0.000 | 1.000 |
| **M3** | 156 | 63.5% | 99.4% | +0.000 | 0.586 |
| **M4** | 150 | 72.7% | 84.0% | +0.393 | 0.389 |
| **M5** | 149 | 100.0% | 100.0% | +0.000 | 1.000 |
| **M6** | 136 | 100.0% | 100.0% | +0.000 | 1.000 |
| **M7** | 156 | 64.1% | 93.6% | +0.173 | 0.220 |
| **M8** | 156 | 100.0% | 100.0% | +0.000 | 1.000 |
| **M9** | 150 | 30.7% | 86.0% | +0.753 | -0.076 |
| **M10** | 148 | 98.0% | 100.0% | -0.007 | 0.966 |

## 2. Headline Empirical Conclusions on 24 Primary Operational Tasks (N = 144)

All numbers below are directly reproducible from the archived supplement table via:
```bash
python3 analysis/m11_3model_analysis.py --input data/qwen-replication-results-156.json --out-prefix analysis/m11-qwen-analysis
```

- **M4 (Source version clarity):** CANN `3.31` vs. CUDA `3.46`, paired `Δ = +0.15` (no statistically distinguishable advantage for either ecosystem, consistent with primary `-0.15`).
- **Primary `M11_ext` (strict, 47 matched pairs):** CANN `58.63` vs. CUDA `64.48`, paired `Δ = +5.85`, episode 95% CI `[+0.95, +10.58]`, task-clustered 95% CI `[+0.50, +11.07]` (33 CUDA / 14 CANN wins; both CIs strictly exclude zero).
- **Per-model gradient on `M11_ext`:** DeepSeek-V4.1-Flash `+3.08` (`n=19`) < GLM-5.3 `+4.94` (`n=12`) < Kimi-K3.2 `+9.83` (`n=16`), matching the primary ordering (`+1.22 < +4.81 < +10.36`).
- **Sensitivity checks (from `m11_3model_analysis.py`):**
  - Uniform `(s-1)/4` zero-anchoring (`n=47`): `+6.73`, episode 95% CI `[+0.56, +12.65]`, task-clustered 95% CI `[+0.14, +13.06]` (both exclude zero).
  - Equal-weight additive (`n=47`): `+5.32`, episode 95% CI `[+2.16, +8.55]`, task-clustered 95% CI `[+1.48, +9.32]` (both exclude zero).
  - Observed-support `m11_ext_obs_sec0` (`n=49`): `+4.66`, episode 95% CI `[-0.52, +9.65]`, task-clustered 95% CI `[-0.94, +10.14]` (2 operational `M6` cells with `no_third_party_material=true` carry `not_applicable` and map `SEC = 0`, while the remaining 17 non-scored operational `M6` cells carry `needs_review` and are intentionally never imputed to zero).
  - Coefficient-half (`+5.22`, clCI `[-0.14, +10.34]`) and coefficient-zero (`+4.52`, clCI `[-1.02, +9.88]`) remain positive with wider clustered intervals touching zero; coefficient-double (`+6.92`, clCI `[+1.13, +12.81]`) excludes zero.

## 3. Scope Boundary of the `M6` Replication Check

In the `Qwen3.8-Flash` rescore, `M6` evaluations operated over the frozen per-claim support/contradiction verdicts archived in each episode packet (yielding 136/136 exact agreement on scored `M6` cells). Consequently, the Qwen `M6` check verifies deterministic rubric-mapping consistency given frozen claim verdicts rather than independent from-scratch claim extraction and corroboration; end-to-end independent human verification of `M6` is provided by the two-evaluator blind human audit (`irr/irr-final-report.md`).
