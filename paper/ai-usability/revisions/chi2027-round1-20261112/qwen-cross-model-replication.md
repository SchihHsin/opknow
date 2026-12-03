# Full-Corpus Cross-Model Replication Check (`Qwen3.8-Flash`, N = 156)

Independent full-corpus replication of all 156 frozen episodes using a publicly named model from a separate vendor (`Qwen3.8-Flash`) under the identical single-point rubric and audit skill.

## 1. Per-Indicator Agreement: Primary (`workflow-v1-m4-revised`) vs. `Qwen3.8-Flash` (156 Episodes)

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

- **M4 (Source version clarity):** CANN `3.31` vs. CUDA `3.46`, paired `Δ = +0.15` (near-parity, consistent with primary `-0.15`).
- **Primary `M11_ext` (strict, 47 matched pairs):** CANN `58.63` vs. CUDA `64.48`, paired `Δ = +5.85`, episode 95% CI `[+1.01, +10.56]`, task-clustered 95% CI `[+0.35, +10.97]` (both CIs strictly exclude zero).
- **Per-model gradient on `M11_ext`:** DeepSeek-V4.1-Flash `+3.08` (`n=19`) < GLM-5.3 `+4.94` (`n=12`) < Kimi-K3.2 `+9.83` (`n=16`), matching the primary ordering (`+1.22 < +4.81 < +10.36`).
- **Sensitivity checks:** Uniform `(s-1)/4` zero-anchoring yields `+6.73` (episode CI `[+0.60, +12.65]`, clustered `[-0.10, +12.94]`); observed-support `M11_ext,obs` (`n=62`) yields `+5.91` (episode CI `[+0.97, +10.89]`, clustered `[-0.32, +12.11]`).
