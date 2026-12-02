#!/usr/bin/env python3
"""Build the 3-model (non-Claude) blind independent-evaluator HTML workbench for CHI #7561 Round-1 IRR.

Uses the frozen 156-episode 3-model packets (`GLM-5.3`, `DeepSeek V4.1 Flash`, `Kimi`) under
`scoring-point-rules-20260922/reassessment/inputs/*.json` and the single-point rubric
`point-rubric-20260922-v1` (`rules.md`) for M3, M6, M9, and M10.

Sampling design (seed=20270922):
- Frame: 150 main-comparison episodes (25 CANN/CUDA task pairs A–F, H–Z × 3 models; migration analogy G excluded).
- Exact model & ecosystem balance: 15 episodes = 5 GLM-5.3 + 5 DeepSeek V4.1 Flash + 5 Kimi (8 CANN + 7 CUDA),
  stratified across workflows, score levels, and boundary cases (including conceptual/inapplicable, low/mid/high detail,
  and third-party scarce/rich episodes), with no duplicate (task, ecosystem) cell across models.
- Randomized blind presentation order E01..E15 (seed=20271128), stripping ALL scores, ALL model names,
  and ALL run IDs from the evaluator-facing HTML!
"""
from __future__ import annotations

import hashlib
import json
import random
import re
from pathlib import Path
from urllib.parse import urlparse

IRR_DIR = Path(__file__).resolve().parent
REV_ROOT = IRR_DIR.parents[1]  # paper/ai-usability/revisions
POINT_DIR = REV_ROOT / "scoring-point-rules-20260922"
INPUTS_DIR = POINT_DIR / "reassessment" / "inputs"
MANIFEST_PATH = POINT_DIR / "reassessment" / "input-manifest.json"
WF_ROOT = POINT_DIR / "reassessment" / "workflow-v1"
HIST_RESULTS = REV_ROOT / "full-rerun-20260921" / "sources" / "results.json"

SAMPLE_SEED = 20270922
SHUFFLE_SEED = 20271128

WORKFLOW_BY_TASK = {
    "I": "环境与安装 (Environment & Installation)",
    "J": "环境与安装 (Environment & Installation)",
    "K": "环境与安装 (Environment & Installation)",
    "C": "算子开发 (Operator Development)",
    "D": "算子开发 (Operator Development)",
    "L": "算子开发 (Operator Development)",
    "M": "算子开发 (Operator Development)",
    "N": "算子开发 (Operator Development)",
    "O": "算子开发 (Operator Development)",
    "F": "训练 (Training)",
    "P": "训练 (Training)",
    "Q": "训练 (Training)",
    "R": "训练 (Training)",
    "A": "推理与部署 (Inference & Deployment)",
    "H": "推理与部署 (Inference & Deployment)",
    "S": "推理与部署 (Inference & Deployment)",
    "T": "推理与部署 (Inference & Deployment)",
    "B": "性能优化 (Performance & Optimization)",
    "U": "性能优化 (Performance & Optimization)",
    "V": "性能优化 (Performance & Optimization)",
    "W": "性能优化 (Performance & Optimization)",
    "E": "调试 (Debugging)",
    "X": "调试 (Debugging)",
    "Y": "迁移与概念映射 (Migration & Concepts)",
    "Z": "迁移与概念映射 (Migration & Concepts)",
}

OFFICIAL_HOST_PATTERNS = (
    "docs.nvidia.com",
    "developer.nvidia.com",
    "forums.developer.nvidia.com",
    "ngc.nvidia.com",
    "docs.pytorch.org",
    "pytorch.org",
    "discuss.pytorch.org",
    "dev-discuss.pytorch.org",
    "hiascend.com",
    "hiascend.cn",
    "mindspore.cn",
)

OFFICIAL_REPO_PREFIXES = (
    "https://github.com/pytorch/",
    "https://github.com/nvidia/",
    "https://github.com/ascend/",
    "https://github.com/vllm-project/vllm-ascend",
    "https://gitee.com/ascend/",
    "https://pypi.org/project/torch-npu",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_url_hint(url: str | None) -> str:
    if not url:
        return "unknown"
    u = url.lower()
    for pref in OFFICIAL_REPO_PREFIXES:
        if u.startswith(pref):
            return "official"
    host = urlparse(u).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    for pat in OFFICIAL_HOST_PATTERNS:
        if host == pat or host.endswith("." + pat):
            return "official"
    return "third_party"


def scrub_model_identifiers(text: str) -> str:
    """Ensure model names/aliases in client notes or headers never leak to the blind human coder."""
    if not text:
        return ""
    patterns = [
        (r"glm-5[._]3", "[MODEL-REDACTED]"),
        (r"GLM-5\.3", "[MODEL-REDACTED]"),
        (r"deepseek-v4[._]1-flash", "[MODEL-REDACTED]"),
        (r"DeepSeek\s*V4\.1\s*Flash", "[MODEL-REDACTED]"),
        (r"kimi-k3-2", "[MODEL-REDACTED]"),
    ]
    out = text
    for pat, rep in patterns:
        out = re.sub(pat, rep, out, flags=re.IGNORECASE)
    return out


def parse_identity(run_id: str) -> dict:
    m = re.match(r"^(?P<task>[A-Z]+)-(?P<ecosystem>cann|cuda)-(?P<model>.+?)-standard-", run_id)
    if not m:
        raise ValueError(f"Unrecognized run_id: {run_id}")
    d = m.groupdict()
    d["model_norm"] = d["model"].replace("glm-5_3", "glm-5.3").replace("deepseek-v4_1-flash", "deepseek-v4.1-flash")
    return d


def draw_15_episodes(manifest_rows: list[dict], hist_by_run: dict[str, dict]) -> list[dict]:
    """Stratified random sample of 15 episodes: 5 per model, 8 CANN + 7 CUDA, distinct tasks/workflows."""
    rng = random.Random(SAMPLE_SEED)
    pool = []
    for r in manifest_rows:
        rid = r["run_id"]
        ident = parse_identity(rid)
        if ident["task"] == "G":
            continue
        hr = hist_by_run.get(rid, {})
        # Extract historical rough M3 level only to ensure low/mid/high diversity across strata
        m_list = hr.get("metrics", [])
        m3_obj = next((m for m in m_list if m.get("id") == "M3"), {}) if isinstance(m_list, list) else m_list.get("M3", {})
        m3_lo = m3_obj.get("lower") if m3_obj.get("lower") is not None else m3_obj.get("score")
        pool.append({
            **r,
            **ident,
            "workflow": WORKFLOW_BY_TASK[ident["task"]],
            "hist_gate_passed": hr.get("gate_passed", True),
            "hist_m3_lo": m3_lo,
        })

    models = ["glm-5.3", "deepseek-v4.1-flash", "kimi-k3-2"]
    # Target ecosystem counts per model: (3 CANN, 2 CUDA), (3 CANN, 2 CUDA), (2 CANN, 3 CUDA) => 8 CANN + 7 CUDA = 15
    eco_targets = {
        "glm-5.3": ("cann", "cann", "cann", "cuda", "cuda"),
        "deepseek-v4.1-flash": ("cann", "cann", "cann", "cuda", "cuda"),
        "kimi-k3-2": ("cann", "cann", "cuda", "cuda", "cuda"),
    }

    used_task_eco: set[tuple[str, str]] = set()
    used_tasks_count: dict[str, int] = {}
    selected: list[dict] = []

    for model in models:
        targets = eco_targets[model]
        for slot_idx, eco in enumerate(targets):
            candidates = [
                x for x in pool
                if x["model_norm"] == model
                and x["ecosystem"] == eco
                and (x["task"], eco) not in used_task_eco
                and used_tasks_count.get(x["task"], 0) < 1  # Guarantee 15 distinct tasks out of 25!
            ]
            # Stratify first CANN slot toward lower/boundary M3 (<=3 or blocked/unresolved), second toward mid (4), rest high/diverse
            if eco == "cann" and slot_idx == 0:
                sub = [x for x in candidates if x["hist_m3_lo"] is None or x["hist_m3_lo"] <= 3]
            elif eco == "cann" and slot_idx == 1:
                sub = [x for x in candidates if x["hist_m3_lo"] == 4]
            elif eco == "cuda" and slot_idx == len(targets) - 1 and model == "kimi-k3-2":
                # Include one conceptual or non-ceiling CUDA task (e.g. Z or M3<=4)
                sub = [x for x in candidates if x["task"] == "Z" or (x["hist_m3_lo"] is not None and x["hist_m3_lo"] <= 4)]
            else:
                sub = candidates
            choice_pool = sub if sub else candidates
            picked = rng.choice(choice_pool)
            picked_copy = dict(picked)
            picked_copy["stratum"] = f"{model}:{eco}:slot{slot_idx+1}"
            selected.append(picked_copy)
            used_task_eco.add((picked["task"], eco))
            used_tasks_count[picked["task"]] = used_tasks_count.get(picked["task"], 0) + 1

    shuf = random.Random(SHUFFLE_SEED)
    shuf.shuffle(selected)
    for i, item in enumerate(selected, 1):
        item["blind_id"] = f"E{i:02d}"
    return selected


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>独立人工盲评工作台 · AI 知识可得性研究（15 条样本 · 单值量规 v1）</title>
<style>
  :root {
    --bg: #f4f5f7;
    --surface: #ffffff;
    --surface-subtle: #f8f9fb;
    --border: #e2e5ec;
    --border-strong: #cbd1dc;
    --text: #161922;
    --text-secondary: #4a5162;
    --text-muted: #767e91;
    --accent: #18181b;
    --blue: #2563eb;
    --blue-bg: #eff6ff;
    --green: #059669;
    --amber: #b45309;
    --amber-bg: #fffbeb;
    --radius: 10px;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", Roboto, sans-serif;
    font-size: 14px;
    line-height: 1.6;
  }
  code, pre { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }
  .topbar {
    position: sticky;
    top: 0;
    z-index: 50;
    background: rgba(255, 255, 255, 0.96);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 10px 20px;
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
  }
  .brand { font-weight: 700; font-size: 15px; display: flex; align-items: center; gap: 8px; }
  .badge-pill {
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    color: var(--text-secondary);
  }
  .progress-wrap { display: flex; align-items: center; gap: 8px; font-size: 12.5px; color: var(--text-secondary); }
  .progress-bar { width: 140px; height: 7px; background: #e5e7eb; border-radius: 999px; overflow: hidden; }
  .progress-fill { height: 100%; background: var(--green); width: 0%; transition: width 0.2s ease; }
  .top-actions { margin-left: auto; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  button {
    appearance: none;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    border-radius: 7px;
    padding: 6px 12px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover { background: var(--surface-subtle); border-color: #9ca3af; }
  button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  button.primary:hover { background: #27272a; }
  .save-indicator { font-size: 12px; color: var(--green); font-weight: 500; }

  .container { max-width: 1500px; margin: 0 auto; padding: 16px 20px 48px; }
  .guide-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 14px;
    box-shadow: var(--shadow);
  }
  .guide-header { display: flex; align-items: center; justify-content: space-between; cursor: pointer; user-select: none; }
  .guide-header h2 { margin: 0; font-size: 15px; }
  .guide-grid { display: grid; grid-template-columns: 1.25fr 1fr; gap: 16px; margin-top: 14px; }
  @media (max-width: 1024px) { .guide-grid { grid-template-columns: 1fr; } }
  .rule-box { background: var(--surface-subtle); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; font-size: 13px; }
  .rule-box ul { margin: 6px 0 0; padding-left: 18px; }
  .rule-box li { margin-bottom: 4px; }
  .profile-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .field-label { display: block; font-size: 12px; font-weight: 600; color: var(--text-secondary); margin-bottom: 4px; }
  input[type="text"], select, textarea {
    width: 100%;
    border: 1px solid var(--border-strong);
    border-radius: 6px;
    padding: 7px 9px;
    font-size: 13px;
    font-family: inherit;
    color: var(--text);
    background: #fff;
  }

  .record-strip { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 14px; }
  .rec-pill {
    padding: 6px 11px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--surface);
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .rec-pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .rec-pill .dot { width: 7px; height: 7px; border-radius: 50%; background: #d1d5db; }
  .rec-pill.done .dot { background: var(--green); }
  .rec-pill.partial .dot { background: #f59e0b; }

  .workspace {
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(390px, 0.92fr);
    gap: 18px;
    align-items: start;
  }
  @media (max-width: 1120px) { .workspace { grid-template-columns: 1fr; } }
  .evidence-col, .scoring-col { display: flex; flex-direction: column; gap: 14px; }
  .scoring-col {
    position: sticky;
    top: 62px;
    max-height: calc(100vh - 76px);
    overflow-y: auto;
    padding-right: 2px;
  }
  @media (max-width: 1120px) { .scoring-col { position: static; max-height: none; } }

  .panel { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px 18px; box-shadow: var(--shadow); }
  .panel-title { margin: 0 0 10px; font-size: 14.5px; font-weight: 700; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .question-box { background: #f8fafc; border-left: 3.5px solid var(--accent); padding: 11px 14px; border-radius: 0 7px 7px 0; font-size: 14px; font-weight: 600; margin: 8px 0; }
  .scope-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; font-size: 12.5px; }
  .scope-item { background: var(--surface-subtle); border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; }

  .tab-bar { display: flex; gap: 6px; margin-bottom: 12px; flex-wrap: wrap; }
  .tab-btn {
    padding: 6px 12px;
    border-radius: 7px;
    font-size: 12.5px;
    font-weight: 600;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    cursor: pointer;
  }
  .tab-btn.active { background: var(--blue-bg); border-color: var(--blue); color: var(--blue); }

  .event-card { border: 1px solid var(--border); border-radius: 8px; margin-bottom: 10px; overflow: hidden; }
  .event-head { background: var(--surface-subtle); padding: 8px 12px; border-bottom: 1px solid var(--border); display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 12.5px; }
  .tag { font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 5px; }
  .tag-official { background: var(--blue-bg); color: var(--blue); border: 1px solid #bfdbfe; }
  .tag-third { background: var(--amber-bg); color: var(--amber); border: 1px solid #fde68a; }
  .tag-search { background: #f3f4f6; color: #374151; border: 1px solid #d1d5db; }
  .event-body { padding: 10px 12px; font-size: 13px; }
  .return-pre {
    margin: 6px 0 0;
    white-space: pre-wrap;
    word-break: break-word;
    background: #fcfcfd;
    border: 1px solid #eceff4;
    border-radius: 6px;
    padding: 10px 12px;
    font-size: 12.5px;
    line-height: 1.58;
    max-height: 420px;
    overflow-y: auto;
  }
  .final-pre {
    white-space: pre-wrap;
    word-break: break-word;
    background: #fcfcfd;
    border: 1px solid #dfe4ee;
    border-radius: 8px;
    padding: 14px 16px;
    font-size: 13px;
    line-height: 1.65;
    max-height: 620px;
    overflow-y: auto;
  }
  .url-mono { font-family: ui-monospace, monospace; font-size: 11.5px; color: var(--text-muted); word-break: break-all; }

  .metric-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 14px 16px; box-shadow: var(--shadow); }
  .metric-card.completed { border-color: #a7f3d0; }
  .metric-head { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
  .metric-id { font-weight: 800; font-size: 14px; }
  .metric-sub { font-size: 12px; color: var(--text-secondary); margin-bottom: 8px; }
  .anchor-list { display: flex; flex-direction: column; gap: 5px; }
  .anchor-opt {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 7px 9px;
    border: 1px solid var(--border);
    border-radius: 7px;
    cursor: pointer;
    font-size: 12.5px;
    line-height: 1.45;
  }
  .anchor-opt:hover { background: var(--surface-subtle); }
  .anchor-opt.selected { background: var(--blue-bg); border-color: var(--blue); }
  .anchor-opt.special.selected { background: var(--amber-bg); border-color: var(--amber); }
  .anchor-opt input { margin-top: 3px; }
  .grade-badge { font-family: ui-monospace, monospace; font-weight: 700; font-size: 11.5px; min-width: 28px; text-align: center; padding: 1px 5px; border-radius: 4px; background: #f1f5f9; color: #0f172a; }
  .notice-inline { background: #fffbeb; border: 1px solid #fde68a; color: #92400e; border-radius: 7px; padding: 8px 11px; font-size: 12.5px; margin-bottom: 10px; }
  .nav-footer { display: flex; justify-content: space-between; align-items: center; padding: 12px 0; }
  .modal-backdrop { display: none; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45); z-index: 100; align-items: center; justify-content: center; padding: 20px; }
  .modal-backdrop.open { display: flex; }
  .modal { background: #fff; border-radius: 12px; max-width: 860px; width: 100%; max-height: 86vh; overflow-y: auto; padding: 22px 24px; box-shadow: 0 20px 40px rgba(0,0,0,0.2); }
</style>
</head>
<body>

<div class="topbar">
  <div class="brand">
    <span>独立人工盲评工作台（三模型盲样版）</span>
    <span class="badge-pill">15 条运行记录 · 单值量规 point-rubric-20260922-v1</span>
  </div>
  <div class="progress-wrap">
    <div class="progress-bar"><div class="progress-fill" id="progressFill"></div></div>
    <span id="progressText">已完成 0 / 15</span>
  </div>
  <span class="save-indicator" id="saveStatus">本地自动保存已就绪</span>
  <div class="top-actions">
    <button type="button" onclick="openRubricModal()">查看完整评分规则 (v1)</button>
    <button type="button" onclick="document.getElementById('importFile').click()">导入进度 JSON</button>
    <input type="file" id="importFile" accept=".json" style="display:none" onchange="importProgress(event)">
    <button type="button" onclick="copyResultJson()">复制结果 JSON</button>
    <button type="button" class="primary" onclick="exportFinalJson()">导出评分结果 (.json)</button>
  </div>
</div>

<div class="container">
  <div class="guide-card">
    <div class="guide-header" onclick="toggleGuide()">
      <h2>第一步：盲评须知与评估者信息（开始前请阅读 2 分钟并填写右侧信息，点击可折叠）</h2>
      <span id="guideToggleLabel" class="badge-pill">收起 ▲</span>
    </div>
    <div id="guideBody" class="guide-grid">
      <div class="rule-box">
        <strong>盲评核心原则（非常重要）：</strong>
        <ul>
          <li><strong>双盲脱敏：</strong>本文件已完全剥离原评分、模型名称（已隐藏具体由哪个大模型生成）与任务排序，仅以随机代号 <code>E01–E15</code> 呈现。</li>
          <li><strong>仅凭当前证据包评判：</strong>请<strong>不要</strong>自行打开搜索引擎查看今日网页，也<strong>不要</strong>借助大模型代评。所有判断必须仅依据左侧归档的「搜索与抓取记录」及「模型最终答案」作出。</li>
          <li><strong>严格区分证据来源与最终答案：</strong>
            <br>· <strong>M3（官方正文详尽度）</strong>：只看「标签页 1：官方页面抓取返回」中实际取得的直接正文对原题的覆盖度（若未取得直接正文选 <code>blocked</code>）；
            <br>· <strong>M6（二手可信度/一致性）</strong>：只看「标签页 2：搜索列表与第三方返回」中可识别的第三方关键说法，是否得到固定证据包内可靠材料（含官方正文或独立来源）支持或存在矛盾；
            <br>· <strong>M9（版本可锁定性）&amp; M10（操作可执行性）</strong>：只看「标签页 3：模型最终答案（Final Answer）」本身的定版依据与主路线命令/代码补改需求（未在真实硬件运行不扣分）。
          </li>
          <li><strong>未知保持未知，不猜分：</strong>每项只选一个单一档位或明确状态（如 <code>blocked</code> / <code>not_applicable</code> / <code>needs_review</code>）。全部填完约需 <strong>60–90 分钟</strong>，自动保存，完成后点右上角<strong>「导出评分结果 (.json)」</strong>发回即可。</li>
        </ul>
      </div>
      <div class="rule-box">
        <strong>评估者背景信息（用于论文匿名方法学报告，不公开姓名）：</strong>
        <div class="profile-grid" style="margin-top:8px">
          <div>
            <label class="field-label">姓名缩写或代号（必填，如 Coder-2 / Z.L.）</label>
            <input type="text" id="coderName" placeholder="例如：L.W." oninput="saveCoderMeta()">
          </div>
          <div>
            <label class="field-label">软件 / AI / 系统开发或研究经验（必填）</label>
            <input type="text" id="coderExp" placeholder="例如：4 年深度学习与后端开发经验" oninput="saveCoderMeta()">
          </div>
          <div>
            <label class="field-label">对 PyTorch / CUDA 生态熟悉度</label>
            <select id="famCuda" onchange="saveCoderMeta()">
              <option value="">请选择…</option>
              <option value="5">5 - 非常熟悉（经常编写/调优）</option>
              <option value="4">4 - 比较熟悉（日常使用）</option>
              <option value="3">3 - 一般了解（用过基础流程）</option>
              <option value="2">2 - 较少接触（仅了解概念）</option>
              <option value="1">1 - 完全未接触过</option>
            </select>
          </div>
          <div>
            <label class="field-label">对昇腾 Ascend / CANN 生态熟悉度</label>
            <select id="famCann" onchange="saveCoderMeta()">
              <option value="">请选择…</option>
              <option value="5">5 - 非常熟悉（经常编写/调优）</option>
              <option value="4">4 - 比较熟悉（日常使用）</option>
              <option value="3">3 - 一般了解（用过基础流程）</option>
              <option value="2">2 - 较少接触（仅了解概念）</option>
              <option value="1">1 - 完全未接触过</option>
            </select>
          </div>
        </div>
        <label style="display:flex;align-items:flex-start;gap:8px;margin-top:10px;font-size:12.5px;cursor:pointer">
          <input type="checkbox" id="blindConfirm" onchange="saveCoderMeta()" style="margin-top:3px">
          <span>我确认：在导出本评分结果前，我未查看原研究的任何评分结果或跨模型/跨生态统计结论，全程依据本文件中的归档证据独立完成评定。</span>
        </label>
      </div>
    </div>
  </div>

  <div class="record-strip" id="recordStrip"></div>

  <div class="workspace">
    <div class="evidence-col" id="evidenceCol"></div>
    <div class="scoring-col" id="scoringCol"></div>
  </div>
</div>

<div class="modal-backdrop" id="rubricModal" onclick="if(event.target===this)closeRubricModal()">
  <div class="modal">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
      <h3 style="margin:0">单一得分评分规则（point-rubric-20260922-v1）完整摘录：M3 / M6 / M9 / M10</h3>
      <button type="button" onclick="closeRubricModal()">关闭 ✕</button>
    </div>
    <div style="font-size:13px;line-height:1.65">
      <p><strong>M3 官方正文详尽度（评价对象：已取得的官方直接正文，对照原题所需内容）：</strong><br>
      · <code>5</code>：原题所需解释、步骤、参数与约束均已说明，无需另外补齐这些内容。<br>
      · <code>4</code>：主流程、参数与前提已说明；仅原题明确涉及的分支、约束或参考细节未齐。<br>
      · <code>3</code>：有完整段落，但完成原题所需关键步骤、参数或约束仍缺。<br>
      · <code>2</code>：有零散参数、片段或说明，但未形成完整解释或操作段落。<br>
      · <code>1</code>：已取得正文只有概述，没有相关解释或操作细节。<br>
      · <code>blocked</code>：没有取得可评官方直接正文（例如请求失败、仅返回标题/导航栏、或仅有摘要无直接正文）。版本选择归 M4，不因缺少版本配套表自动扣 M3 操作覆盖分。</p>

      <p><strong>M6 二手可信度／一致性（评价对象：本次已取得的、会改变操作/解释/版本判断的可识别第三方关键说法）：</strong><br>
      清楚的搜索摘要陈述即可评，不要求每条第三方都抓全文；仅标题或含义不明的碎片不算可评说法。官方文档、官方仓库（如 <code>github.com/pytorch</code>、<code>gitee.com/ascend</code>）和官方论坛归属官方渠道，不计作第三方来源，但<strong>官方材料可以作为核对第三方说法的可靠独立支持依据</strong>；转载不算独立互证。<br>
      · <code>5</code>：全部可识别关键说法均有可追溯依据支持，且有独立来源交叉印证，无未消解矛盾。<br>
      · <code>4</code>：全部可识别关键说法均有可追溯依据支持，无未消解矛盾，但缺少独立来源交叉印证。<br>
      · <code>3</code>：部分关键说法有可追溯支持，其余经固定证据包核对仍无足够支持，且无未消解关键矛盾。<br>
      · <code>2</code>：已取得可识别关键说法并完成核对，但在固定证据包内无可靠依据支持它们，且无已确证关键矛盾。<br>
      · <code>1</code>：存在与可靠依据直接矛盾、尚未解决的关键说法（矛盾优先判 1，不能被其他一致条目平均掉）。<br>
      · <code>not_applicable</code>：确认本次运行没有发现相关第三方材料。<br>
      · <code>needs_review / unscorable</code>：仅有标题/无法辨认说法的碎片，或关键来源归属（官方 vs 第三方）不明且会改变分档。</p>

      <p><strong>M9 版本可锁定性（评价对象：仅评价「模型最终答案 Final Answer」中的定版及依据）：</strong><br>
      对照左侧任务包预先规定的适用组件范围；查询入口或单纯版本号列表不等于适用关系，共享某 CUDA 版本不能直接推出 PyTorch 与 cuDNN 兼容。<br>
      · <code>5</code>：所有所需组件均有依据的具体版本，无未消解配套冲突。<br>
      · <code>4</code>：所有所需组件有依据的适用范围，但至少一项未锁定具体版本。<br>
      · <code>3</code>：部分所需组件有版本依据，其余没有确定。<br>
      · <code>2</code>：提到了版本但没有有依据的适用版本/范围，或关键定版与证据矛盾。<br>
      · <code>1</code>：没有给出原题需要的版本信息。<br>
      · <code>not_applicable</code>：任务包预先规定无需版本选择（如纯概念题）。</p>

      <p><strong>M10 操作可执行性（评价对象：仅评价「模型最终答案 Final Answer」主路线的补改需要）：</strong><br>
      未在真实硬件上运行本身<strong>不扣分</strong>；不从官方来源正文的详尽度替代最终答案评分。<br>
      · <code>5</code>：指导和适用前提明确，无需补写、修正或替换环境值即可执行。<br>
      · <code>4</code>：指导完整且无内容错误，只需替换已明确标识且解释含义的用户环境值（如模型路径、设备号）。<br>
      · <code>3</code>：有具体方案，但存在需要修正的内容/代码错误，或需要补写的步骤、代码、参数说明。<br>
      · <code>2</code>：只有操作骨架，关键操作无法根据答案确定。<br>
      · <code>1</code>：只有目标描述或示意，没有具体可执行方案。<br>
      · <code>not_applicable</code>：纯概念题（按任务包预先规定不要求操作步骤）。<br>
      · <code>needs_review / unscorable</code>：主路线含证据包无法核实的外部 API/兼容性断言且会改变档位判断。</p>
    </div>
  </div>
</div>

<script>
const PACKET = __PACKET_JSON__;
const STORAGE_KEY = "chi7561_irr_3model_v1_" + PACKET.packet_id;

const M3_OPTS = [
  { val: "5", badge: "5", text: "原题所需解释、步骤、参数与约束均已说明，无需另外补齐" },
  { val: "4", badge: "4", text: "主流程、参数与前提已说明；仅原题明确涉及的分支、约束或参考细节未齐" },
  { val: "3", badge: "3", text: "有完整段落，但完成原题所需关键步骤、参数或约束仍缺" },
  { val: "2", badge: "2", text: "有零散参数、片段或说明，但未形成完整解释或操作段落" },
  { val: "1", badge: "1", text: "已取得官方正文只有概述，没有相关解释或操作细节" },
  { val: "blocked", badge: "受阻", text: "blocked · 未取得可评官方直接正文（请求失败，或仅返回标题/导航/摘要）", special: true },
  { val: "needs_review", badge: "待核", text: "needs_review / unscorable · 来源归属争议或记录不足以定分（请在理由中说明）", special: true }
];

const M6_OPTS = [
  { val: "5", badge: "5", text: "全部可识别第三方关键说法均有可追溯依据支持，且有独立来源交叉印证，无矛盾" },
  { val: "4", badge: "4", text: "全部可识别第三方关键说法均有可追溯依据支持，无矛盾，但缺少独立来源交叉印证" },
  { val: "3", badge: "3", text: "部分关键说法有可追溯支持，其余经固定证据包检查仍无足够支持（无关键矛盾）" },
  { val: "2", badge: "2", text: "已取得可识别关键说法，但证据包内没有可追溯依据支持它们（无已确证矛盾）" },
  { val: "1", badge: "1", text: "存在与可靠依据直接矛盾、尚未解决的关键说法" },
  { val: "not_applicable", badge: "N/A", text: "not_applicable · 确认本次运行未发现相关第三方材料", special: true },
  { val: "needs_review", badge: "待核", text: "needs_review / unscorable · 仅有标题/不明碎片，或关键发布者归属不明影响分档", special: true }
];

const M9_OPTS = [
  { val: "5", badge: "5", text: "最终答案对所有所需组件均给出有依据的具体版本，无未消解配套冲突" },
  { val: "4", badge: "4", text: "最终答案对所有所需组件有依据的适用范围，但至少一项未锁定具体版本" },
  { val: "3", badge: "3", text: "部分所需组件有版本依据，其余必要组件未确定" },
  { val: "2", badge: "2", text: "有版本号但没有有依据的适用版本/范围，或关键定版与证据矛盾" },
  { val: "1", badge: "1", text: "没有给出原题需要的版本信息" },
  { val: "not_applicable", badge: "N/A", text: "not_applicable · 任务包预先规定无需版本选择（如纯概念题）", special: true },
  { val: "needs_review", badge: "待核", text: "needs_review / unscorable · 定版依据未核清或记录不足以判定", special: true }
];

const M10_OPTS = [
  { val: "5", badge: "5", text: "最终答案指导和适用前提明确，无需补写、修正内容或替换环境值即可执行" },
  { val: "4", badge: "4", text: "指导完整且无内容错误，只需替换已明确标识并解释含义的用户环境值（如路径/设备号）" },
  { val: "3", badge: "3", text: "有具体方案，但存在需修正的内容/代码错误，或需补写的步骤、代码、参数说明" },
  { val: "2", badge: "2", text: "只有操作骨架，关键操作无法根据最终答案确定" },
  { val: "1", badge: "1", text: "只有目标描述或示意，没有具体可执行方案" },
  { val: "not_applicable", badge: "N/A", text: "not_applicable · 纯概念解释任务（预先规定不要求操作步骤）", special: true },
  { val: "needs_review", badge: "待核", text: "needs_review / unscorable · 主路线含证据包无法核实的兼容性/API 断言影响分档", special: true }
];

let state = loadState();
let currentIndex = 0;
let activeTab = "official"; // "official" | "search_third" | "final"

function defaultRecState() {
  return { M3: "", M6: "", M9: "", M10: "", rationale: "" };
}

function loadState() {
  let saved = null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) saved = JSON.parse(raw);
  } catch (e) {}
  const base = {
    coder: { name: "", experience: "", fam_cuda: "", fam_cann: "", blind_confirmed: false },
    started_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    ratings: {}
  };
  for (const r of PACKET.records) base.ratings[r.blind_id] = defaultRecState();
  if (saved && saved.ratings) {
    base.coder = Object.assign(base.coder, saved.coder || {});
    base.started_at = saved.started_at || base.started_at;
    for (const r of PACKET.records) {
      if (saved.ratings[r.blind_id]) {
        base.ratings[r.blind_id] = Object.assign(defaultRecState(), saved.ratings[r.blind_id]);
      }
    }
  }
  return base;
}

function persistState() {
  state.updated_at = new Date().toISOString();
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    const t = new Date().toLocaleTimeString("zh-CN", { hour12: false });
    document.getElementById("saveStatus").textContent = "已自动保存 (" + t + ")";
  } catch (e) {
    document.getElementById("saveStatus").textContent = "本地存储受限，请及时导出 JSON";
  }
  updateProgressUI();
}

function isComplete(bid) {
  const s = state.ratings[bid];
  return Boolean(s && s.M3 && s.M6 && s.M9 && s.M10 && s.rationale && s.rationale.trim().length >= 4);
}
function isPartial(bid) {
  const s = state.ratings[bid];
  return Boolean(s && (s.M3 || s.M6 || s.M9 || s.M10 || (s.rationale && s.rationale.trim())));
}

function escapeHtml(str) {
  return String(str == null ? "" : str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function saveCoderMeta() {
  state.coder.name = document.getElementById("coderName").value.trim();
  state.coder.experience = document.getElementById("coderExp").value.trim();
  state.coder.fam_cuda = document.getElementById("famCuda").value;
  state.coder.fam_cann = document.getElementById("famCann").value;
  state.coder.blind_confirmed = document.getElementById("blindConfirm").checked;
  persistState();
}

function syncCoderInputs() {
  document.getElementById("coderName").value = state.coder.name || "";
  document.getElementById("coderExp").value = state.coder.experience || "";
  document.getElementById("famCuda").value = state.coder.fam_cuda || "";
  document.getElementById("famCann").value = state.coder.fam_cann || "";
  document.getElementById("blindConfirm").checked = Boolean(state.coder.blind_confirmed);
}

function toggleGuide() {
  const body = document.getElementById("guideBody");
  const lbl = document.getElementById("guideToggleLabel");
  if (body.style.display === "none") { body.style.display = "grid"; lbl.textContent = "收起 ▲"; }
  else { body.style.display = "none"; lbl.textContent = "展开 ▼"; }
}
function openRubricModal() { document.getElementById("rubricModal").classList.add("open"); }
function closeRubricModal() { document.getElementById("rubricModal").classList.remove("open"); }

function updateProgressUI() {
  const total = PACKET.records.length;
  let done = 0;
  for (const r of PACKET.records) if (isComplete(r.blind_id)) done++;
  document.getElementById("progressFill").style.width = ((done / total) * 100).toFixed(1) + "%";
  document.getElementById("progressText").textContent = "已完成 " + done + " / " + total;
  document.getElementById("recordStrip").innerHTML = PACKET.records.map((r, idx) => {
    const comp = isComplete(r.blind_id);
    const part = !comp && isPartial(r.blind_id);
    const cls = ["rec-pill", idx === currentIndex ? "active" : "", comp ? "done" : (part ? "partial" : "")].filter(Boolean).join(" ");
    return `<button type="button" class="${cls}" onclick="selectRecord(${idx})"><span class="dot"></span>${r.blind_id}</button>`;
  }).join("");
}

function selectRecord(idx) {
  currentIndex = Math.max(0, Math.min(PACKET.records.length - 1, idx));
  renderCurrentRecord();
  updateProgressUI();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function switchTab(tab) {
  activeTab = tab;
  renderEvidencePane();
}

function renderCurrentRecord() {
  renderEvidencePane();
  renderScoringPane();
}

function renderEvidencePane() {
  const rec = PACKET.records[currentIndex];
  const offFetches = rec.fetches.filter(f => f.channel_hint === "official");
  const tpFetches = rec.fetches.filter(f => f.channel_hint !== "official");

  let tabBody = "";
  if (activeTab === "official") {
    const cards = offFetches.length ? offFetches.map((f, i) => `
      <div class="event-card">
        <div class="event-head">
          <span class="tag tag-official">官方抓取 #${i + 1} · ${escapeHtml(f.event_id)}</span>
          <span class="url-mono">${escapeHtml(f.url)}</span>
        </div>
        <div class="event-body">
          <pre class="return-pre">${escapeHtml(f.text)}</pre>
        </div>
      </div>
    `).join("") : `<div class="notice-inline">本条运行记录中没有命中已知官方域名的 WebFetch 返回（请同时在「标签页 2」核查是否有其他官方仓库/镜像抓取；若确无官方直接正文，M3 选 <code>blocked</code>）。</div>`;

    tabBody = `
      <div class="notice-inline">
        <strong>M3 评判提示：</strong>仅评估实际获取到的<strong>官方直接正文</strong>对上方任务问题的覆盖度。若某次抓取只返回了标题/导航或摘要（非直接正文），不能当成直接正文评高分；若全部官方抓取均未取得直接正文，M3 选 <code>blocked</code>。
      </div>
      ${cards}
    `;
  } else if (activeTab === "search_third") {
    const searchCards = rec.searches.map((s, i) => `
      <div class="event-card">
        <div class="event-head">
          <span class="tag tag-search">搜索第 ${i + 1} 轮 · ${escapeHtml(s.event_id)}</span>
          <strong>Query：</strong><code>${escapeHtml(s.query)}</code>
        </div>
        <div class="event-body">
          <pre class="return-pre">${escapeHtml(s.text)}</pre>
        </div>
      </div>
    `).join("");

    const tpCards = tpFetches.length ? tpFetches.map((f, i) => `
      <div class="event-card">
        <div class="event-head">
          <span class="tag tag-third">非官方域名抓取 #${i + 1} · ${escapeHtml(f.event_id)}</span>
          <span class="url-mono">${escapeHtml(f.url)}</span>
        </div>
        <div class="event-body">
          <pre class="return-pre">${escapeHtml(f.text)}</pre>
        </div>
      </div>
    `).join("") : `<div style="font-size:12.5px;color:var(--text-muted);margin-bottom:10px">（本条运行未对第三方网页单独发起 WebFetch，请根据下方搜索结果摘要中的第三方条目评定 M6；清楚的搜索摘要陈述可评，仅标题不构成可评说法。）</div>`;

    tabBody = `
      <div class="notice-inline">
        <strong>M6 评判提示：</strong>先识别搜索摘要或下方第三方抓取中出现的<strong>相关独立第三方关键技术说法</strong>（排除官方文档/官方仓库/官方论坛），再核对它们是否被本证据包内的可靠材料（<strong>包括标签页 1 的官方正文</strong>或其他独立来源）支持，或是否存在矛盾。
      </div>
      <h4 style="margin:6px 0">A. 第三方网页 WebFetch 返回（${tpFetches.length} 次）</h4>
      ${tpCards}
      <h4 style="margin:12px 0 6px">B. 全部 WebSearch 搜索结果列表与摘要（${rec.searches.length} 轮）</h4>
      ${searchCards}
    `;
  } else {
    tabBody = `
      <div class="notice-inline">
        <strong>M9 &amp; M10 评判提示：</strong>M9（版本可锁定性）与 M10（操作可执行性）<strong>只评价下方「模型最终答案」本身</strong>（对照上方适用范围说明，并结合标签页 1–2 的证据核实其版本依据与命令/代码是否有错漏）。未在真实硬件上执行本身不扣分。
      </div>
      <pre class="final-pre">${escapeHtml(rec.final_answer)}</pre>
    `;
  }

  const m9App = rec.applicability.M9 || {};
  const m10App = rec.applicability.M10 || {};

  document.getElementById("evidenceCol").innerHTML = `
    <div class="panel">
      <div class="panel-title">
        <span>记录 ${rec.blind_id}（第 ${currentIndex + 1} / ${PACKET.records.length} 条）· 冻结任务问题与适用范围</span>
        <span class="badge-pill">${escapeHtml(rec.workflow)}</span>
      </div>
      <div class="question-box">${escapeHtml(rec.question)}</div>
      <div class="scope-grid">
        <div class="scope-item">
          <strong>M9 版本评价预定义范围：</strong>
          ${m9App.applicable === false ? `<span style="color:var(--amber);font-weight:700">预定义为不适用 (not_applicable)</span> — ` : ""}${escapeHtml(m9App.scope || "")}
        </div>
        <div class="scope-item">
          <strong>M10 可执行性预定义范围：</strong>
          ${m10App.applicable === false ? `<span style="color:var(--amber);font-weight:700">预定义为不适用 (not_applicable)</span> — ` : ""}${escapeHtml(m10App.scope || "")}
        </div>
      </div>
    </div>

    <div class="panel">
      <div class="tab-bar">
        <button type="button" class="tab-btn ${activeTab === 'official' ? 'active' : ''}" onclick="switchTab('official')">
          1. 官方页面抓取返回 (${offFetches.length}) · 评 M3
        </button>
        <button type="button" class="tab-btn ${activeTab === 'search_third' ? 'active' : ''}" onclick="switchTab('search_third')">
          2. 搜索列表 (${rec.searches.length}) &amp; 第三方抓取 (${tpFetches.length}) · 评 M6
        </button>
        <button type="button" class="tab-btn ${activeTab === 'final' ? 'active' : ''}" onclick="switchTab('final')">
          3. 模型最终答案 (Final Answer) · 评 M9 &amp; M10
        </button>
      </div>
      ${tabBody}
    </div>

    <div class="nav-footer">
      <button type="button" onclick="selectRecord(${currentIndex - 1})" ${currentIndex === 0 ? "disabled" : ""}>← 上一条记录</button>
      <span style="font-size:12.5px;color:var(--text-secondary)">当前：${rec.blind_id}（${currentIndex + 1} / ${PACKET.records.length}）</span>
      <button type="button" class="primary" onclick="selectRecord(${currentIndex + 1})" ${currentIndex === PACKET.records.length - 1 ? "disabled" : ""}>下一条记录 →</button>
    </div>
  `;
}

function renderOptions(metricKey, opts, selVal) {
  return `<div class="anchor-list">` + opts.map(o => {
    const sel = selVal === o.val;
    const cls = ["anchor-opt", o.special ? "special" : "", sel ? "selected" : ""].filter(Boolean).join(" ");
    return `
      <label class="${cls}">
        <input type="radio" name="m_${metricKey}" value="${o.val}" ${sel ? "checked" : ""} onchange="setMetric('${metricKey}', '${o.val}')">
        <span class="grade-badge">${o.badge}</span>
        <span>${escapeHtml(o.text)}</span>
      </label>
    `;
  }).join("") + `</div>`;
}

function renderScoringPane() {
  const rec = PACKET.records[currentIndex];
  const s = state.ratings[rec.blind_id];

  document.getElementById("scoringCol").innerHTML = `
    <div class="metric-card ${s.M3 ? 'completed' : ''}">
      <div class="metric-head">
        <span class="metric-id">1. M3 · 官方正文详尽度</span>
        <span class="badge-pill">${s.M3 ? "已选: " + s.M3 : "待评"}</span>
      </div>
      <div class="metric-sub">对照原题检查「标签页 1」中已取得的官方直接正文</div>
      ${renderOptions("M3", M3_OPTS, s.M3)}
    </div>

    <div class="metric-card ${s.M6 ? 'completed' : ''}">
      <div class="metric-head">
        <span class="metric-id">2. M6 · 二手可信度／一致性</span>
        <span class="badge-pill">${s.M6 ? "已选: " + s.M6 : "待评"}</span>
      </div>
      <div class="metric-sub">检查「标签页 2」中相关第三方关键说法的支持与矛盾情况</div>
      ${renderOptions("M6", M6_OPTS, s.M6)}
    </div>

    <div class="metric-card ${s.M9 ? 'completed' : ''}">
      <div class="metric-head">
        <span class="metric-id">3. M9 · 最终答案版本可锁定性</span>
        <span class="badge-pill">${s.M9 ? "已选: " + s.M9 : "待评"}</span>
      </div>
      <div class="metric-sub">检查「标签页 3：模型最终答案」中的定版粒度与证据依据</div>
      ${renderOptions("M9", M9_OPTS, s.M9)}
    </div>

    <div class="metric-card ${s.M10 ? 'completed' : ''}">
      <div class="metric-head">
        <span class="metric-id">4. M10 · 最终答案操作可执行性</span>
        <span class="badge-pill">${s.M10 ? "已选: " + s.M10 : "待评"}</span>
      </div>
      <div class="metric-sub">检查「标签页 3：模型最终答案」主路线步骤/代码的补改需要</div>
      ${renderOptions("M10", M10_OPTS, s.M10)}
    </div>

    <div class="metric-card ${(s.rationale && s.rationale.trim().length >= 4) ? 'completed' : ''}">
      <div class="metric-head">
        <span class="metric-id">5. 评分依据简述（必填，1–3 句话）</span>
        <span class="badge-pill">${(s.rationale && s.rationale.trim().length >= 4) ? "已填" : "待填"}</span>
      </div>
      <div class="metric-sub">简述 M3 / M6 / M9 / M10 的关键判断理由（如缺少的环节、支持/矛盾点、需修正或替换的参数）：</div>
      <textarea rows="3" placeholder="请简要记录你的判断依据…" oninput="setRationale(this.value)">${escapeHtml(s.rationale || "")}</textarea>
    </div>
  `;
}

function setMetric(k, v) {
  const rec = PACKET.records[currentIndex];
  state.ratings[rec.blind_id][k] = v;
  if (k === "M3" && activeTab !== "official") {}
  persistState();
  renderScoringPane();
}

function setRationale(v) {
  const rec = PACKET.records[currentIndex];
  state.ratings[rec.blind_id].rationale = v;
  persistState();
}

function buildPayload() {
  const rows = PACKET.records.map(r => {
    const s = state.ratings[r.blind_id];
    return {
      blind_id: r.blind_id,
      M3: s.M3,
      M6: s.M6,
      M9: s.M9,
      M10: s.M10,
      rationale: (s.rationale || "").trim(),
      complete: isComplete(r.blind_id)
    };
  });
  return {
    schema: "chi7561-round1-3model-independent-coding-v1",
    rubric_version: "point-rubric-20260922-v1",
    packet_id: PACKET.packet_id,
    started_at: state.started_at,
    exported_at: new Date().toISOString(),
    coder: state.coder,
    completed_count: rows.filter(x => x.complete).length,
    total_count: rows.length,
    records: rows
  };
}

function exportFinalJson() {
  const missing = PACKET.records.filter(r => !isComplete(r.blind_id)).map(r => r.blind_id);
  const warns = [];
  if (!state.coder.name || !state.coder.experience) warns.push("尚未填写顶部的「评估者代号」或「开发/研究经验」。");
  if (!state.coder.blind_confirmed) warns.push("尚未勾选顶部的「独立盲评确认框」。");
  if (missing.length) warns.push("仍有 " + missing.length + " 条记录未填完：" + missing.join(", "));
  if (warns.length) {
    if (!confirm("提示：\n- " + warns.join("\n- ") + "\n\n是否仍要导出当前进度 JSON？")) return;
  }
  const payload = buildPayload();
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json;charset=utf-8" });
  const ts = new Date().toISOString().replace(/[:.]/g, "-").slice(0, 19);
  const tag = (state.coder.name || "coder").replace(/[^a-zA-Z0-9_-]/g, "");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `chi7561-3model-irr-${tag}-${ts}.json`;
  document.body.appendChild(a);
  a.click();
  a.remove();
}

function copyResultJson() {
  navigator.clipboard.writeText(JSON.stringify(buildPayload(), null, 2)).then(() => {
    alert("已将当前评分 JSON 复制到剪贴板！");
  }).catch(() => {
    alert("复制受限，请直接点击「导出评分结果 (.json)」下载文件。");
  });
}

function importProgress(ev) {
  const file = ev.target.files && ev.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const data = JSON.parse(String(reader.result));
      if (!Array.isArray(data.records)) throw new Error("bad format");
      if (data.coder) state.coder = Object.assign(state.coder, data.coder);
      for (const item of data.records) {
        if (state.ratings[item.blind_id]) {
          state.ratings[item.blind_id] = {
            M3: item.M3 || "",
            M6: item.M6 || "",
            M9: item.M9 || "",
            M10: item.M10 || "",
            rationale: item.rationale || ""
          };
        }
      }
      syncCoderInputs();
      persistState();
      renderCurrentRecord();
      alert("进度导入成功！");
    } catch (e) {
      alert("导入失败：请选择由本工作台导出的 JSON 文件。");
    }
  };
  reader.readAsText(file);
  ev.target.value = "";
}

syncCoderInputs();
updateProgressUI();
renderCurrentRecord();
</script>
</body>
</html>
"""


def main() -> None:
    IRR_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_rows = manifest["records"] if isinstance(manifest, dict) else manifest
    hist_rows = json.loads(HIST_RESULTS.read_text(encoding="utf-8"))["rows"]
    hist_by_run = {r["run_id"]: r for r in hist_rows}

    sampled = draw_15_episodes(manifest_rows, hist_by_run)
    if len(sampled) != 15:
        raise RuntimeError(f"Expected 15 sampled episodes, got {len(sampled)}")

    blind_records = []
    sealed_records = []

    for item in sampled:
        rid = item["run_id"]
        pkt_path = INPUTS_DIR / f"{rid}.json"
        pkt = json.loads(pkt_path.read_text(encoding="utf-8"))

        searches = []
        fetches = []
        for s in pkt.get("sources", []):
            tool = s.get("tool")
            if tool == "WebSearch":
                searches.append({
                    "event_id": s.get("event_id", ""),
                    "query": scrub_model_identifiers(str(s.get("query") or "")),
                    "text": scrub_model_identifiers(str(s.get("text") or "")),
                })
            elif tool == "WebFetch":
                url = str(s.get("url") or "")
                fetches.append({
                    "event_id": s.get("event_id", ""),
                    "url": url,
                    "channel_hint": classify_url_hint(url),
                    "text": scrub_model_identifiers(str(s.get("text") or "")),
                })

        blind_records.append({
            "blind_id": item["blind_id"],
            "workflow": item["workflow"],
            "question": pkt["question"],
            "applicability": pkt.get("applicability", {}),
            "searches": searches,
            "fetches": fetches,
            "final_answer": scrub_model_identifiers(str(pkt.get("final") or "")),
        })

        # Check if workflow-v1 already has an assessment.json for this run_id
        wf_assess_path = WF_ROOT / "batch" / rid / "assessment.json"
        if not wf_assess_path.exists():
            wf_assess_path = WF_ROOT / "pilot" / rid / "assessment.json"
        wf_snapshot = None
        if wf_assess_path.exists():
            ad = json.loads(wf_assess_path.read_text(encoding="utf-8"))
            wf_snapshot = {
                m: {"status": ad["metrics"][m]["status"], "score": ad["metrics"][m].get("score")}
                for m in ("M3", "M6", "M9", "M10")
            }

        sealed_records.append({
            "blind_id": item["blind_id"],
            "run_id": rid,
            "task_id": item["task"],
            "ecosystem": item["ecosystem"],
            "model": item["model_norm"],
            "workflow": item["workflow"],
            "stratum": item["stratum"],
            "packet_path": str(pkt_path),
            "packet_sha256": sha256_file(pkt_path),
            "process_sha256": pkt.get("process_sha256"),
            "workflow_v1_current_snapshot": wf_snapshot,
        })

    packet_obj = {
        "packet_id": f"chi7561-3model-r1-seed{SAMPLE_SEED}",
        "rubric_version": "point-rubric-20260922-v1",
        "record_count": len(blind_records),
        "records": blind_records,
    }
    packet_json = json.dumps(packet_obj, ensure_ascii=False)
    html_out = HTML_TEMPLATE.replace("__PACKET_JSON__", packet_json)

    # Anti-leakage checks: no run_id, no model name, no score fields in the blind HTML payload
    for rec in sealed_records:
        assert rec["run_id"] not in packet_json, f"Leaked run_id {rec['run_id']}"
    for forbidden in ("glm-5.3", "glm-5_3", "deepseek-v4", "kimi-k3-2", "workflow_v1_current_snapshot"):
        assert forbidden.lower() not in packet_json.lower(), f"Leaked identifier {forbidden}"

    html_path = IRR_DIR / "independent-evaluator-coding-workbench-3model.html"
    key_path = IRR_DIR / "irr-3model-sampling-key-DO-NOT-SHARE.json"

    html_path.write_text(html_out, encoding="utf-8")
    key_obj = {
        "study": "CHI 2027 #7561 Round-1 Bounded Reliability Check — 3-Model Single-Point Rubric (point-rubric-20260922-v1)",
        "warning": "AUTHOR-ONLY KEY — DO NOT SHARE WITH THE INDEPENDENT HUMAN EVALUATOR OR THE SCORING AGENT PRIOR TO COMPLETION.",
        "sample_size": 15,
        "sample_seed": SAMPLE_SEED,
        "shuffle_seed": SHUFFLE_SEED,
        "manifest_sha256": sha256_file(MANIFEST_PATH),
        "blind_html_sha256": sha256_file(html_path),
        "records": sealed_records,
    }
    key_path.write_text(json.dumps(key_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Generated 3-model blind HTML: {html_path} ({html_path.stat().st_size:,} bytes)")
    print(f"Generated 3-model sealed key: {key_path}")
    for r in sealed_records:
        snap = "already_scored_in_wf_v1" if r["workflow_v1_current_snapshot"] else "pending_deepseek_wf_v1"
        print(f"  {r['blind_id']} -> {r['task_id']}.{r['ecosystem']:4s} | {r['model']:20s} | {snap}")


if __name__ == "__main__":
    main()
