#!/usr/bin/env python3
"""Generate 4 publication-grade ACM CHI figures for the 3-model R1 revision.

Reads frozen JSON outputs:
  - m11-3model-analysis.json
  - m2-hosting-surface-analysis.json
  - workflow-v1/consolidated/results.json (for exact M8 score distribution)
  - paper/ai-usability/data/tasks.json (canonical English task names)

Outputs both vector PDF and 300-DPI PNG into figures-3model/.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

REVISION_DIR = Path(__file__).resolve().parent
PAPER_DIR = REVISION_DIR.parents[1]
OUT_DIR = REVISION_DIR / "figures-3model"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ANALYSIS_JSON = REVISION_DIR / "m11-3model-analysis.json"
M2_SURF_JSON = REVISION_DIR / "m2-hosting-surface-analysis.json"
RESULTS_JSON = (
    PAPER_DIR
    / "revisions"
    / "scoring-point-rules-20260922"
    / "reassessment"
    / "workflow-v1-m4-revised"
    / "consolidated"
    / "results.json"
)
TASKS_JSON = PAPER_DIR / "data" / "tasks.json"

# Colorblind-safe academic palette
C_CANN = "#D95F02"       # Warm terracotta orange
C_CANN_LIGHT = "#F4A582"
C_CUDA = "#1F78B4"       # Deep ocean blue
C_CUDA_LIGHT = "#92C5DE"
C_DARK = "#1E293B"
C_MUTED = "#64748B"
C_GRID = "#E2E8F0"
C_BG_BAND = "#F8FAFC"

MODEL_STYLE = {
    "deepseek-v4.1-flash": dict(label="DeepSeek-V4.1-Flash", marker="o", color="#0F766E"),
    "glm-5.3": dict(label="GLM-5.3", marker="s", color="#7C3AED"),
    "kimi-k3-2": dict(label="Kimi-K3.2", marker="^", color="#B45309"),
}


def setup_style():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 7.8,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#E2E8F0",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.dpi": 150,
    })


def save_fig(fig: plt.Figure, stem: str):
    fig.savefig(OUT_DIR / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(OUT_DIR / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def plot_fig1_indicator_forest(analysis: dict):
    """Fig 1: M1-M10 Paired Difference Forest Plot (CUDA - CANN) with 95% CI & 3-model markers."""
    ind_meta = [
        ("M1", "M1  Official discoverability", "Official"),
        ("M2", "M2  Official fetchability", "Official"),
        ("M3", "M3  Official body detail", "Official"),
        ("M4", "M4  Source version clarity", "Official"),
        ("M5", "M5  Secondary richness", "Secondary"),
        ("M6", "M6  Secondary reliability", "Secondary"),
        ("M7", "M7  Model prior (separate)", "Process"),
        ("M8", "M8  Retrieval efficiency", "Process"),
        ("M9", "M9  Response version lock", "Response"),
        ("M10", "M10 Response actionability", "Response"),
    ]
    ind_res = analysis["indicator_results_main144"]

    fig, ax = plt.subplots(figsize=(7.2, 4.7))
    n = len(ind_meta)
    ys = np.arange(n)[::-1]

    # Subtle alternating group shading
    group_spans = [
        (9.45, 5.55, "#F8FAFC", "Official\n(M1–M4)"),
        (5.45, 3.55, "#FFFFFF", "Secondary\n(M5–M6)"),
        (3.45, 1.55, "#F8FAFC", "Prior & Cost\n(M7–M8)"),
        (1.45, -0.45, "#FFFFFF", "Response\n(M9–M10)"),
    ]
    for y_hi, y_lo, col, _ in group_spans:
        ax.axhspan(y_lo, y_hi, color=col, zorder=0)

    ax.axvline(0, color="#475569", linestyle="--", linewidth=1.0, zorder=1)
    ax.grid(axis="x", color=C_GRID, linewidth=0.6, zorder=0)

    for idx, (m, label, _) in enumerate(ind_meta):
        y = ys[idx]
        ir = ind_res[m]
        ep = ir["episode_paired"]
        diff = ep["diff_mean"]
        lo, hi = ep["ci95_lo"], ep["ci95_hi"]
        sig = (lo > 0) or (hi < 0)

        col = C_CUDA if (sig and diff > 0) else (C_CANN if (sig and diff < 0) else C_MUTED)
        lw = 2.0 if sig else 1.3
        ms = 6.5 if sig else 5.2

        # 95% CI bar + pooled paired mean
        ax.plot([lo, hi], [y, y], color=col, linewidth=lw, solid_capstyle="round", zorder=3)
        ax.plot(diff, y, marker="o", markersize=ms, color=col, markeredgecolor="white", markeredgewidth=0.7, zorder=4)

        # Per-model markers slightly offset vertically
        offsets = {"deepseek-v4.1-flash": 0.24, "glm-5.3": 0.0, "kimi-k3-2": -0.24}
        for mdl, st in MODEL_STYLE.items():
            mdiff = ir["per_model"][mdl]["paired"]["diff_mean"]
            ax.plot(
                mdiff,
                y + offsets[mdl],
                marker=st["marker"],
                markersize=4.0,
                color=st["color"],
                alpha=0.78,
                markeredgewidth=0.4,
                markeredgecolor="white",
                zorder=5,
            )

        # Right-hand annotation: Δ and raw means
        cm = ir["cann_pooled"]["mean"]
        um = ir["cuda_pooled"]["mean"]
        star = "*" if sig else ""
        txt = f"{diff:+.2f}{star}  ({cm:.2f} vs {um:.2f})"
        ax.text(
            1.05,
            y,
            txt,
            va="center",
            ha="left",
            fontsize=7.6,
            fontweight="bold" if sig else "normal",
            color=C_DARK if sig else C_MUTED,
        )

    ax.set_yticks(ys)
    ax.set_yticklabels([x[1] for x in ind_meta], fontsize=8.2)
    ax.set_xlim(-0.85, 1.02)
    ax.set_ylim(-0.6, n - 0.35)
    ax.set_xlabel("Paired Difference  Δ = CUDA − CANN  (1–5 ordinal scale; 95% Bootstrap CI)")

    # Direction cues at top
    ax.text(-0.42, n - 0.12, "← CANN higher", ha="center", va="bottom", fontsize=7.6, color=C_CANN, fontweight="bold")
    ax.text(0.48, n - 0.12, "CUDA higher →", ha="center", va="bottom", fontsize=7.6, color=C_CUDA, fontweight="bold")
    ax.text(1.05, n - 0.12, "Δ  (CANN vs CUDA)", ha="left", va="bottom", fontsize=7.5, color=C_DARK, fontweight="bold")

    # Legend at bottom
    handles = [
        plt.Line2D([0], [0], marker="o", color=C_CUDA, markersize=6, lw=2, label="CUDA higher (95% CI excl. 0)"),
        plt.Line2D([0], [0], marker="o", color=C_CANN, markersize=6, lw=2, label="CANN higher (95% CI excl. 0)"),
        plt.Line2D([0], [0], marker="o", color=C_MUTED, markersize=5.2, lw=1.3, label="95% CI spans 0"),
    ] + [
        plt.Line2D([0], [0], marker=st["marker"], color="none", markerfacecolor=st["color"], markersize=5, label=st["label"])
        for st in MODEL_STYLE.values()
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.56, -0.14), ncol=3, columnspacing=1.1, handletextpad=0.4)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Individual Indicator Profiles Across Three Distinct Retrieval-Capable LLMs (24 Operational Tasks, N = 144)", pad=18, loc="left")

    fig.subplots_adjust(right=0.76)
    save_fig(fig, "fig1_indicator_forest")


def plot_fig2_m2_bimodal_m8_cost(m2_surf: dict, results_raw: dict):
    """Fig 2: (A) Official Web Portal M2 Bimodal Cliff vs (B) M8 Retrieval Efficiency Distribution."""
    cann_dist = m2_surf["by_ecosystem_surface"]["cann__official_web_portal"]["dist"]
    cuda_dist = m2_surf["by_ecosystem_surface"]["cuda__official_web_portal"]["dist"]
    cann_n = m2_surf["by_ecosystem_surface"]["cann__official_web_portal"]["n"]
    cuda_n = m2_surf["by_ecosystem_surface"]["cuda__official_web_portal"]["n"]
    cann_mean = m2_surf["by_ecosystem_surface"]["cann__official_web_portal"]["mean"]
    cuda_mean = m2_surf["by_ecosystem_surface"]["cuda__official_web_portal"]["mean"]

    scores = [1, 2, 3, 4, 5]
    cann_pct = [100.0 * cann_dist[str(s)] / cann_n for s in scores]
    cuda_pct = [100.0 * cuda_dist[str(s)] / cuda_n for s in scores]

    # Compute M8 distribution on 24 primary operational tasks (N = 144: 72 CANN / 72 CUDA)
    main_rows = [r for r in results_raw["rows"] if r["task"] not in ("G", "Z")]
    m8_cann_vals = [int(round(r["metrics"]["M8"]["score"])) for r in main_rows if r["ecosystem"] == "cann"]
    m8_cuda_vals = [int(round(r["metrics"]["M8"]["score"])) for r in main_rows if r["ecosystem"] == "cuda"]
    m8_cann = Counter(m8_cann_vals)
    m8_cuda = Counter(m8_cuda_vals)
    m8_cann_pct = [100.0 * m8_cann[s] / len(m8_cann_vals) for s in scores]
    m8_cuda_pct = [100.0 * m8_cuda[s] / len(m8_cuda_vals) for s in scores]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.35), gridspec_kw={"width_ratios": [1.15, 1.0]})

    x = np.arange(len(scores))
    w = 0.36

    # Panel A: M2 Official Web Portal
    b1 = ax1.bar(x - w / 2, cann_pct, width=w, color=C_CANN, label=f"CANN portal (n={cann_n}, μ={cann_mean:.2f})", edgecolor="white", linewidth=0.5, zorder=3)
    b2 = ax1.bar(x + w / 2, cuda_pct, width=w, color=C_CUDA, label=f"CUDA portal (n={cuda_n}, μ={cuda_mean:.2f})", edgecolor="white", linewidth=0.5, zorder=3)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            if h >= 1.5:
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 1.1, f"{h:.1f}%", ha="center", va="bottom", fontsize=6.8, color=C_DARK)

    ratio = cann_pct[1] / cuda_pct[1] if cuda_pct[1] > 0 else 0.0
    ax1.annotate(
        f"Title-shell cliff:\n{cann_pct[1]:.1f}% vs. {cuda_pct[1]:.1f}% ({ratio:.1f}×)",
        xy=(1 - w / 2, cann_pct[1] + 4.2),
        xytext=(2.35, 45.5),
        fontsize=7.3,
        fontweight="bold",
        color="#9A3412",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFF7ED", edgecolor=C_CANN, lw=0.8),
        arrowprops=dict(arrowstyle="->", color=C_CANN, lw=1.0, connectionstyle="arc3,rad=0.18"),
        zorder=5,
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(["1\nError/\nBlocked", "2\nTitle\nShell", "3\nExcerpt/\nSummary", "4\nBody w/\nDefect", "5\nDirect Body\n(No Defect)"], fontsize=7.2)
    ax1.set_ylabel("Share of Official Web-Portal Fetches (%)")
    ax1.set_ylim(0, 68)
    ax1.grid(axis="y", color=C_GRID, linewidth=0.6, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(A) Official Web-Portal Fetchability (M2)", loc="left", pad=8)
    ax1.legend(loc="upper left", fontsize=7.2, framealpha=0.95)

    # Panel B: M8 Retrieval Efficiency
    b3 = ax2.bar(x - w / 2, m8_cann_pct, width=w, color=C_CANN, label=f"CANN (n={len(m8_cann_vals)}, μ={np.mean(m8_cann_vals):.2f})", edgecolor="white", linewidth=0.5, zorder=3)
    b4 = ax2.bar(x + w / 2, m8_cuda_pct, width=w, color=C_CUDA, label=f"CUDA (n={len(m8_cuda_vals)}, μ={np.mean(m8_cuda_vals):.2f})", edgecolor="white", linewidth=0.5, zorder=3)

    for bars in (b3, b4):
        for bar in bars:
            h = bar.get_height()
            if h >= 1.5:
                ax2.text(bar.get_x() + bar.get_width() / 2, h + 1.4, f"{h:.0f}%", ha="center", va="bottom", fontsize=6.8, color=C_DARK)

    ax2.annotate(
        f"High dispatch load:\n{m8_cann_pct[0]:.0f}% of CANN runs hit\nhighest cost (M8 = 1)",
        xy=(0 - w / 2 + 0.16, m8_cann_pct[0] - 4.0),
        xytext=(2.55, 53),
        fontsize=7.3,
        color=C_DARK,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor="#94A3B8", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=C_MUTED, lw=1.0, connectionstyle="arc3,rad=0.14"),
        zorder=5,
    )

    ax2.set_xticks(x)
    ax2.set_xticklabels(["1\nHighest\nCost", "2", "3", "4", "5\nLowest\nCost"], fontsize=7.4)
    ax2.set_ylabel("Share of Episodes (%)")
    ax2.set_ylim(0, 96)
    ax2.grid(axis="y", color=C_GRID, linewidth=0.6, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("(B) Retrieval Efficiency Distribution (M8)", loc="left", pad=8)
    ax2.legend(loc="upper right", fontsize=7.2, framealpha=0.95)

    fig.tight_layout(w_pad=1.6)
    save_fig(fig, "fig2_m2_bimodal_m8_cost")


def plot_fig3_m11_models_sensitivity(analysis: dict):
    """Fig 3: (A) Per-Model Paired M11_ext + (B) 8-Variant Composite Sensitivity Forest Plot."""
    sens = analysis["sensitivity_results_main144"]
    prim = sens["primary_m11_ext"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.55), gridspec_kw={"width_ratios": [1.0, 1.25]})

    # Panel A: Per-Model Paired M11_ext
    mdls = ["deepseek-v4.1-flash", "glm-5.3", "kimi-k3-2"]
    mlbls = [
        f"DeepSeek-\nV4.1-Flash\n(n={prim['per_model']['deepseek-v4.1-flash']['paired']['n_pairs']})",
        f"GLM-5.3\n\n(n={prim['per_model']['glm-5.3']['paired']['n_pairs']})",
        f"Kimi-K3.2\n\n(n={prim['per_model']['kimi-k3-2']['paired']['n_pairs']})",
    ]
    cann_m = [prim["per_model"][m]["paired"]["cann_mean"] for m in mdls]
    cuda_m = [prim["per_model"][m]["paired"]["cuda_mean"] for m in mdls]
    diffs = [prim["per_model"][m]["paired"]["diff_mean"] for m in mdls]
    sigs = [prim["per_model"][m]["paired"]["ci95_lo"] > 0 for m in mdls]

    x = np.arange(len(mdls))
    w = 0.34
    b1 = ax1.bar(x - w / 2, cann_m, width=w, color=C_CANN, label="CANN", edgecolor="white", zorder=3)
    b2 = ax1.bar(x + w / 2, cuda_m, width=w, color=C_CUDA, label="CUDA", edgecolor="white", zorder=3)

    for i in range(len(mdls)):
        ax1.text(x[i] - w / 2, cann_m[i] + 1.0, f"{cann_m[i]:.1f}", ha="center", va="bottom", fontsize=7.2, color=C_DARK)
        ax1.text(x[i] + w / 2, cuda_m[i] + 1.0, f"{cuda_m[i]:.1f}", ha="center", va="bottom", fontsize=7.2, color=C_DARK)
        top = max(cann_m[i], cuda_m[i]) + 6.8
        star = "*" if sigs[i] else ""
        ax1.text(
            x[i],
            top,
            f"Δ={diffs[i]:+.2f}{star}",
            ha="center",
            va="bottom",
            fontsize=7.6,
            fontweight="bold" if sigs[i] else "normal",
            color=C_CUDA if sigs[i] else C_MUTED,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#EFF6FF" if sigs[i] else "#F8FAFC", edgecolor=C_CUDA if sigs[i] else "#CBD5E1", lw=0.7),
        )

    ax1.set_xticks(x)
    ax1.set_xticklabels(mlbls, fontsize=7.6)
    ax1.set_ylabel("Primary External Composite  M11_ext (0–100)")
    ax1.set_ylim(0, 84)
    ax1.grid(axis="y", color=C_GRID, linewidth=0.6, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(A) Cross-Model Variation on M11_ext", loc="left", pad=8)
    ax1.legend(loc="lower right", fontsize=7.5)

    # Panel B: 8-Variant Sensitivity Forest Plot
    obs_n = sens["m11_ext_obs_sec0"]["episode_paired"]["n_pairs"]
    variants = [
        ("primary_m11_ext", "Primary M11_ext (no M7, M1→0)"),
        ("m11_ext_obs_sec0", f"Observed-support (SEC=0, n={obs_n})"),
        ("equal_weight_additive", "Equal-weight additive (0–100)"),
        ("uniform_01_m11_ext", "Uniform (s−1)/4 scaling"),
        ("coeff_half_a15_b05", "Half penalties (a=0.15, b=0.05)"),
        ("coeff_double_a60_b20", "Double penalties (a=0.60, b=0.20)"),
        ("coeff_zero_a00_b00", "No M4/M8 penalty (a=0, b=0)"),
        ("legacy_m11_with_m7", "Legacy M11 (incl. M7, M1/5)"),
    ]
    ys = np.arange(len(variants))[::-1]
    ax2.axvline(0, color="#475569", linestyle="--", linewidth=0.9, zorder=1)
    ax2.grid(axis="x", color=C_GRID, linewidth=0.6, zorder=0)

    for i, (key, vlabel) in enumerate(variants):
        y = ys[i]
        ep = sens[key]["episode_paired"]
        d, lo, hi = ep["diff_mean"], ep["ci95_lo"], ep["ci95_hi"]
        is_prim = key == "primary_m11_ext"
        is_leg = key == "legacy_m11_with_m7"
        col = C_CUDA if is_prim else (C_MUTED if is_leg else "#334155")
        lw = 2.4 if is_prim else 1.4
        ms = 6.5 if is_prim else 4.8

        if is_prim:
            ax2.axhspan(y - 0.42, y + 0.42, color="#EFF6FF", zorder=0)
        ax2.plot([lo, hi], [y, y], color=col, lw=lw, solid_capstyle="round", zorder=3)
        ax2.plot(d, y, marker="D" if is_prim else "o", markersize=ms, color=col, markeredgecolor="white", markeredgewidth=0.6, zorder=4)
        ax2.text(hi + 0.35, y, f"{d:+.2f}", va="center", ha="left", fontsize=7.3, fontweight="bold" if is_prim else "normal", color=col)

    ax2.set_yticks(ys)
    ax2.set_yticklabels([v[1] for v in variants], fontsize=7.5)
    ax2.set_xlim(-1.2, 13.6)
    ax2.set_ylim(-0.6, len(variants) - 0.4)
    ax2.set_xlabel("Paired Δ = CUDA − CANN  (95% Bootstrap CI)")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("(B) Composite Formulation Sensitivity (8 Variants)", loc="left", pad=8)

    fig.tight_layout(w_pad=1.4)
    save_fig(fig, "fig3_m11_models_sensitivity")


def plot_fig4_task_dumbbell(analysis: dict, tasks_raw: list[dict]):
    """Fig 4: 26-Task Diagnostic Dumbbell Plot (strict model-matched pairs on M11_ext)."""
    tname = {t["task_id"]: t["name_en"] for t in tasks_raw}
    rows = analysis["task_table_all26"]

    main_rows = [r for r in rows if r["task"] not in ("G", "Z")]
    g_row = [r for r in rows if r["task"] == "G"][0]
    z_row = [r for r in rows if r["task"] == "Z"][0]

    # Sort main 24 operational tasks by strict model-matched diff descending; unpaired (A, C) right above divider
    scored_main = [r for r in main_rows if r["diff_m11_ext"] is not None]
    unpaired_main = [r for r in main_rows if r["diff_m11_ext"] is None]
    scored_main.sort(key=lambda r: r["diff_m11_ext"], reverse=True)
    ordered = scored_main + unpaired_main + [g_row, z_row]

    fig, ax = plt.subplots(figsize=(7.3, 7.0))
    n = len(ordered)
    ys = []
    for i, r in enumerate(ordered):
        if r["task"] == "G":
            y = 0.2
        elif r["task"] == "Z":
            y = -0.8
        else:
            y = (n - 1 - i) + 0.35
        ys.append(y)

    # Dashed divider above G & Z
    ax.axhline(1.25, color="#94A3B8", linestyle="--", linewidth=0.9, zorder=1)
    ax.text(30.5, 1.38, "Separate non-primary tasks: G (ROCm/HIP migration) & Z (conceptual control)", fontsize=7.0, color=C_MUTED, style="italic")

    ax.grid(axis="x", color=C_GRID, linewidth=0.6, zorder=0)

    SHORT_LABELS = {
        "T": "Dynamic-batch & dynamic-shape inference",
        "V": "Overlapping compute & data transfers",
        "O": "Operator registration & integration",
        "W": "Multi-device communication tuning",
        "L": "Operator numerical-accuracy diagnosis",
        "U": "Memory-access & occupancy tuning",
        "J": "Installation & environment variables",
        "G": "Porting CUDA/PyTorch to CANN / ROCm",
    }
    ylabels = []
    for y, r in zip(ys, ordered):
        t = r["task"]
        short_name = SHORT_LABELS.get(t, tname.get(t, ""))
        pn = r["paired_n"]
        ylabels.append(f"{t}  {short_name} (n={pn})")

        cm = r["cann_m11_ext"]
        um = r["cuda_m11_ext"]
        diff = r["diff_m11_ext"]

        if cm is not None and um is not None:
            seg_col = C_CUDA_LIGHT if diff >= 0 else C_CANN_LIGHT
            ax.plot([cm, um], [y, y], color=seg_col, linewidth=2.6, zorder=2, solid_capstyle="round")
            ax.plot(cm, y, marker="o", markersize=5.8, color=C_CANN, markeredgecolor="white", markeredgewidth=0.6, zorder=4)
            ax.plot(um, y, marker="o", markersize=5.8, color=C_CUDA, markeredgecolor="white", markeredgewidth=0.6, zorder=4)

        if diff is not None:
            col = C_CUDA if diff > 2.0 else (C_CANN if diff < -2.0 else C_MUTED)
            ax.text(85.2, y, f"{diff:+5.1f}", va="center", ha="left", fontsize=7.4, fontweight="bold" if abs(diff) >= 8 else "normal", color=col)
        else:
            ax.text(85.2, y, "  —*", va="center", ha="left", fontsize=7.4, color=C_MUTED)

    ax.set_yticks(ys)
    ax.set_yticklabels(ylabels, fontsize=7.4)
    ax.set_xlim(28, 84)
    ax.set_ylim(-1.4, n + 0.1)
    ax.set_xlabel("Model-Matched Task-Mean External Availability Index  M11_ext  (0–100)")
    ax.text(85.2, n + 0.2, "Δ (CUDA−CANN)", ha="left", va="bottom", fontsize=7.4, fontweight="bold", color=C_DARK)

    handles = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=C_CANN, markersize=6.2, label="CANN matched mean"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=C_CUDA, markersize=6.2, label="CUDA matched mean"),
        plt.Line2D([0], [0], color=C_CUDA_LIGHT, lw=2.6, label="CUDA higher"),
        plt.Line2D([0], [0], color=C_CANN_LIGHT, lw=2.6, label="CANN higher"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=4, fontsize=7.5, columnspacing=1.0, handletextpad=0.4)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Task-Level External Availability (24 Operational Tasks + Separate G & Z)", loc="left", pad=24)

    fig.subplots_adjust(right=0.86)
    save_fig(fig, "fig4_task_dumbbell")


def main():
    setup_style()
    analysis = json.loads(ANALYSIS_JSON.read_text(encoding="utf-8"))
    m2_surf = json.loads(M2_SURF_JSON.read_text(encoding="utf-8"))
    results_raw = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    tasks_raw = json.loads(TASKS_JSON.read_text(encoding="utf-8"))

    plot_fig1_indicator_forest(analysis)
    plot_fig2_m2_bimodal_m8_cost(m2_surf, results_raw)
    plot_fig3_m11_models_sensitivity(analysis)
    plot_fig4_task_dumbbell(analysis, tasks_raw)
    print("Generated all 4 figures (PDF + PNG) in:", OUT_DIR)


if __name__ == "__main__":
    main()
