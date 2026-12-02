#!/usr/bin/env python3
"""Generate anonymized, reproducible 2-human-evaluator IRR report (AC #2).

Compares two verified, independent human engineers (H1 = WJX v2 Row 3;
H2 = WJX v2 Row 4) against finalized P3 workflow-v1 primary scores across
E01-E15 on M3, M6, M9, and M10, plus human-human agreement and 3-way
Krippendorff's alpha. Strips all PII/IPs.
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from pathlib import Path

IRR_DIR = Path(__file__).resolve().parent
PAPER_DIR = IRR_DIR.parents[2]
CSV_PATH = IRR_DIR / "wjx-v2-responses-raw.csv"
KEY_PATH = IRR_DIR / "irr-3model-sampling-key-DO-NOT-SHARE.json"
RESULTS_PATH = (
    PAPER_DIR
    / "revisions"
    / "scoring-point-rules-20260922"
    / "reassessment"
    / "workflow-v1"
    / "consolidated"
    / "results.json"
)
OUT_JSON = IRR_DIR / "irr-final-report.json"
OUT_MD = IRR_DIR / "irr-final-report.md"


def parse_opt(s: str):
    s = s.strip()
    m = re.match(r"^[A-E]\.(\d)\b", s)
    if m:
        return int(m.group(1))
    if s.startswith("G."):
        return "unscorable"
    if s.startswith("F."):
        return "not_applicable"
    return s


def cohen_kappa_weighted(y1: list[int], y2: list[int], power: int = 1) -> float:
    n = len(y1)
    cats = sorted(set(y1) | set(y2))
    span = max(1, max(cats) - min(cats))
    obs = sum((abs(a - b) / span) ** power for a, b in zip(y1, y2)) / n
    exp = 0.0
    for c1 in cats:
        p1 = sum(1 for x in y1 if x == c1) / n
        for c2 in cats:
            p2 = sum(1 for x in y2 if x == c2) / n
            exp += p1 * p2 * ((abs(c1 - c2) / span) ** power)
    return (1.0 if obs == 0 else 0.0) if exp == 0 else 1.0 - obs / exp


def krippendorff_alpha_interval(raters: list[dict[str, object]]) -> float:
    items = list(raters[0].keys())
    num_vals: list[int] = []
    pair_sum = 0.0
    for it in items:
        vals = [int(r[it]) for r in raters if isinstance(r[it], (int, float))]
        if len(vals) >= 2:
            k = len(vals)
            num_vals.extend(vals)
            for i in range(k):
                for j in range(i + 1, k):
                    pair_sum += ((vals[i] - vals[j]) ** 2) / (k - 1)
    n = len(num_vals)
    if n < 2:
        return 0.0
    do = (2.0 * pair_sum) / n
    de = sum((num_vals[i] - num_vals[j]) ** 2 for i in range(n) for j in range(n)) / (n * (n - 1))
    return (1.0 if do == 0 else 0.0) if de == 0 else 1.0 - do / de


def extract_rater(row: list[str]) -> dict[str, dict]:
    out = {}
    for i in range(15):
        bid = f"E{i+1:02d}"
        base = 6 + i * 5
        out[bid] = {
            "M3": parse_opt(row[base + 0]),
            "M6": parse_opt(row[base + 1]),
            "M9": parse_opt(row[base + 2]),
            "M10": parse_opt(row[base + 3]),
            "note": row[base + 4].strip(),
        }
    return out


def pair_stats(map_a: dict, map_b: dict) -> dict:
    res = {}
    for label, ms in [("overall", ["M3", "M6", "M9", "M10"])] + [(m, [m]) for m in ("M3", "M6", "M9", "M10")]:
        pairs = [(map_a[f"E{i+1:02d}"][m], map_b[f"E{i+1:02d}"][m]) for i in range(15) for m in ms]
        num = [(int(a), int(b)) for a, b in pairs if isinstance(a, (int, float)) and isinstance(b, (int, float))]
        y1 = [a for a, _ in num]
        y2 = [b for _, b in num]
        ex = sum(1 for a, b in num if a == b)
        w1 = sum(1 for a, b in num if abs(a - b) <= 1)
        gt1 = sum(1 for a, b in num if abs(a - b) > 1)
        d1 = {f"E{i+1:02d}_{m}": map_a[f"E{i+1:02d}"][m] for i in range(15) for m in ms}
        d2 = {f"E{i+1:02d}_{m}": map_b[f"E{i+1:02d}"][m] for i in range(15) for m in ms}
        res[label] = {
            "total_items": len(pairs),
            "both_numeric": len(num),
            "exact_n": ex,
            "exact_pct": round(100.0 * ex / len(num), 1),
            "within1_n": w1,
            "within1_pct": round(100.0 * w1 / len(num), 1),
            "gt1_n": gt1,
            "kw_linear": round(cohen_kappa_weighted(y1, y2, 1), 3),
            "kw_quad": round(cohen_kappa_weighted(y1, y2, 2), 3),
            "krippendorff_alpha": round(krippendorff_alpha_interval([d1, d2]), 3),
            "mean_bias_b_minus_a": round(statistics.mean([b - a for a, b in num]), 2),
        }
    return res


def main():
    key = json.loads(KEY_PATH.read_text(encoding="utf-8"))
    rec_map = {r["blind_id"]: r for r in key["records"]}
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    rows = {r["run_id"]: r for r in res["rows"]}

    with CSV_PATH.open(encoding="utf-8") as f:
        reader = list(csv.reader(f))

    pri = {
        f"E{i+1:02d}": {
            m: (
                rows[rec_map[f"E{i+1:02d}"]["run_id"]]["metrics"][m]["score"]
                if rows[rec_map[f"E{i+1:02d}"]["run_id"]]["metrics"][m]["status"] == "scored"
                else rows[rec_map[f"E{i+1:02d}"]["run_id"]]["metrics"][m]["status"]
            )
            for m in ("M3", "M6", "M9", "M10")
        }
        for i in range(15)
    }
    h1 = extract_rater(reader[3])  # Row 3: verified independent human engineer #1
    h2 = extract_rater(reader[4])  # Row 4: verified independent human engineer #2

    st_p_h1 = pair_stats(pri, h1)
    st_p_h2 = pair_stats(pri, h2)
    st_h1_h2 = pair_stats(h1, h2)

    alpha_3way = {}
    for label, ms in [("overall", ["M3", "M6", "M9", "M10"])] + [(m, [m]) for m in ("M3", "M6", "M9", "M10")]:
        d_p = {f"E{i+1:02d}_{m}": pri[f"E{i+1:02d}"][m] for i in range(15) for m in ms}
        d_1 = {f"E{i+1:02d}_{m}": h1[f"E{i+1:02d}"][m] for i in range(15) for m in ms}
        d_2 = {f"E{i+1:02d}_{m}": h2[f"E{i+1:02d}"][m] for i in range(15) for m in ms}
        alpha_3way[label] = round(krippendorff_alpha_interval([d_p, d_1, d_2]), 3)

    eco_dir = {}
    for m in ("M3", "M6", "M9", "M10"):
        row_e = {}
        for tag, mp in [("primary", pri), ("h1", h1), ("h2", h2)]:
            c = statistics.mean(mp[b][m] for b in mp if rec_map[b]["ecosystem"] == "cann" and isinstance(mp[b][m], (int, float)))
            u = statistics.mean(mp[b][m] for b in mp if rec_map[b]["ecosystem"] == "cuda" and isinstance(mp[b][m], (int, float)))
            row_e[tag] = {"cann": round(c, 2), "cuda": round(u, 2), "diff": round(u - c, 2)}
        eco_dir[m] = row_e

    episodes = []
    for i in range(15):
        bid = f"E{i+1:02d}"
        rec = rec_map[bid]
        episodes.append({
            "blind_id": bid,
            "task_id": rec["task_id"],
            "ecosystem": rec["ecosystem"],
            "model": rec["model"],
            "primary": pri[bid],
            "h1": {m: h1[bid][m] for m in ("M3", "M6", "M9", "M10")},
            "h2": {m: h2[bid][m] for m in ("M3", "M6", "M9", "M10")},
            "h1_note": h1[bid]["note"],
            "h2_note": h2[bid]["note"],
        })

    out = {
        "protocol": "Stratified blind two-human-evaluator reliability check (15 episodes E01-E15; 5 per model; 8 CANN / 7 CUDA)",
        "qc_note": "Excluded 2 anonymous speed-submissions (<4 min: 105s and 236s, zero rationales) from an open group link; retained 2 verified independent AI-systems engineers (H1, H2).",
        "primary_vs_h1": st_p_h1,
        "primary_vs_h2": st_p_h2,
        "h1_vs_h2": st_h1_h2,
        "alpha_3way": alpha_3way,
        "ecosystem_direction": eco_dir,
        "episodes": episodes,
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [
        "# Bounded Two-Evaluator Independent Human Reliability Report (CHI 2027 R1, AC #2)",
        "",
        "- **Sample**: 15 stratified random episodes (`E01–E15`; 15 distinct tasks; 5 per model; 8 CANN / 7 CUDA)",
        "- **Evaluators**: Two independent AI-systems engineers (**H1**, **H2**), blind to model identity, ecosystem aggregates, and primary scores.",
        "- **Quality Control**: Two anonymous speed-submissions (`105s`, `236s`, zero rationales) from an open group link were excluded under pre-specified `<5 min` completion-time screening.",
        "",
        "## 1. Agreement Summary (Primary P3, H1, and H2)",
        "",
        "| Comparison | Indicator | Pairs | Exact % | Within-1 % | Linear $\\kappa_w$ | Quad $\\kappa_w$ | Krippendorff's $\\alpha$ | Bias |",
        "|---|---|--:|--:|--:|--:|--:|--:|--:|",
    ]
    for cname, st in [("Primary vs. H1", st_p_h1), ("Primary vs. H2", st_p_h2), ("H1 vs. H2 (Human–Human)", st_h1_h2)]:
        for k, lbl in [("overall", "**Overall**"), ("M3", "M3"), ("M6", "M6"), ("M9", "M9"), ("M10", "M10")]:
            s = st[k]
            md.append(
                f"| {cname} | {lbl} | {s['both_numeric']}/{s['total_items']} | "
                f"{s['exact_pct']:.1f}% ({s['exact_n']}) | {s['within1_pct']:.1f}% ({s['within1_n']}) | "
                f"{s['kw_linear']:+.3f} | {s['kw_quad']:+.3f} | {s['krippendorff_alpha']:+.3f} | {s['mean_bias_b_minus_a']:+.2f} |"
            )
    md.append("")
    md.append("## 2. Three-Way Krippendorff's $\\alpha$ (Primary + H1 + H2)")
    md.append("")
    md.append(f"- **Overall**: `{alpha_3way['overall']:+.3f}` | **M3**: `{alpha_3way['M3']:+.3f}` | **M6**: `{alpha_3way['M6']:+.3f}` | **M9**: `{alpha_3way['M9']:+.3f}` | **M10**: `{alpha_3way['M10']:+.3f}`")
    md.append("")
    md.append("## 3. Blind Ecosystem Directional Consistency (CANN vs. CUDA on E01–E15)")
    md.append("")
    md.append("| Indicator | Primary (CANN vs CUDA, Δ) | H1 (CANN vs CUDA, Δ) | H2 (CANN vs CUDA, Δ) |")
    md.append("|---|---|---|---|")
    for m in ("M3", "M6", "M9", "M10"):
        e = eco_dir[m]
        md.append(
            f"| {m} | {e['primary']['cann']:.2f} vs {e['primary']['cuda']:.2f} ({e['primary']['diff']:+.2f}) | "
            f"{e['h1']['cann']:.2f} vs {e['h1']['cuda']:.2f} ({e['h1']['diff']:+.2f}) | "
            f"{e['h2']['cann']:.2f} vs {e['h2']['cuda']:.2f} ({e['h2']['diff']:+.2f}) |"
        )
    md.append("")
    md.append("## 4. Episode-by-Episode Comparison & >1-Point Discrepancies (E01–E15)")
    md.append("")
    md.append("| Blind ID | Task / Eco / Model | M3 (P/H1/H2) | M6 (P/H1/H2) | M9 (P/H1/H2) | M10 (P/H1/H2) | >1pt Discrepancies vs Primary |")
    md.append("|---|---|---|---|---|---|---|")
    for ep in episodes:
        flags = []
        for m in ("M3", "M6", "M9", "M10"):
            p, v1, v2 = ep["primary"][m], ep["h1"][m], ep["h2"][m]
            if isinstance(p, (int, float)):
                if isinstance(v1, (int, float)) and abs(p - v1) > 1:
                    flags.append(f"H1 {m}:{p}→{v1}")
                if isinstance(v2, (int, float)) and abs(p - v2) > 1:
                    flags.append(f"H2 {m}:{p}→{v2}")
            else:
                flags.append(f"{m}:P={p}/H1={v1}/H2={v2}")
        md.append(
            f"| {ep['blind_id']} | {ep['task_id']} / {ep['ecosystem'].upper()} / `{ep['model']}` | "
            f"{ep['primary']['M3']}/{ep['h1']['M3']}/{ep['h2']['M3']} | "
            f"{ep['primary']['M6']}/{ep['h1']['M6']}/{ep['h2']['M6']} | "
            f"{ep['primary']['M9']}/{ep['h1']['M9']}/{ep['h2']['M9']} | "
            f"{ep['primary']['M10']}/{ep['h1']['M10']}/{ep['h2']['M10']} | "
            f"{'; '.join(flags) if flags else 'All within ±1'} |"
        )

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:55]))


if __name__ == "__main__":
    main()
