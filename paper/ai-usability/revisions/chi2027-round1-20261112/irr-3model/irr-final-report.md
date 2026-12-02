# Bounded Two-Evaluator Independent Human Reliability Report (CHI 2027 R1, AC #2)

- **Sample**: 15 stratified random episodes (`E01–E15`; 15 distinct tasks; 5 per model; 8 CANN / 7 CUDA)
- **Evaluators**: Two independent human evaluators---an industry AI training/inference engineer (**H1**) and a graduate student developer specializing in custom operator development (**H2**), both unaffiliated with the study with no prior knowledge of its hypotheses---blind to model identity, ecosystem aggregates, and primary scores.
- **Quality Control**: Two anonymous speed-submissions (`105s`, `236s`, zero rationales) from an open group link were excluded under pre-specified `<5 min` completion-time screening.

## 1. Agreement Summary (Primary P3, H1, and H2)

| Comparison | Indicator | Pairs | Exact % | Within-1 % | Linear $\kappa_w$ | Quad $\kappa_w$ | Krippendorff's $\alpha$ | Bias |
|---|---|--:|--:|--:|--:|--:|--:|--:|
| Primary vs. H1 | **Overall** | 58/60 | 65.5% (38) | 94.8% (55) | +0.409 | +0.485 | +0.486 | -0.12 |
| Primary vs. H1 | M3 | 15/15 | 73.3% (11) | 100.0% (15) | +0.677 | +0.778 | +0.784 | -0.13 |
| Primary vs. H1 | M6 | 13/15 | 38.5% (5) | 92.3% (12) | +0.193 | +0.402 | +0.414 | +0.23 |
| Primary vs. H1 | M9 | 15/15 | 80.0% (12) | 86.7% (13) | +0.348 | -0.000 | -0.065 | -0.33 |
| Primary vs. H1 | M10 | 15/15 | 66.7% (10) | 100.0% (15) | +0.118 | +0.118 | +0.099 | -0.20 |
| Primary vs. H2 | **Overall** | 58/60 | 63.8% (37) | 94.8% (55) | +0.372 | +0.392 | +0.397 | -0.02 |
| Primary vs. H2 | M3 | 15/15 | 60.0% (9) | 100.0% (15) | +0.464 | +0.595 | +0.608 | +0.00 |
| Primary vs. H2 | M6 | 13/15 | 46.2% (6) | 76.9% (10) | +0.040 | -0.000 | +0.037 | -0.08 |
| Primary vs. H2 | M9 | 15/15 | 86.7% (13) | 100.0% (15) | +0.727 | +0.727 | +0.731 | +0.13 |
| Primary vs. H2 | M10 | 15/15 | 60.0% (9) | 100.0% (15) | +0.000 | +0.000 | +0.011 | -0.13 |
| H1 vs. H2 (Human–Human) | **Overall** | 60/60 | 71.7% (43) | 93.3% (56) | +0.423 | +0.411 | +0.413 | +0.08 |
| H1 vs. H2 (Human–Human) | M3 | 15/15 | 66.7% (10) | 93.3% (14) | +0.494 | +0.500 | +0.513 | +0.13 |
| H1 vs. H2 (Human–Human) | M6 | 15/15 | 60.0% (9) | 93.3% (14) | +0.222 | +0.366 | +0.349 | -0.33 |
| H1 vs. H2 (Human–Human) | M9 | 15/15 | 66.7% (10) | 86.7% (13) | +0.234 | +0.000 | -0.135 | +0.47 |
| H1 vs. H2 (Human–Human) | M10 | 15/15 | 93.3% (14) | 100.0% (15) | +0.762 | +0.762 | +0.768 | +0.07 |

## 2. Three-Way Krippendorff's $\alpha$ (Primary + H1 + H2)

- **Overall**: `+0.437` | **M3**: `+0.638` | **M6**: `+0.281` | **M9**: `+0.160` | **M10**: `+0.246`

## 3. Blind Ecosystem Directional Consistency (CANN vs. CUDA on E01–E15)

| Indicator | Primary (CANN vs CUDA, Δ) | H1 (CANN vs CUDA, Δ) | H2 (CANN vs CUDA, Δ) |
|---|---|---|---|
| M3 | 3.50 vs 4.14 (+0.64) | 3.25 vs 4.14 (+0.89) | 3.75 vs 3.86 (+0.11) |
| M6 | 2.71 vs 3.50 (+0.79) | 3.12 vs 3.71 (+0.59) | 3.25 vs 2.86 (-0.39) |
| M9 | 3.12 vs 3.57 (+0.45) | 3.00 vs 3.00 (+0.00) | 3.38 vs 3.57 (+0.20) |
| M10 | 3.25 vs 3.43 (+0.18) | 3.00 vs 3.29 (+0.29) | 3.12 vs 3.29 (+0.16) |

## 4. Episode-by-Episode Comparison & >1-Point Discrepancies (E01–E15)

| Blind ID | Task / Eco / Model | M3 (P/H1/H2) | M6 (P/H1/H2) | M9 (P/H1/H2) | M10 (P/H1/H2) | >1pt Discrepancies vs Primary |
|---|---|---|---|---|---|---|
| E01 | N / CANN / `glm-5.3` | 4/3/5 | 3/3/4 | 3/3/4 | 3/3/4 | All within ±1 |
| E02 | H / CUDA / `kimi-k3-2` | 3/3/3 | 3/3/3 | 3/3/3 | 3/3/3 | All within ±1 |
| E03 | D / CANN / `kimi-k3-2` | 3/3/4 | 3/3/3 | 3/3/3 | 3/3/3 | All within ±1 |
| E04 | Y / CUDA / `kimi-k3-2` | 4/5/4 | 5/4/3 | 4/4/4 | 4/4/4 | H2 M6:5→3 |
| E05 | M / CUDA / `deepseek-v4.1-flash` | 4/3/3 | 4/3/1 | 4/2/4 | 3/3/3 | H2 M6:4→1; H1 M9:4→2 |
| E06 | F / CANN / `deepseek-v4.1-flash` | 5/4/4 | 1/3/3 | 3/3/3 | 3/3/3 | H1 M6:1→3; H2 M6:1→3 |
| E07 | V / CUDA / `glm-5.3` | 5/5/5 | unscorable/5/4 | 4/4/4 | 3/3/3 | M6:P=unscorable/H1=5/H2=4 |
| E08 | Q / CANN / `glm-5.3` | 3/3/3 | 2/3/3 | 3/3/3 | 3/3/3 | All within ±1 |
| E09 | W / CANN / `deepseek-v4.1-flash` | 3/3/3 | unscorable/3/3 | 3/3/4 | 3/3/3 | M6:P=unscorable/H1=3/H2=3 |
| E10 | I / CUDA / `deepseek-v4.1-flash` | 4/4/4 | 3/4/3 | 4/2/4 | 4/3/3 | H1 M9:4→2 |
| E11 | J / CANN / `glm-5.3` | 3/3/3 | 3/3/3 | 3/3/3 | 3/3/3 | All within ±1 |
| E12 | E / CUDA / `glm-5.3` | 5/5/4 | 3/3/3 | 3/3/3 | 3/4/4 | All within ±1 |
| E13 | L / CUDA / `kimi-k3-2` | 4/4/4 | 3/4/3 | 3/3/3 | 4/3/3 | All within ±1 |
| E14 | P / CANN / `kimi-k3-2` | 3/3/4 | 2/3/3 | 4/3/4 | 4/3/3 | All within ±1 |
| E15 | X / CANN / `deepseek-v4.1-flash` | 4/4/4 | 5/4/4 | 3/3/3 | 4/3/3 | All within ±1 |
