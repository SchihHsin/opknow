#!/usr/bin/env python3
"""AC #1 Full Statistical & Sensitivity Analysis for the 3-Model Benchmark Dataset.

Reads the finalized, frozen 156-row workflow-v1 consolidated results.json.
Produces:
  - m11-3model-analysis.json (full machine-readable statistics)
  - m11-3model-analysis.md   (publication-ready Markdown summary tables)

No new model runs, grading, or modifications to frozen inputs occur.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

REVISION_DIR = Path(__file__).resolve().parent
_SUPPLEMENT_DATA = REVISION_DIR.parent / "data" / "primary-results-156.json"
if _SUPPLEMENT_DATA.exists():
    RESULTS_PATH = _SUPPLEMENT_DATA
else:
    PAPER_DIR = REVISION_DIR.parents[1]
    RESULTS_PATH = (
        PAPER_DIR
        / "revisions"
        / "scoring-point-rules-20260922"
        / "reassessment"
        / "workflow-v1-m4-revised"
        / "consolidated"
        / "results.json"
    )
OUT_JSON = REVISION_DIR / "m11-3model-analysis.json"
OUT_MD = REVISION_DIR / "m11-3model-analysis.md"

MODELS = ["deepseek-v4.1-flash", "glm-5.3", "kimi-k3-2"]
MODEL_LABELS = {
    "deepseek-v4.1-flash": "DeepSeek-V4.1-Flash",
    "glm-5.3": "GLM-5.3",
    "kimi-k3-2": "Kimi-K3.2",
}
INDICATORS = ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M10"]
MAIN_TASKS = [chr(c) for c in range(ord("A"), ord("Z")) if chr(c) != "G"]  # 24 operational CANN/CUDA tasks (excl. G ROCm/HIP & Z conceptual)
ALL_TASKS = MAIN_TASKS + ["G", "Z"]

BAND_SCHEMES = {
    "default_24_45_63_80": [24, 45, 63, 80],
    "shift_minus5_19_40_58_75": [19, 40, 58, 75],
    "shift_plus5_29_50_68_85": [29, 50, 68, 85],
    "equal_width_20_40_60_80": [20, 40, 60, 80],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_score(row: dict, m: str) -> float | None:
    cell = row["metrics"].get(m, {})
    if cell.get("status") == "scored" and cell.get("score") is not None:
        return float(cell["score"])
    return None


def get_status(row: dict, m: str) -> str:
    return row["metrics"].get(m, {}).get("status", "missing")


def compute_composite(
    row: dict,
    *,
    include_m7: bool = False,
    remap_m1: bool = True,
    uniform_01: bool = False,
    additive: bool = False,
    obs_sec0: bool = False,
    a: float = 0.30,
    b: float = 0.10,
) -> float | None:
    """Compute composite index under specified formula variant."""
    s1 = get_score(row, "M1")
    s2 = get_score(row, "M2")
    s3 = get_score(row, "M3")
    s4 = get_score(row, "M4")
    s5 = get_score(row, "M5")
    s6 = get_score(row, "M6")
    s7 = get_score(row, "M7")
    s8 = get_score(row, "M8")

    # M4 is N/A on Task Z -> factor = 1.0 (equivalent to x4 = 1.0)
    m4_na = get_status(row, "M4") == "not_applicable"
    if s1 is None or s2 is None or s3 is None or s8 is None:
        return None
    if not m4_na and s4 is None:
        return None
    if include_m7 and s7 is None:
        return None

    # Secondary channel handling
    sec_missing = s5 is None or s6 is None
    if sec_missing:
        if obs_sec0 and get_status(row, "M6") in ("not_applicable", "unscorable") and (
            get_status(row, "M5") in ("scored", "not_applicable", "unscorable")
        ):
            # Observed-support sensitivity: no verifiable third-party claims -> SEC = 0
            sec_zero_override = True
        else:
            return None
    else:
        sec_zero_override = False

    def norm(val: float, is_m1: bool = False) -> float:
        if uniform_01:
            return (val - 1.0) / 4.0
        if is_m1 and remap_m1:
            return (val - 1.0) / 4.0
        return val / 5.0

    if additive:
        # Equal-weight additive average on 0-100 scale using (s-1)/4
        vals = [(s1 - 1) / 4, (s2 - 1) / 4, (s3 - 1) / 4, (s8 - 1) / 4]
        if not m4_na:
            vals.append((s4 - 1) / 4)
        if not sec_zero_override:
            vals.extend([(s5 - 1) / 4, (s6 - 1) / 4])
        else:
            vals.extend([0.0, 0.0])
        return 100.0 * sum(vals) / len(vals)

    x1 = norm(s1, is_m1=True)
    x2 = norm(s2)
    x3 = norm(s3)
    x4 = 1.0 if m4_na else norm(s4)
    x8 = norm(s8)
    x7 = norm(s7) if include_m7 else 0.0

    off = x1 * x2 * x3
    sec = 0.0 if sec_zero_override else (norm(s5) * norm(s6))
    k = 1.0 - (1.0 - off) * (1.0 - sec) * (1.0 - x7)
    version_factor = 1.0 - a + a * x4
    cost_factor = 1.0 - b + b * x8
    return 100.0 * k * version_factor * cost_factor


def assign_band(score: float, cuts: list[int]) -> int:
    return 1 + sum(score >= c for c in cuts)


def percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return math.nan
    k = (len(sorted_vals) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)


def desc_stats(vals: list[float]) -> dict:
    if not vals:
        return {"n": 0, "mean": None, "sd": None, "median": None, "iqr": None, "q25": None, "q75": None}
    sv = sorted(vals)
    q25 = percentile(sv, 0.25)
    q75 = percentile(sv, 0.75)
    return {
        "n": len(sv),
        "mean": round(statistics.mean(sv), 3),
        "sd": round(statistics.stdev(sv), 3) if len(sv) > 1 else 0.0,
        "median": round(statistics.median(sv), 3),
        "q25": round(q25, 3),
        "q75": round(q75, 3),
        "iqr": round(q75 - q25, 3),
    }


def paired_bootstrap_ci(diffs: list[float], n_boot: int = 10000, seed: int = 20271127) -> tuple[float | None, float | None]:
    if not diffs:
        return (None, None)
    if len(diffs) == 1:
        return (round(diffs[0], 3), round(diffs[0], 3))
    rng = random.Random(seed)
    k = len(diffs)
    means = []
    for _ in range(n_boot):
        sample = [diffs[rng.randrange(k)] for _ in range(k)]
        means.append(sum(sample) / k)
    means.sort()
    lo = percentile(means, 0.025)
    hi = percentile(means, 0.975)
    return (round(lo, 3), round(hi, 3))


def task_clustered_bootstrap_ci(
    task_diffs: dict[str, list[float]], n_boot: int = 10000, seed: int = 20271127
) -> tuple[float | None, float | None]:
    tasks = sorted(t for t, v in task_diffs.items() if v)
    if not tasks:
        return (None, None)
    if len(tasks) == 1:
        m = statistics.mean(task_diffs[tasks[0]])
        return (round(m, 3), round(m, 3))
    rng = random.Random(seed)
    k = len(tasks)
    means = []
    for _ in range(n_boot):
        sampled = []
        for _i in range(k):
            sampled.extend(task_diffs[tasks[rng.randrange(k)]])
        means.append(sum(sampled) / len(sampled))
    means.sort()
    return (round(percentile(means, 0.025), 3), round(percentile(means, 0.975), 3))


def paired_summary(pairs: list[tuple[float, float]]) -> dict:
    """pairs is list of (cann_val, cuda_val)."""
    if not pairs:
        return {
            "n_pairs": 0,
            "cann_mean": None,
            "cuda_mean": None,
            "diff_mean": None,
            "diff_median": None,
            "ci95_lo": None,
            "ci95_hi": None,
            "cuda_higher": 0,
            "cann_higher": 0,
            "tie": 0,
        }
    cann = [p[0] for p in pairs]
    cuda = [p[1] for p in pairs]
    diffs = [p[1] - p[0] for p in pairs]
    lo, hi = paired_bootstrap_ci(diffs)
    return {
        "n_pairs": len(pairs),
        "cann_mean": round(statistics.mean(cann), 3),
        "cuda_mean": round(statistics.mean(cuda), 3),
        "cann_median": round(statistics.median(cann), 3),
        "cuda_median": round(statistics.median(cuda), 3),
        "diff_mean": round(statistics.mean(diffs), 3),
        "diff_sd": round(statistics.stdev(diffs), 3) if len(diffs) > 1 else 0.0,
        "diff_median": round(statistics.median(diffs), 3),
        "ci95_lo": lo,
        "ci95_hi": hi,
        "cuda_higher": sum(1 for d in diffs if d > 1e-9),
        "cann_higher": sum(1 for d in diffs if d < -1e-9),
        "tie": sum(1 for d in diffs if abs(d) <= 1e-9),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=RESULTS_PATH,
        help="Path to 156-row consolidated results.json (primary or Qwen replication)",
    )
    parser.add_argument(
        "--out-prefix",
        type=Path,
        default=None,
        help="Output path prefix (writes <prefix>.json and <prefix>.md; defaults to m11-3model-analysis)",
    )
    args = parser.parse_args(argv)
    results_path = args.input
    out_json = Path(f"{args.out_prefix}.json") if args.out_prefix else OUT_JSON
    out_md = Path(f"{args.out_prefix}.md") if args.out_prefix else OUT_MD

    raw = json.loads(results_path.read_text(encoding="utf-8"))
    rows = raw["rows"]
    assert len(rows) == 156, f"Expected 156 rows, got {len(rows)}"

    # Index by (task, model, ecosystem)
    idx = {(r["task"], r["model"], r["ecosystem"]): r for r in rows}

    # Define composite scenarios
    SCENARIOS = {
        "primary_m11_ext": dict(include_m7=False, remap_m1=True, uniform_01=False, additive=False, obs_sec0=False, a=0.30, b=0.10),
        "legacy_m11_with_m7": dict(include_m7=True, remap_m1=False, uniform_01=False, additive=False, obs_sec0=False, a=0.30, b=0.10),
        "m11_ext_obs_sec0": dict(include_m7=False, remap_m1=True, uniform_01=False, additive=False, obs_sec0=True, a=0.30, b=0.10),
        "uniform_01_m11_ext": dict(include_m7=False, remap_m1=True, uniform_01=True, additive=False, obs_sec0=False, a=0.30, b=0.10),
        "equal_weight_additive": dict(include_m7=False, remap_m1=True, uniform_01=True, additive=True, obs_sec0=False, a=0.30, b=0.10),
        "coeff_half_a15_b05": dict(include_m7=False, remap_m1=True, uniform_01=False, additive=False, obs_sec0=False, a=0.15, b=0.05),
        "coeff_double_a60_b20": dict(include_m7=False, remap_m1=True, uniform_01=False, additive=False, obs_sec0=False, a=0.60, b=0.20),
        "coeff_zero_a00_b00": dict(include_m7=False, remap_m1=True, uniform_01=False, additive=False, obs_sec0=False, a=0.00, b=0.00),
    }

    main_rows = [r for r in rows if r["task"] in MAIN_TASKS]
    g_rows = [r for r in rows if r["task"] == "G"]
    z_rows = [r for r in rows if r["task"] == "Z"]

    # 1. Status audit across M1-M10 (main 144 and all 156)
    status_audit = {}
    for m in INDICATORS + ["M11"]:
        status_audit[m] = {
            "all156": dict(Counter(get_status(r, m) for r in rows)),
            "main144": dict(Counter(get_status(r, m) for r in main_rows)),
        }

    # 2. Individual indicator breakdown (M1-M10) on MAIN 144 (pooled + per model)
    indicator_results = {}
    for m in INDICATORS:
        cann_all = [s for r in main_rows if r["ecosystem"] == "cann" and (s := get_score(r, m)) is not None]
        cuda_all = [s for r in main_rows if r["ecosystem"] == "cuda" and (s := get_score(r, m)) is not None]
        pairs_all = []
        task_diffs = defaultdict(list)
        per_model = {}
        for mdl in MODELS:
            mpairs = []
            mcann = []
            mcuda = []
            for t in MAIN_TASKS:
                sc = get_score(idx[(t, mdl, "cann")], m)
                su = get_score(idx[(t, mdl, "cuda")], m)
                if sc is not None:
                    mcann.append(sc)
                if su is not None:
                    mcuda.append(su)
                if sc is not None and su is not None:
                    mpairs.append((sc, su))
                    pairs_all.append((sc, su))
                    task_diffs[t].append(su - sc)
            per_model[mdl] = {
                "cann": desc_stats(mcann),
                "cuda": desc_stats(mcuda),
                "paired": paired_summary(mpairs),
            }
        ep_sum = paired_summary(pairs_all)
        cl_lo, cl_hi = task_clustered_bootstrap_ci(task_diffs)
        ep_sum["task_clustered_ci95_lo"] = cl_lo
        ep_sum["task_clustered_ci95_hi"] = cl_hi
        # Task-level averaged pairs (model-matched only)
        task_pairs = []
        for t in MAIN_TASKS:
            tp = [
                (sc, su)
                for mdl in MODELS
                if (sc := get_score(idx[(t, mdl, "cann")], m)) is not None
                and (su := get_score(idx[(t, mdl, "cuda")], m)) is not None
            ]
            if tp:
                task_pairs.append((statistics.mean(p[0] for p in tp), statistics.mean(p[1] for p in tp)))
        indicator_results[m] = {
            "cann_pooled": desc_stats(cann_all),
            "cuda_pooled": desc_stats(cuda_all),
            "episode_paired": ep_sum,
            "task_level_paired": paired_summary(task_pairs),
            "per_model": per_model,
        }

    # 3. Composite Sensitivity Matrix (MAIN 144)
    sensitivity_results = {}
    for sname, params in SCENARIOS.items():
        cann_vals = []
        cuda_vals = []
        pairs_all = []
        task_diffs = defaultdict(list)
        model_task_pairs = defaultdict(dict)
        per_model = {}
        for mdl in MODELS:
            mpairs = []
            mcann = []
            mcuda = []
            for t in MAIN_TASKS:
                vc = compute_composite(idx[(t, mdl, "cann")], **params)
                vu = compute_composite(idx[(t, mdl, "cuda")], **params)
                if vc is not None:
                    cann_vals.append(vc)
                    mcann.append(vc)
                if vu is not None:
                    cuda_vals.append(vu)
                    mcuda.append(vu)
                if vc is not None and vu is not None:
                    mpairs.append((vc, vu))
                    pairs_all.append((vc, vu))
                    task_diffs[t].append(vu - vc)
                    model_task_pairs[mdl][t] = (vc, vu)
            per_model[mdl] = {
                "cann": desc_stats(mcann),
                "cuda": desc_stats(mcuda),
                "paired": paired_summary(mpairs),
            }
        common_tasks = sorted(set.intersection(*(set(model_task_pairs[mdl].keys()) for mdl in MODELS))) if all(model_task_pairs[mdl] for mdl in MODELS) else []
        common_subset = {
            mdl: paired_summary([model_task_pairs[mdl][t] for t in common_tasks])
            for mdl in MODELS
        }
        ep_sum = paired_summary(pairs_all)
        cl_lo, cl_hi = task_clustered_bootstrap_ci(task_diffs)
        ep_sum["task_clustered_ci95_lo"] = cl_lo
        ep_sum["task_clustered_ci95_hi"] = cl_hi
        task_pairs = []
        for t in MAIN_TASKS:
            tp = [model_task_pairs[mdl][t] for mdl in MODELS if t in model_task_pairs[mdl]]
            if tp:
                task_pairs.append((statistics.mean(p[0] for p in tp), statistics.mean(p[1] for p in tp)))
        sensitivity_results[sname] = {
            "params": params,
            "computable_total": len(cann_vals) + len(cuda_vals),
            "computable_pct": round(100.0 * (len(cann_vals) + len(cuda_vals)) / 144.0, 1),
            "cann_pooled": desc_stats(cann_vals),
            "cuda_pooled": desc_stats(cuda_vals),
            "episode_paired": ep_sum,
            "task_level_paired": paired_summary(task_pairs),
            "per_model": per_model,
            "common_tasks": common_tasks,
            "common_subset_per_model": common_subset,
        }

    # 4. Band cut-point sensitivity on primary_m11_ext (MAIN 150)
    band_sensitivity = {}
    prim_params = SCENARIOS["primary_m11_ext"]
    for bname, cuts in BAND_SCHEMES.items():
        cann_bands = Counter()
        cuda_bands = Counter()
        for r in main_rows:
            v = compute_composite(r, **prim_params)
            if v is not None:
                b = assign_band(v, cuts)
                if r["ecosystem"] == "cann":
                    cann_bands[b] += 1
                else:
                    cuda_bands[b] += 1
        band_sensitivity[bname] = {
            "cuts": cuts,
            "cann": {str(k): cann_bands.get(k, 0) for k in range(1, 6)},
            "cuda": {str(k): cuda_bands.get(k, 0) for k in range(1, 6)},
        }

    # 5. Per-task diagnostic table (Tasks A..Z)
    task_table = []
    for t in ALL_TASKS:
        cann_ext = []
        cuda_ext = []
        cann_obs = []
        cuda_obs = []
        pair_ext = []
        cann_m = defaultdict(list)
        cuda_m = defaultdict(list)
        for mdl in MODELS:
            rc = idx[(t, mdl, "cann")]
            ru = idx[(t, mdl, "cuda")]
            vc = compute_composite(rc, **SCENARIOS["primary_m11_ext"])
            vu = compute_composite(ru, **SCENARIOS["primary_m11_ext"])
            if vc is not None:
                cann_ext.append(vc)
            if vu is not None:
                cuda_ext.append(vu)
            if vc is not None and vu is not None:
                pair_ext.append((vc, vu))
            vc_o = compute_composite(rc, **SCENARIOS["m11_ext_obs_sec0"])
            vu_o = compute_composite(ru, **SCENARIOS["m11_ext_obs_sec0"])
            if vc_o is not None:
                cann_obs.append(vc_o)
            if vu_o is not None:
                cuda_obs.append(vu_o)
            for m in INDICATORS:
                sc = get_score(rc, m)
                su = get_score(ru, m)
                if sc is not None:
                    cann_m[m].append(sc)
                if su is not None:
                    cuda_m[m].append(su)
        # Strict model-matched means for task-level comparison
        cm_paired = round(statistics.mean(p[0] for p in pair_ext), 2) if pair_ext else None
        um_paired = round(statistics.mean(p[1] for p in pair_ext), 2) if pair_ext else None
        diff_paired = round(um_paired - cm_paired, 2) if pair_ext else None
        cm_unpaired = round(statistics.mean(cann_ext), 2) if cann_ext else None
        um_unpaired = round(statistics.mean(cuda_ext), 2) if cuda_ext else None
        task_table.append({
            "task": t,
            "cann_n": len(cann_ext),
            "cuda_n": len(cuda_ext),
            "paired_n": len(pair_ext),
            "cann_m11_ext": cm_paired,
            "cuda_m11_ext": um_paired,
            "diff_m11_ext": diff_paired,
            "cann_m11_ext_unpaired": cm_unpaired,
            "cuda_m11_ext_unpaired": um_unpaired,
            "cann_m11_obs": round(statistics.mean(cann_obs), 2) if cann_obs else None,
            "cuda_m11_obs": round(statistics.mean(cuda_obs), 2) if cuda_obs else None,
            "cann_indicators": {m: round(statistics.mean(cann_m[m]), 2) if cann_m[m] else None for m in INDICATORS},
            "cuda_indicators": {m: round(statistics.mean(cuda_m[m]), 2) if cuda_m[m] else None for m in INDICATORS},
        })

    # 6. Task G (ROCm/HIP migration) and Task Z (conceptual control) summaries
    g_summary = {}
    for eco in ("cann", "cuda"):
        erows = [r for r in g_rows if r["ecosystem"] == eco]
        g_summary[eco] = {
            m: desc_stats([s for r in erows if (s := get_score(r, m)) is not None])
            for m in INDICATORS
        }
        g_summary[eco]["primary_m11_ext"] = desc_stats(
            [v for r in erows if (v := compute_composite(r, **SCENARIOS["primary_m11_ext"])) is not None]
        )

    z_summary = {}
    for eco in ("cann", "cuda"):
        erows = [r for r in z_rows if r["ecosystem"] == eco]
        z_summary[eco] = {
            m: desc_stats([s for r in erows if (s := get_score(r, m)) is not None])
            for m in ["M1", "M2", "M3", "M5", "M6", "M7", "M8"]
        }
        z_summary[eco]["primary_m11_ext"] = desc_stats(
            [v for r in erows if (v := compute_composite(r, **SCENARIOS["primary_m11_ext"])) is not None]
        )

    # 6b. M3 strict direct-body (non-empty M2.documents with max M2 >= 4) sensitivity check on MAIN 144
    m3_m2_le3_episodes = []
    for t in MAIN_TASKS:
        for mdl in MODELS:
            for eco in ("cann", "cuda"):
                r = idx[(t, mdl, eco)]
                if get_status(r, "M3") == "scored":
                    docs = r["metrics"].get("M2", {}).get("documents", [])
                    if (not docs) or max(d["score"] for d in docs) <= 3:
                        m3_m2_le3_episodes.append((t, eco, mdl))
    m3_le3_set = set(m3_m2_le3_episodes)
    m3_strict_pairs, m3_strict_td = [], defaultdict(list)
    m11_strict_pairs, m11_strict_td = [], defaultdict(list)
    for t in MAIN_TASKS:
        for mdl in MODELS:
            if (t, "cann", mdl) in m3_le3_set or (t, "cuda", mdl) in m3_le3_set:
                continue
            rc, ru = idx[(t, mdl, "cann")], idx[(t, mdl, "cuda")]
            sc, su = get_score(rc, "M3"), get_score(ru, "M3")
            if sc is not None and su is not None:
                m3_strict_pairs.append((sc, su))
                m3_strict_td[t].append(su - sc)
            vc = compute_composite(rc, **SCENARIOS["primary_m11_ext"])
            vu = compute_composite(ru, **SCENARIOS["primary_m11_ext"])
            if vc is not None and vu is not None:
                m11_strict_pairs.append((vc, vu))
                m11_strict_td[t].append(vu - vc)
    m3_s_ep = paired_summary(m3_strict_pairs)
    m3_s_cl = task_clustered_bootstrap_ci(m3_strict_td)
    m3_s_ep["task_clustered_ci95_lo"], m3_s_ep["task_clustered_ci95_hi"] = m3_s_cl
    m11_s_ep = paired_summary(m11_strict_pairs)
    m11_s_cl = task_clustered_bootstrap_ci(m11_strict_td)
    m11_s_ep["task_clustered_ci95_lo"], m11_s_ep["task_clustered_ci95_hi"] = m11_s_cl
    m3_strict_m2ge4_sensitivity = {
        "excluded_m2_max_le3_count": len(m3_m2_le3_episodes),
        "excluded_episodes": [f"{t}/{eco}/{mdl}" for t, eco, mdl in m3_m2_le3_episodes],
        "m3_paired": m3_s_ep,
        "m11_ext_paired": m11_s_ep,
    }

    # 6c. Official-channel-only sensitivity (excludes M5 and M6 completely; uses M1, M2, M3, M4, M8)
    def compute_official_only(row: dict) -> float | None:
        s1, s2, s3, s4, s8 = (get_score(row, m) for m in ("M1", "M2", "M3", "M4", "M8"))
        m4_na = get_status(row, "M4") == "not_applicable"
        if None in (s1, s2, s3, s8) or (not m4_na and s4 is None):
            return None
        x1 = (s1 - 1.0) / 4.0
        x2, x3, x8 = s2 / 5.0, s3 / 5.0, s8 / 5.0
        x4 = 1.0 if m4_na else s4 / 5.0
        return 100.0 * (x1 * x2 * x3) * (0.70 + 0.30 * x4) * (0.90 + 0.10 * x8)

    off_pairs, off_td = [], defaultdict(list)
    for t in MAIN_TASKS:
        for mdl in MODELS:
            vc = compute_official_only(idx[(t, mdl, "cann")])
            vu = compute_official_only(idx[(t, mdl, "cuda")])
            if vc is not None and vu is not None:
                off_pairs.append((vc, vu))
                off_td[t].append(vu - vc)
    off_ep = paired_summary(off_pairs)
    off_ep["task_clustered_ci95_lo"], off_ep["task_clustered_ci95_hi"] = task_clustered_bootstrap_ci(off_td)

    out = {
        "source_results_path": results_path.name,
        "source_results_sha256": sha256_file(results_path),
        "rule_version": raw.get("rule_version"),
        "total_rows": len(rows),
        "main_rows": len(main_rows),
        "g_rows": len(g_rows),
        "z_rows": len(z_rows),
        "status_audit": status_audit,
        "indicator_results_main144": indicator_results,
        "sensitivity_results_main144": sensitivity_results,
        "m3_strict_m2ge4_sensitivity_main144": m3_strict_m2ge4_sensitivity,
        "official_only_no_m5_m6_sensitivity_main144": off_ep,
        "band_sensitivity_main144": band_sensitivity,
        "task_table_all26": task_table,
        "task_g_summary": g_summary,
        "task_z_summary": z_summary,
    }
    out_json.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # Build Markdown Report
    md = []
    md.append("# CHI 2027 R1 — 3-Model Dataset Full Statistical & AC #1 Sensitivity Report")
    md.append("")
    md.append(f"- **Frozen Source**: `{results_path.name}` (`sha256: {out['source_results_sha256'][:16]}...`)")
    md.append(f"- **Rule Version**: `{out['rule_version']}` · **Sample**: 144 primary operational CANN/CUDA episodes (24 tasks A–F, H–Y × 2 ecosystems × 3 models) + 6 separate ROCm/HIP migration episodes (Task G) + 6 conceptual control episodes (Task Z)")
    md.append("- **Models**: DeepSeek-V4.1-Flash, GLM-5.3, Kimi-K3.2")
    md.append("")

    md.append("## 1. AC #1 Primary Composite (`M11_ext`) & Sensitivity Matrix (24 Operational Tasks, N = 144)")
    md.append("")
    md.append("| Variant | Computable | Paired n (ep) | CANN Mean | CUDA Mean | Paired Δ | Episode 95% CI | Task-Clustered 95% CI | Wins (CUDA/CANN/Tie) |")
    md.append("|---|--:|--:|--:|--:|--:|---|---|---|")
    for sname, s in sensitivity_results.items():
        ep = s["episode_paired"]
        md.append(
            f"| `{sname}` | {s['computable_total']}/144 ({s['computable_pct']}%) | {ep['n_pairs']} | "
            f"{ep['cann_mean']:.2f} | {ep['cuda_mean']:.2f} | **{ep['diff_mean']:+.2f}** | "
            f"[{ep['ci95_lo']:+.2f}, {ep['ci95_hi']:+.2f}] | "
            f"[{ep['task_clustered_ci95_lo']:+.2f}, {ep['task_clustered_ci95_hi']:+.2f}] | "
            f"{ep['cuda_higher']} / {ep['cann_higher']} / {ep['tie']} |"
        )
    md.append("")

    md.append("### Per-Model Paired Breakdown on Primary `M11_ext` (All Available Pairs & Common 8-Task Subset)")
    md.append("")
    prim = sensitivity_results["primary_m11_ext"]
    md.append(f"Common matched tasks across all 3 models ({len(prim['common_tasks'])} tasks): `{', '.join(prim['common_tasks'])}`")
    md.append("")
    md.append("| Model | Available Pairs (of 24) | CANN Mean | CUDA Mean | Paired Δ | 95% Bootstrap CI | Common-Task Subset Δ (n) |")
    md.append("|---|--:|--:|--:|--:|---|--:|")
    for mdl in MODELS:
        pm = prim["per_model"][mdl]["paired"]
        cm_sub = prim["common_subset_per_model"][mdl]
        md.append(
            f"| {MODEL_LABELS[mdl]} | {pm['n_pairs']} | {pm['cann_mean']:.2f} | {pm['cuda_mean']:.2f} | "
            f"**{pm['diff_mean']:+.2f}** | [{pm['ci95_lo']:+.2f}, {pm['ci95_hi']:+.2f}] | "
            f"**{cm_sub['diff_mean']:+.2f}** ({cm_sub['n_pairs']}) |"
        )
    md.append("")

    md.append("## 2. Individual Indicators (`M1–M10`) Paired Comparison (24 Operational Tasks, N = 144)")
    md.append("")
    md.append("| Indicator | Scored (of 144) | Paired n | CANN Mean (SD) [Med] | CUDA Mean (SD) [Med] | Paired Δ | Episode 95% CI | Task-Clustered 95% CI | Wins (CUDA/CANN/Tie) |")
    md.append("|---|--:|--:|--:|--:|--:|---|---|---|")
    for m in INDICATORS:
        ir = indicator_results[m]
        ep = ir["episode_paired"]
        sc_n = ir["cann_pooled"]["n"] + ir["cuda_pooled"]["n"]
        md.append(
            f"| **{m}** | {sc_n}/144 | {ep['n_pairs']} | "
            f"{ir['cann_pooled']['mean']:.2f} ({ir['cann_pooled']['sd']:.2f}) [{ir['cann_pooled']['median']:.1f}] | "
            f"{ir['cuda_pooled']['mean']:.2f} ({ir['cuda_pooled']['sd']:.2f}) [{ir['cuda_pooled']['median']:.1f}] | "
            f"**{ep['diff_mean']:+.2f}** | [{ep['ci95_lo']:+.2f}, {ep['ci95_hi']:+.2f}] | "
            f"[{ep['task_clustered_ci95_lo']:+.2f}, {ep['task_clustered_ci95_hi']:+.2f}] | "
            f"{ep['cuda_higher']} / {ep['cann_higher']} / {ep['tie']} |"
        )
    md.append("")

    md.append("### Individual Indicators Paired Δ (CUDA − CANN) by Model")
    md.append("")
    md.append("| Indicator | DeepSeek-V4.1-Flash Δ (n) | GLM-5.3 Δ (n) | Kimi-K3.2 Δ (n) |")
    md.append("|---|---:|---:|---:|")
    for m in INDICATORS:
        cells = []
        for mdl in MODELS:
            pm = indicator_results[m]["per_model"][mdl]["paired"]
            cells.append(f"{pm['diff_mean']:+.2f} ({pm['n_pairs']})")
        md.append(f"| **{m}** | {cells[0]} | {cells[1]} | {cells[2]} |")
    md.append("")

    md.append("## 3. Score-Band Cut-Point Sensitivity (`primary_m11_ext`, 24 Operational Tasks)")
    md.append("")
    md.append("| Band Scheme | Cuts | CANN [B1, B2, B3, B4, B5] | CUDA [B1, B2, B3, B4, B5] |")
    md.append("|---|---|---|---|")
    for bname, bs in band_sensitivity.items():
        c_arr = [bs["cann"][str(k)] for k in range(1, 6)]
        u_arr = [bs["cuda"][str(k)] for k in range(1, 6)]
        md.append(f"| `{bname}` | {bs['cuts']} | {c_arr} | {u_arr} |")
    md.append("")

    md.append("## 4. Task-Level Diagnostic Profile (Strict Model-Matched Pairs on `primary_m11_ext`)")
    md.append("")
    md.append("| Task | Matched Pairs (n) | CANN Paired Mean | CUDA Paired Mean | Matched Δ | CANN M3 / M8 / M7 | CUDA M3 / M8 / M7 |")
    md.append("|---|---:|---:|---:|---:|---|---|")
    for row in task_table:
        cm = f"{row['cann_m11_ext']:.1f}" if row["cann_m11_ext"] is not None else "—"
        um = f"{row['cuda_m11_ext']:.1f}" if row["cuda_m11_ext"] is not None else "—"
        df = f"**{row['diff_m11_ext']:+.1f}**" if row["diff_m11_ext"] is not None else "—"
        ci = row["cann_indicators"]
        ui = row["cuda_indicators"]
        c_str = f"{ci['M3']:.1f} / {ci['M8']:.1f} / {ci['M7']:.1f}"
        u_str = f"{ui['M3']:.1f} / {ui['M8']:.1f} / {ui['M7']:.1f}"
        md.append(f"| **{row['task']}** | {row['paired_n']} | {cm} | {um} | {df} | {c_str} | {u_str} |")

    md.append("")
    md.append("## 5. M3 Eligibility Sensitivity (Strict Direct-Body `max(M2) >= 4` Only)")
    md.append("")
    md.append(
        f"- Excluded operational episodes with scored M3 lacking a `M2 >= 4` entry in a non-empty `M2.documents` list "
        f"(10 episodes peaking at `max(M2) <= 3` plus 1 episode with an empty `M2.documents` list): "
        f"**{m3_strict_m2ge4_sensitivity['excluded_m2_max_le3_count']}** "
        f"(`{', '.join(m3_strict_m2ge4_sensitivity['excluded_episodes'])}`)"
    )
    md.append(
        f"- **M3 strict (`max(M2) >= 4`)**: `n = {m3_s_ep['n_pairs']}` matched pairs, "
        f"Δ = **{m3_s_ep['diff_mean']:+.2f}**, epCI `[{m3_s_ep['ci95_lo']:+.2f}, {m3_s_ep['ci95_hi']:+.2f}]`, "
        f"clCI `[{m3_s_ep['task_clustered_ci95_lo']:+.2f}, {m3_s_ep['task_clustered_ci95_hi']:+.2f}]`"
    )
    md.append(
        f"- **`M11_ext` strict (`max(M2) >= 4`)**: `n = {m11_s_ep['n_pairs']}` matched pairs, "
        f"Δ = **{m11_s_ep['diff_mean']:+.2f}**, epCI `[{m11_s_ep['ci95_lo']:+.2f}, {m11_s_ep['ci95_hi']:+.2f}]`, "
        f"clCI `[{m11_s_ep['task_clustered_ci95_lo']:+.2f}, {m11_s_ep['task_clustered_ci95_hi']:+.2f}]`"
    )

    md.append("")
    md.append("## 6. Official-Channel-Only Sensitivity (Excluding M5 and M6 Completely)")
    md.append("")
    md.append(
        f"- **Official-only (`M1–M4, M8`; no M5/M6)**: `n = {off_ep['n_pairs']}/72` matched pairs "
        f"({100.0 * off_ep['n_pairs'] / 72.0:.1f}%), CANN `{off_ep['cann_mean']:.2f}` vs. CUDA `{off_ep['cuda_mean']:.2f}`, "
        f"Δ = **{off_ep['diff_mean']:+.2f}**, epCI `[{off_ep['ci95_lo']:+.2f}, {off_ep['ci95_hi']:+.2f}]`, "
        f"clCI `[{off_ep['task_clustered_ci95_lo']:+.2f}, {off_ep['task_clustered_ci95_hi']:+.2f}]` "
        f"({off_ep['cuda_higher']} CUDA / {off_ep['cann_higher']} CANN / {off_ep['tie']} Tie)"
    )

    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out_json} and {out_md}")


if __name__ == "__main__":
    main()
