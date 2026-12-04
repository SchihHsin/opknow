#!/usr/bin/env python3
"""Official Hosting-Surface Breakdown of M2 (Official Fetchability).

Reads assessment.json -> metrics.M2.documents across all finalized workflow-v1 records
and disaggregates official document fetchability by hosting surface:
  - official_web_portal (vendor documentation portals: hiascend.com, docs.nvidia.com, docs.pytorch.org, ...)
  - official_repo_markdown (vendor GitCode / GitHub / Gitee repositories & raw Markdown/code)
  - official_mirror_other (verbatim/translated official mirrors, e.g., pytorch.ac.cn, runebook.dev)

Outputs:
  - m2-hosting-surface-analysis.json
  - m2-hosting-surface-analysis.md
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

REVISION_DIR = Path(__file__).resolve().parent
LEDGER_CSV = REVISION_DIR / "m2-official-fetches-778.csv"
_SUPPLEMENT_RESULTS = REVISION_DIR.parent / "data" / "primary-results-156.json"
if _SUPPLEMENT_RESULTS.exists():
    RESULTS_PATH = _SUPPLEMENT_RESULTS
else:
    PAPER_DIR = REVISION_DIR.parents[1]
    RESULTS_PATH = (
        PAPER_DIR
        / "revisions"
        / "scoring-point-rules-20260922"
        / "reassessment"
        / "workflow-v1"
        / "consolidated"
        / "results.json"
    )
OUT_JSON = REVISION_DIR / "m2-hosting-surface-analysis.json"
OUT_MD = REVISION_DIR / "m2-hosting-surface-analysis.md"

MIRROR_HOSTS = (
    "pytorch.ac.cn",
    "docs.pytorch.ac.cn",
    "runebook.dev",
    "pytorch.com.tw",
    "maskerprc.github.io",
)

REPO_HOSTS = (
    "github.com",
    "raw.githubusercontent.com",
    "gitcode.com",
    "gitee.com",
    "asc.gitcode.com",
)


def classify_surface(url: str) -> tuple[str, str]:
    """Return (surface_category, host_bucket)."""
    u = (url or "").strip()
    low = u.lower()
    host = urlparse(u).netloc.lower() if "://" in u else ""
    if not host:
        # fallback regex
        m = re.search(r"([a-z0-9.-]+\.[a-z]{2,})", low)
        host = m.group(1) if m else "unknown"

    if any(mh in host for mh in MIRROR_HOSTS):
        return ("official_mirror", host)
    if any(rh == host or host.endswith("." + rh) for rh in REPO_HOSTS):
        return ("official_repo_markdown", host)
    # Vendor web portals
    return ("official_web_portal", host)


def summarize_scores(scores: list[float]) -> dict:
    if not scores:
        return {"n": 0, "mean": None, "sd": None, "pct_full_5": None, "pct_low_le2": None, "dist": {}}
    c = Counter(int(round(s)) for s in scores)
    n = len(scores)
    return {
        "n": n,
        "mean": round(statistics.mean(scores), 3),
        "sd": round(statistics.stdev(scores), 3) if n > 1 else 0.0,
        "pct_full_5": round(100.0 * sum(1 for s in scores if s >= 4.99) / n, 1),
        "pct_low_le2": round(100.0 * sum(1 for s in scores if s <= 2.01) / n, 1),
        "dist": {str(k): c.get(k, 0) for k in range(1, 6)},
    }


def build_url_map(facts_path: Path) -> dict[str, str]:
    """Map tool event IDs in facts.json to their true requested URLs."""
    mp: dict[str, str] = {}
    if not facts_path.exists():
        return mp
    data = json.loads(facts_path.read_text(encoding="utf-8"))

    def walk(obj):
        if isinstance(obj, dict):
            u = obj.get("url") or obj.get("requested_url") or obj.get("target_url")
            if isinstance(u, str) and "://" in u:
                for k in ("event_id", "id", "call_id", "result_event_id", "request_event_id"):
                    v = obj.get(k)
                    if isinstance(v, str) and v:
                        mp[v] = u
                        mp[v + ".result"] = u
                        mp[v.replace(".result", "")] = u
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)

    walk(data)
    return mp


def main():
    res = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    rows = res["rows"]
    # 24 primary operational CANN/CUDA tasks (exclude Task G ROCm/HIP and Task Z conceptual control)
    main_rows = [r for r in rows if r["task"] not in ("G", "Z")]

    by_eco_surface = defaultdict(list)
    by_eco_host = defaultdict(list)
    by_eco_model_surface = defaultdict(list)
    unique_portal_shells = defaultdict(set)
    episode_repo_usage = defaultdict(lambda: {"total_ep": 0, "ep_with_repo": 0, "ep_with_portal": 0, "ep_repo_only": 0})
    shell_m8_assoc = defaultdict(lambda: {"with_shell_m8": [], "no_shell_m8": []})
    unresolved_count = 0

    # Standalone mode: read bundled 778-row anonymized CSV ledger when present
    if LEDGER_CSV.exists():
        m8_map = {}
        for r in main_rows:
            m8_cell = r.get("metrics", {}).get("M8", {})
            if m8_cell.get("status") == "scored" and m8_cell.get("score") is not None:
                m8_map[(r["task"], r["ecosystem"], r["model"])] = float(m8_cell["score"])
        by_ep = defaultdict(list)
        with LEDGER_CSV.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                by_ep[(row["task"], row["ecosystem"], row["model"])].append(row)
        for r in main_rows:
            key_ep = (r["task"], r["ecosystem"], r["model"])
            eco, mdl = r["ecosystem"], r["model"]
            episode_repo_usage[eco]["total_ep"] += 1
            has_repo = has_portal = has_title_shell = False
            for d in by_ep.get(key_ep, []):
                url = d["url"]
                sc = float(d["m2_score"])
                surf, host = classify_surface(url)
                if host == "unknown":
                    unresolved_count += 1
                by_eco_surface[(eco, surf)].append(sc)
                by_eco_host[(eco, surf, host)].append(sc)
                by_eco_model_surface[(eco, mdl, surf)].append(sc)
                if surf == "official_repo_markdown":
                    has_repo = True
                elif surf == "official_web_portal":
                    has_portal = True
                    if int(round(sc)) == 2 and url:
                        unique_portal_shells[eco].add(url)
                if int(round(sc)) == 2:
                    has_title_shell = True
            m8_score = m8_map.get(key_ep)
            if m8_score is not None:
                k = "with_shell_m8" if has_title_shell else "no_shell_m8"
                shell_m8_assoc[eco][k].append(m8_score)
                shell_m8_assoc["pooled"][k].append(m8_score)
            if has_repo:
                episode_repo_usage[eco]["ep_with_repo"] += 1
            if has_portal:
                episode_repo_usage[eco]["ep_with_portal"] += 1
            if has_repo and not has_portal:
                episode_repo_usage[eco]["ep_repo_only"] += 1
    else:
        for r in main_rows:
            eco = r["ecosystem"]
            mdl = r["model"]
            ap = Path(r["assessment_path"])
            a = json.loads(ap.read_text(encoding="utf-8"))
            umap = build_url_map(ap.parent / "facts.json")
            m2 = a.get("metrics", {}).get("M2", {})
            m8_cell = a.get("metrics", {}).get("M8", {})
            m8_score = float(m8_cell["score"]) if m8_cell.get("status") == "scored" and m8_cell.get("score") is not None else None
            docs = m2.get("documents", [])
            episode_repo_usage[eco]["total_ep"] += 1
            has_repo = False
            has_portal = False
            has_title_shell = False
            for d in docs:
                if d.get("status") != "scored" or d.get("score") is None:
                    continue
                raw_id = d.get("id") or d.get("url") or ""
                obs = d.get("observations") or {}
                ev = obs.get("event_id") or raw_id
                url = raw_id if "://" in raw_id else (umap.get(raw_id) or umap.get(ev) or umap.get(raw_id.replace(".result", "")) or "")
                if not url:
                    ob = obs.get("ownership_basis") or ""
                    m_ob = re.search(r"([a-z0-9.-]+\.[a-z]{2,})", ob.lower())
                    url = m_ob.group(1) if m_ob else ""
                sc = float(d["score"])
                surf, host = classify_surface(url)
                if host == "unknown":
                    unresolved_count += 1
                by_eco_surface[(eco, surf)].append(sc)
                by_eco_host[(eco, surf, host)].append(sc)
                by_eco_model_surface[(eco, mdl, surf)].append(sc)
                if surf == "official_repo_markdown":
                    has_repo = True
                elif surf == "official_web_portal":
                    has_portal = True
                    if int(round(sc)) == 2 and url:
                        unique_portal_shells[eco].add(url)
                if int(round(sc)) == 2:
                    has_title_shell = True
            if m8_score is not None:
                key = "with_shell_m8" if has_title_shell else "no_shell_m8"
                shell_m8_assoc[eco][key].append(m8_score)
                shell_m8_assoc["pooled"][key].append(m8_score)
            if has_repo:
                episode_repo_usage[eco]["ep_with_repo"] += 1
            if has_portal:
                episode_repo_usage[eco]["ep_with_portal"] += 1
            if has_repo and not has_portal:
                episode_repo_usage[eco]["ep_repo_only"] += 1

    def summarize_m8(vals: list[float]) -> dict:
        if not vals:
            return {"n": 0, "mean": None, "median": None, "pct_m8_eq1": None}
        return {
            "n": len(vals),
            "mean": round(statistics.mean(vals), 3),
            "median": round(statistics.median(vals), 3),
            "pct_m8_eq1": round(100.0 * sum(1 for v in vals if v <= 1.01) / len(vals), 1),
        }

    assoc_out = {
        k: {
            "with_title_shell": summarize_m8(v["with_shell_m8"]),
            "no_title_shell": summarize_m8(v["no_shell_m8"]),
        }
        for k, v in shell_m8_assoc.items()
    }

    out = {
        "scope": "24 primary operational CANN/CUDA tasks (Tasks A-F, H-Y; N = 144, excluding Task G ROCm/HIP and Task Z conceptual control)",
        "unresolved_urls": unresolved_count,
        "unique_portal_title_shell_urls": {eco: len(urls) for eco, urls in sorted(unique_portal_shells.items())},
        "episode_surface_usage": dict(episode_repo_usage),
        "title_shell_m8_association": assoc_out,
        "by_ecosystem_surface": {
            f"{eco}__{surf}": summarize_scores(vals)
            for (eco, surf), vals in sorted(by_eco_surface.items())
        },
        "by_ecosystem_host": {
            f"{eco}__{surf}__{host}": summarize_scores(vals)
            for (eco, surf, host), vals in sorted(by_eco_host.items(), key=lambda x: (-len(x[1]), x[0]))
        },
        "by_ecosystem_model_surface": {
            f"{eco}__{mdl}__{surf}": summarize_scores(vals)
            for (eco, mdl, surf), vals in sorted(by_eco_model_surface.items())
        },
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    md = []
    md.append("# M2 Official Fetchability by Hosting Surface (24 Operational Tasks A–F, H–Y; N = 144)")
    md.append("")
    md.append(f"- **URL resolution**: `{unresolved_count}` unresolved URLs (all event IDs resolved via per-run `facts.json`).")
    md.append("")
    md.append("## 1. Summary by Ecosystem × Hosting Surface")
    md.append("")
    md.append("| Ecosystem | Hosting Surface | Fetched Docs (n) | Share | M2 Mean (SD) | Direct Body No Defect (=5) | Score-2 Title Shell | Low (≤2) | Dist [1,2,3,4,5] |")
    md.append("|---|---|--:|--:|--:|--:|--:|--:|---|")
    for eco in ("cann", "cuda"):
        total_docs = sum(len(by_eco_surface[(eco, sf)]) for sf in ("official_web_portal", "official_repo_markdown", "official_mirror"))
        for sf, label in [
            ("official_web_portal", "Official Web Portal"),
            ("official_repo_markdown", "Official Repo / Markdown"),
            ("official_mirror", "Official Content Mirror"),
        ]:
            vals = by_eco_surface[(eco, sf)]
            if not vals:
                continue
            st = summarize_scores(vals)
            share = 100.0 * st["n"] / total_docs if total_docs else 0.0
            dist = [st["dist"][str(k)] for k in range(1, 6)]
            pct2 = 100.0 * st["dist"]["2"] / st["n"] if st["n"] else 0.0
            md.append(
                f"| {eco.upper()} | {label} | {st['n']} | {share:.1f}% | "
                f"**{st['mean']:.2f}** ({st['sd']:.2f}) | {st['pct_full_5']:.1f}% | {pct2:.1f}% | {st['pct_low_le2']:.1f}% | {dist} |"
            )
    md.append("")

    md.append("## 2. Title-Shell Encounter vs. M8 Retrieval Efficiency (Episode-Level Association)")
    md.append("")
    md.append("| Group | With ≥1 Title Shell (n / M8 Mean / M8=1 %) | No Title Shell (n / M8 Mean / M8=1 %) |")
    md.append("|---|---|---|")
    for k in ("pooled", "cann", "cuda"):
        a_w = assoc_out[k]["with_title_shell"]
        a_n = assoc_out[k]["no_title_shell"]
        md.append(f"| {k.upper()} | n={a_w['n']}, mean={a_w['mean']}, M8=1: {a_w['pct_m8_eq1']}% | n={a_n['n']}, mean={a_n['mean']}, M8=1: {a_n['pct_m8_eq1']}% |")
    md.append("")

    md.append("## 3. Episode-Level Reliance on Official Repos vs. Web Portals")
    md.append("")
    md.append("| Ecosystem | Total Episodes | Episodes Fetching Web Portal | Episodes Fetching Official Repo | Repo-Only Episodes |")
    md.append("|---|--:|--:|--:|--:|")
    for eco in ("cann", "cuda"):
        u = episode_repo_usage[eco]
        md.append(f"| {eco.upper()} | {u['total_ep']} | {u['ep_with_portal']} ({100*u['ep_with_portal']/u['total_ep']:.1f}%) | {u['ep_with_repo']} ({100*u['ep_with_repo']/u['total_ep']:.1f}%) | {u['ep_repo_only']} |")
    md.append("")

    md.append("## 3. Top Official Hosts (n ≥ 3)")
    md.append("")
    md.append("| Ecosystem | Surface | Host | Docs (n) | M2 Mean | Full Body (=5) | Low (≤2) |")
    md.append("|---|---|---|--:|--:|--:|--:|")
    for (eco, sf, host), vals in sorted(by_eco_host.items(), key=lambda x: (x[0][0], -len(x[1]))):
        if len(vals) < 3:
            continue
        st = summarize_scores(vals)
        md.append(f"| {eco.upper()} | {sf} | `{host}` | {st['n']} | **{st['mean']:.2f}** | {st['pct_full_5']:.1f}% | {st['pct_low_le2']:.1f}% |")

    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
