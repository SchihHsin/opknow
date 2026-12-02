#!/usr/bin/env python3
"""Compute inter-rater agreement for the 15-episode 3-model blind human evaluation (point-rubric-20260922-v1).

Reads:
- `irr-3model-sampling-key-DO-NOT-SHARE.json`
- Live `workflow-v1` single-point assessments (`consolidated/results.json` or `batch/<run_id>/assessment.json` + `pilot/<run_id>/assessment.json`)
- Evaluator's exported JSON from `independent-evaluator-coding-workbench-3model.html`

Usage:
    python3 score_irr_results_3model.py <evaluator_exported.json>
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

IRR_DIR = Path(__file__).resolve().parent
REV_ROOT = IRR_DIR.parents[1]
WF_ROOT = REV_ROOT / "scoring-point-rules-20260922" / "reassessment" / "workflow-v1"
DEFAULT_KEY = IRR_DIR / "irr-3model-sampling-key-DO-NOT-SHARE.json"
GRADES = [1, 2, 3, 4, 5]


def cohen_kappa_weighted(pairs: list[tuple[int, int]], power: int = 2) -> float | None:
    n = len(pairs)
    if n == 0:
        return None
    k = len(GRADES)
    idx_map = {g: i for i, g in enumerate(GRADES)}
    mat = [[0] * k for _ in range(k)]
    for a, b in pairs:
        mat[idx_map[a]][idx_map[b]] += 1
    row_tot = [sum(mat[i]) for i in range(k)]
    col_tot = [sum(mat[i][j] for i in range(k)) for j in range(k)]

    def w(i: int, j: int) -> float:
        if power == 0:
            return 0.0 if i == j else 1.0
        return (abs(i - j) / (k - 1)) ** power

    obs = sum(w(i, j) * mat[i][j] / n for i in range(k) for j in range(k))
    exp = sum(w(i, j) * (row_tot[i] * col_tot[j]) / (n * n) for i in range(k) for j in range(k))
    if exp == 0.0:
        return 1.0 if obs == 0.0 else None
    return 1.0 - (obs / exp)


def krippendorff_alpha_ordinal(pairs: list[tuple[int, int]]) -> float | None:
    n_units = len(pairs)
    if n_units < 2:
        return None
    cats = sorted({x for ab in pairs for x in ab})
    if len(cats) <= 1:
        return 1.0
    c_idx = {c: i for i, c in enumerate(cats)}
    m = len(cats)
    coinc = [[0.0] * m for _ in range(m)]
    for a, b in pairs:
        ia, ib = c_idx[a], c_idx[b]
        coinc[ia][ib] += 1.0
        coinc[ib][ia] += 1.0
    n_c = [sum(coinc[i]) for i in range(m)]
    total_n = sum(n_c)

    def delta_sq(i: int, j: int) -> float:
        if i == j:
            return 0.0
        lo, hi = min(i, j), max(i, j)
        s = sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[lo] + n_c[hi]) / 2.0
        return s * s

    d_o = sum(coinc[i][j] * delta_sq(i, j) for i in range(m) for j in range(m))
    d_e = sum(n_c[i] * n_c[j] * delta_sq(i, j) for i in range(m) for j in range(m)) / (total_n - 1.0)
    if d_e == 0.0:
        return 1.0 if d_o == 0.0 else None
    return 1.0 - (d_o / d_e)


def load_wf_metric(run_id: str, metric: str) -> str:
    for sub in ("batch", "pilot"):
        p = WF_ROOT / sub / run_id / "assessment.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            m = d["metrics"][metric]
            if m["status"] == "scored" and m.get("score") is not None:
                return str(int(m["score"]))
            return "needs_review" if m["status"] in ("needs_review", "unscorable") else m["status"]
    return "pending_wf_v1"


def fmt(v: float | None) -> str:
    return "—" if v is None else f"{v:.3f}"


def evaluate(key_data: dict, eval_data: dict) -> tuple[dict, str]:
    ev_by_id = {r["blind_id"]: r for r in eval_data["records"]}
    metrics = ["M3", "M6", "M9", "M10"]
    summary = {}
    discrepancies = []

    for m in metrics:
        num_pairs: list[tuple[int, int]] = []
        all_pairs: list[tuple[str, str]] = []
        special = Counter()

        for rec in key_data["records"]:
            bid = rec["blind_id"]
            rid = rec["run_id"]
            orig = load_wf_metric(rid, m)
            ev_r = ev_by_id.get(bid, {})
            ind = str(ev_r.get(m, "")).strip()
            if ind == "unscorable":
                ind = "needs_review"
            if orig == "pending_wf_v1":
                special["pending_wf_v1"] += 1
                continue
            all_pairs.append((orig, ind))
            if orig in {"1", "2", "3", "4", "5"} and ind in {"1", "2", "3", "4", "5"}:
                oa, ib = int(orig), int(ind)
                num_pairs.append((oa, ib))
                if oa != ib:
                    discrepancies.append({
                        "blind_id": bid,
                        "run_id": rid,
                        "task_eco": f"{rec['task_id']}.{rec['ecosystem']}",
                        "model": rec["model"],
                        "indicator": m,
                        "original_score": orig,
                        "independent_score": ind,
                        "abs_diff": abs(oa - ib),
                        "evaluator_rationale": ev_r.get("rationale", ""),
                    })
            else:
                special[f"orig={orig}|ind={ind}"] += 1
                if orig != ind:
                    discrepancies.append({
                        "blind_id": bid,
                        "run_id": rid,
                        "task_eco": f"{rec['task_id']}.{rec['ecosystem']}",
                        "model": rec["model"],
                        "indicator": m,
                        "original_score": orig,
                        "independent_score": ind or "(empty)",
                        "abs_diff": None,
                        "evaluator_rationale": ev_r.get("rationale", ""),
                    })

        n_all = len(all_pairs)
        ex_all = sum(1 for a, b in all_pairs if a == b)
        n_num = len(num_pairs)
        ex_num = sum(1 for a, b in num_pairs if a == b)
        w1_num = sum(1 for a, b in num_pairs if abs(a - b) <= 1)

        summary[m] = {
            "evaluated_records": n_all,
            "pending_wf_v1": special.get("pending_wf_v1", 0),
            "exact_all_states_pct": round(100.0 * ex_all / n_all, 1) if n_all else None,
            "numeric_paired_n": n_num,
            "exact_numeric_pct": round(100.0 * ex_num / n_num, 1) if n_num else None,
            "within_1_grade_pct": round(100.0 * w1_num / n_num, 1) if n_num else None,
            "kappa_quadratic": cohen_kappa_weighted(num_pairs, 2),
            "kappa_linear": cohen_kappa_weighted(num_pairs, 1),
            "krippendorff_alpha_ordinal": krippendorff_alpha_ordinal(num_pairs),
            "special_state_pairs": {k: v for k, v in special.items() if k != "pending_wf_v1"},
        }

    md = [
        "# CHI #7561 三模型单值版独立人工盲评一致性报告（裁决前）",
        "",
        "| 指标 | 已配对记录数 | 全状态一致率 | 数值配对数 $n$ | 数值完全一致 | 差 ≤1 档比例 | Quadratic $\\kappa_w$ | Ordinal $\\alpha$ | 特殊状态分布 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for m in metrics:
        s = summary[m]
        sp = ", ".join(f"`{k}`×{v}" for k, v in s["special_state_pairs"].items()) or "无"
        md.append(
            f"| **{m}** | {s['evaluated_records']} | {s['exact_all_states_pct']}% | {s['numeric_paired_n']} | "
            f"{s['exact_numeric_pct']}% | {s['within_1_grade_pct']}% | {fmt(s['kappa_quadratic'])} | {fmt(s['krippendorff_alpha_ordinal'])} | {sp} |"
        )
    return {"summary_by_indicator": summary, "discrepancies": discrepancies}, "\n".join(md) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("eval_json", type=Path)
    ap.add_argument("--key", type=Path, default=DEFAULT_KEY)
    args = ap.parse_args()
    rep, md = evaluate(json.loads(args.key.read_text(encoding="utf-8")), json.loads(args.eval_json.read_text(encoding="utf-8")))
    (IRR_DIR / "irr-3model-report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (IRR_DIR / "irr-3model-report.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
