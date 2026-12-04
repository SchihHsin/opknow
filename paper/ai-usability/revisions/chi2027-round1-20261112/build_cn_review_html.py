#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained Chinese full-text review HTML of the finalized CHI 2027 R1 manuscript.

Matches the typography, layout, collapsible #review-toc sidebar, and scrollspy
of paper/ai-usability/manuscript-cn-review-changes.html, with all 7 figures
embedded as base64 PNGs.
"""
from __future__ import annotations

import base64
import html as html_lib
from pathlib import Path

from build_response_letter_html import md_to_html

REV = Path(__file__).resolve().parent
FIG_DIR = REV / "figures-3model"
OUT_HTML = REV / "manuscript-cn-r1-review.html"
RESP_MD = REV / "response-letter-r1-cn.md"


def img_data(name: str) -> str:
    b = (FIG_DIR / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(b).decode("ascii")


def main():
    f_framework = img_data("figure-1-framework-en.png")
    f_ind = img_data("fig1_indicator_forest.png")
    f_m2 = img_data("fig2_m2_bimodal_m8_cost.png")
    f_m11 = img_data("fig3_m11_models_sensitivity.png")
    f_task = img_data("fig4_task_dumbbell.png")
    f_spa = img_data("fig6_spa_parity_design.png")
    f_recipe = img_data("fig7_workflow_recipe_design.png")
    f_agent = img_data("fig8_agent_interaction_design.png")
    resp_body, resp_toc = md_to_html(RESP_MD.read_text(encoding="utf-8"))
    resp_toc_items = "\n".join(
        f'      <li class="toc-{lvl}"><a href="#{hid}">{html_lib.escape(lbl)}</a></li>'
        for lvl, hid, lbl in resp_toc
    )

    html = f"""<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="zh-CN" xml:lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes" />
  <title>中文全文审阅稿 · CHI 2027 R1 修订定稿版</title>
<style>
:root{{color-scheme:light;--ink:#24313d;--muted:#536574;--line:#dce3e7;--accent:#176253}}
*{{box-sizing:border-box}}html{{background:#f0f3f5}}body{{max-width:1060px;margin:36px auto 80px;padding:48px 76px 64px;background:white;color:var(--ink);font:17px/1.85 Georgia,"Noto Serif CJK SC","Songti SC","PingFang SC",serif;box-shadow:0 10px 40px #152b3b0d}}
.edition{{font:13px/1.5 system-ui,sans-serif;letter-spacing:.04em;color:var(--muted);border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:30px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
.r1-banner{{background:#f3f8f6;border:1px solid #cce2db;border-left:4px solid var(--accent);border-radius:8px;padding:14px 18px;margin:0 0 28px;font:14px/1.7 system-ui,sans-serif;color:#27443d}}
.r1-banner strong{{color:#134c40}}
h1{{font-size:30px;line-height:1.35;letter-spacing:-.015em;margin:0 0 12px}}
.authors{{font:15px/1.6 system-ui,sans-serif;color:var(--muted);margin:0;letter-spacing:.02em}}
.affiliation{{font:13px/1.6 system-ui,sans-serif;color:var(--muted);margin:3px 0 30px}}
h2{{font-size:23px;line-height:1.5;margin:46px 0 18px;padding-top:14px;border-top:1px solid var(--line)}}
h3{{font-size:18.5px;line-height:1.6;margin:28px 0 12px;color:var(--accent)}}
p{{margin:0 0 16px}}
ul,ol{{margin:0 0 18px;padding-left:24px}}
li{{margin:0 0 8px}}
a{{color:#176d70;text-decoration-thickness:1px;text-underline-offset:3px}}
strong{{color:#173c36}}
figure{{margin:28px 0;text-align:center}}
figure img{{display:block;width:100%;height:auto;border:1px solid #edf1f3;border-radius:6px}}
figcaption{{font:13.5px/1.65 system-ui,sans-serif;color:var(--muted);margin-top:10px;text-align:left}}
table{{width:100%;border-collapse:collapse;margin:22px 0;font:13.5px/1.6 system-ui,sans-serif;table-layout:fixed}}
th,td{{padding:9px 11px;border:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
th{{background:#eef4f2;text-align:left;font-weight:700;color:#1b3e37}}
tbody tr:nth-child(even){{background:#fafcfc}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
code{{font:86%/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;background:#f2f4f6;padding:1px 4px;border-radius:3px}}
.eq-box{{background:#f8fafb;border:1px solid var(--line);border-radius:8px;padding:14px 18px;margin:18px 0;font:16px/1.7 Georgia,serif;text-align:center;overflow-x:auto}}
body{{counter-reset:fig}}figure{{counter-increment:fig}}figcaption::before{{content:"图 " counter(fig) "　";font-weight:bold;color:#173c36}}
@media screen{{body{{width:calc(100% - 40px);max-width:1060px;margin-left:auto;margin-right:auto;padding-left:36px;padding-right:36px}}}}
#review-toc{{position:fixed;left:16px;top:24px;bottom:24px;width:248px;z-index:1000;display:flex;flex-direction:column;background:#fff;border:1px solid #d9e0f2;border-radius:12px;box-shadow:0 4px 20px #1b29440d;font:14px/1.6 system-ui,sans-serif;color:#293346}}
#review-toc nav{{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:8px 10px 16px;scrollbar-width:none}}
#review-toc nav::-webkit-scrollbar{{width:0;height:0}}
#review-toc nav:hover,#review-toc nav.is-scrolling{{scrollbar-width:thin}}
#review-toc nav:hover::-webkit-scrollbar,#review-toc nav.is-scrolling::-webkit-scrollbar{{width:8px;height:8px}}
#review-toc nav::-webkit-scrollbar-thumb{{background:#b8c1d2;border:2px solid transparent;border-radius:999px;background-clip:padding-box}}
.review-toc-title{{padding:15px 18px 12px;border-bottom:1px solid #edf0f5;font-weight:700;color:#344a87;display:flex;align-items:center;justify-content:space-between;gap:8px}}
#review-toc ol{{list-style:none;margin:0;padding:0}}
#review-toc a{{display:block;padding:6px 10px;border-radius:6px;color:#465069;text-decoration:none;overflow-wrap:anywhere}}
#review-toc .toc-sub a{{padding-left:22px;font-size:12.8px;color:#697386}}
#review-toc .toc-main a{{font-weight:600;margin-top:3px}}
#review-toc a:hover,#review-toc a:focus-visible{{background:#f1f4fb;outline:2px solid #a9b9e2;outline-offset:-2px}}
#review-toc a[aria-current="location"]{{background:#e9efff;color:#294b98}}
#review-toc-toggle{{font:inherit;font-size:12px;color:#465069;background:#f1f4fb;border:1px solid #d9e0f2;border-radius:6px;padding:4px 8px;cursor:pointer;white-space:nowrap}}
h2,h3{{scroll-margin-top:24px}}
@media screen and (max-width:900px){{#review-toc{{width:196px;left:12px;top:12px;bottom:12px}}}}
@media screen and (max-width:600px){{#review-toc{{width:132px;left:8px;font-size:12px}}body{{width:calc(100% - 16px);padding:20px 14px;font-size:15px}}}}
@media(prefers-reduced-motion:no-preference){{html{{scroll-behavior:smooth}}}}
@media print{{#review-toc{{display:none!important}}body{{width:auto;margin:0;padding:0;box-shadow:none;max-width:none;font-size:10.5pt}}}}
body.review-toc-collapsed #review-toc{{width:auto;bottom:auto}}
body.review-toc-collapsed #review-toc nav,body.review-toc-collapsed .review-toc-title-text{{display:none}}
body.review-toc-collapsed #review-toc .review-toc-title{{padding:8px;border:0}}
body.review-toc-collapsed{{padding-top:72px}}
.tab-bar{{display:flex;gap:10px;align-items:center;margin:0 0 22px;padding-bottom:16px;border-bottom:1px solid var(--line);flex-wrap:wrap}}
.tab-btn{{font:600 14px/1.4 system-ui,sans-serif;padding:8px 18px;border-radius:999px;border:1px solid #cbd5e1;background:#f8fafc;color:#334155;cursor:pointer;transition:all .15s}}
.tab-btn:hover{{border-color:var(--accent);color:var(--accent)}}
.tab-btn.active{{background:var(--accent);border-color:var(--accent);color:#fff}}
.tab-pane{{display:none}}
.tab-pane.active{{display:block}}
blockquote{{margin:20px 0 14px;padding:12px 18px;background:#f7f9fb;border-left:4px solid #344a87;border-radius:0 8px 8px 0;color:#2c3a4f;font-size:15.5px}}
blockquote p:last-child{{margin-bottom:0}}
hr{{border:0;border-top:1px solid var(--line);margin:28px 0}}
.math{{font-style:italic;font-family:Georgia,serif}}
</style>
</head>
<body>
<div class="edition">
  <span>CHI 2027 Round-1 Major Revision 定稿审阅台（论文中文全文 + Response Letter 合一版）</span>
  <span>Submission #7561 · 实时同步 <code>response-letter-r1-cn.md</code></span>
</div>

<div class="tab-bar" role="tablist" aria-label="审阅文档切换">
  <button class="tab-btn active" type="button" role="tab" aria-selected="true" data-tab="paper">📄 论文中文全文</button>
  <button class="tab-btn" type="button" role="tab" aria-selected="false" data-tab="response">✉️ 回复信（中文）</button>
</div>

<div id="pane-paper" class="tab-pane active">
  <span>对应源码：<code>working-source/main.tex</code>（3 个不同系列可检索模型 156 条 · 双人独立盲评 IRR）</span>
</div>

<div class="r1-banner">
  <strong>审阅提示（R1 核心修订对齐）</strong>：本稿已完整落实 AC #1–#4 全部强制修改要求——① 主指数 <code>M11_ext</code> 已剔除 M7（M7 单独作为协变量报告）并将 M1=1 归零化，附 8 变体与 4 阈值敏感性检验；② 全部 156 条已切换为 <code>DeepSeek-V4.1-Flash / GLM-5.3 / Kimi-K3.2</code> 三模型单点量规数据集，新增 <strong>H1（企业训推专家）+ H2（高校算子开发者）</strong> 15 题双人独立盲评 IRR 与分歧裁决；③ 重点揭示了官方 Web 门户 <strong>32.8% vs. 1.9% 标题壳双峰断崖（M2 → M8）</strong> 与 <strong>4 倍模型交互差异</strong>；④ 全文已压缩精简 20% 以上，设计示意图收口为未评估的潜在应用。
</div>

<h1>AI 能找到开发者所需的知识吗？开发者生态中面向 AI 的知识可得性的定义与度量</h1>
<div class="authors">Anonymous Author(s)（匿名审稿版）</div>
<div class="affiliation">CHI 2027 Round-1 Revision · Submission #7561</div>

<h2 id="摘要">摘要</h2>
<p>开发者日益广泛地将技术检索与故障排查委托给检索增强型 AI Agent，但可用辅助取决于任务相关知识能否被发现、抓取并完成版本核验。本文将<strong>面向 AI 的知识可得性</strong>概念化为来源、托管面、工具与 Agent 的关系性属性，并提出包含十项分项指标（M1–M10）、剔除模型先验的外部综合指数（M11<sub>ext</sub>）与可审计证据链的探索性诊断协议。跨 26 类 AI 加速任务、双生态（CANN、CUDA/PyTorch）与三个不同系列的可检索大语言模型的 156 条记录显示：在 24 项主操作任务上，CUDA 展现温和外部优势（ΔM11<sub>ext</sub> = +5.25，按任务聚类 95% CI [+0.57, +9.70]），跨模型幅度为 +1.22 至 +10.36。托管面拆解揭示了双峰门户断崖——CANN Web 门户 34.8% 的抓取仅返回标题壳，而 CUDA 仅 2.1%——与检索代价升高（M8）及官方详尽度缺口（M3）密切关联，而版本清晰度（M4）接近持平。本文报告了有边界的双人人工信度核验并讨论了作用域明确的设计启示。（英文摘要精简至 149 词，满足 CHI 2027 150 词上限。）</p>

<h2 id="关键词">关键词</h2>
<p>面向 AI 的知识可得性；开发者生态；技术文档；信息寻径；AI Agent；诊断测量</p>

<h2 id="引言">1. 引言</h2>
<p>开发者在日常编程中，需要将检索、阅读文档、解读报错信息与适配示例代码交织在一起（Brandt 等, 2009；Ko 等, 2007；Sillito 等, 2008）。一份技术资料是否有用，取决于它是否契合当前任务：命令需要有效的选项，API 调用需要兼容的版本，错误说明需要可执行的排查线索。仅仅“存在文档”远不足以保证其可用性。</p>
<p>具备检索与工具调用能力的编程 Agent 重塑了开发者穿越知识环境的路径（Robbes 等, 2026）。开发者不再自己打开十几个标签页，而是描述目标或报错，将搜索、网页读取与信息整合委托给 Agent。关于 AI 编程助手的实证研究表明，这种委托加速了代码起草，却将开发者的精力转移到了“核验生成建议是否有可靠依据、是否兼容本地环境、是否存在隐蔽错误”上（Vaithilingam 等, 2022；Barke 等, 2023；Ross 等, 2023；Mozannar 等, 2024）。当 Agent 面对难以读取的网页或笼统的报错指南、转而静默调用自身参数记忆来“补齐”答案时，开发者便难以分辨哪些步骤建立在可核查的外部证据上，哪些只是未经验证的模型推断。</p>
<p>因此，开发者平台、文档门户与编程 Agent 的建设者面临着一个仅靠“答案准确率”无法回答的诊断问题。两份同样有缺陷的 Agent 回答，可能源自截然不同的断点：官方指南未被搜索排到前位、动态 Web 门户只向抓取工具返回了标题壳、可读页面缺少具体命令，或并存的多套版本树掩盖了兼容性关系；反之，Agent 也可能靠先验记忆或社区镜像给出看似合理的回答，从而掩盖官方资料的严重失灵。</p>
<p>我们将这些底层条件概念化为<strong>面向 AI 的知识可得性</strong>：<em>在明确的检索条件下，一个指定的 Agent 及工具配置能够发现、取得任务相关技术知识，并评估其适用性的程度</em>。该构念在本质上是<strong>关系性的</strong>——它既不单纯属于某个文档网站，也不单纯属于某个模型，而属于特定时间点上开发任务、知识环境与检索配置三者之间的交互。至关重要的是，<strong>模型的内部知识无法让一个不可获取的外部来源变得可得</strong>：因此，我们的协议将外部知识可得性与模型先验知识明确分离，输出的是<strong>附带证据链的可得性画像（availability profile with an evidence trail）</strong>，而非单一、不透明的跑分。</p>
<p>本文将本研究定位为面向 HCI 社区的探索性方法论与实证贡献（Wobbrock &amp; Kientz, 2016），回答两个研究问题：</p>
<ul>
  <li><strong>RQ1（方法论）：</strong> 如何将面向 AI 的知识可得性定义并操作化为一套可检查、任务级的诊断协议，从而将来源属性、托管呈现面障碍、检索代价、模型先验知识与回答质量分离开来？</li>
  <li><strong>RQ2（实证诊断）：</strong> 将该协议应用于 AI 加速计算开发任务时，揭示了跨生态、跨托管面、跨任务与跨模型的哪些知识可得性模式，以及由此引出哪些潜在的设计启示？</li>
</ul>
<p>为回答 RQ1 与 RQ2，我们在证据优先的单点评分量规下操作化了十项序数指标（M1–M10），重构了剔除模型先验（M7）并将未发现官方来源映射为 0 的外部证据综合指数（M11<sub>ext</sub>），并将其应用于涵盖 26 类任务、两个生态（昇腾 CANN 与 NVIDIA CUDA/PyTorch）及三个不同系列的可检索大语言模型（<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code>、<code>Kimi-K3.2</code>）的 156 条记录。本文贡献包括：（1）一个边界清晰的构念，将知识可得性与 IR/RAG 准确率、人类文档易用性及 Agent 执行基准区分开；（2）一套可检查、严格不插补的诊断协议，辅以敏感性验证与有边界的双人独立人工可靠性核验；（3）一项跨多模型的实证诊断，揭示了 Web 门户双峰抓取断崖与显著的模型—生态交互效应，并给出作用域明确、待评估的文档与 Agent 界面设计示例。</p>

<h2 id="相关研究">2. 相关研究与构念边界</h2>
<h3 id="信息寻径与文档">2.1 开发者信息寻径与文档质量</h3>
<p>信息寻径理论将人类在信息斑块间的导航行为与信息气味及预期价值联系起来（Pirolli &amp; Card, 1999），并已被专门拓展至程序员在调试代码与阅读文档时的寻径过程（Lawrance 等, 2013）。经典研究记录了开发者问题随任务状态的动态演化（Brandt 等, 2009；Ko 等, 2007；Sillito 等, 2008），而 API 学习研究则指出歧义、不完整与过时是文档最普遍的失效形式（Robillard, 2009；Maalej &amp; Robillard, 2013；Uddin &amp; Robillard, 2015；Aghajani 等, 2019）。社区问答虽能在一定程度上补充官方指南的缺口（Treude &amp; Robillard, 2016），却也常引入版本漂移与未经核验的断言。</p>
<p>本研究将这一脉络拓展至<strong>委托式信息寻径</strong>——由 AI Agent 中介开发者与文档之间的访问。需要强调的是，我们不将机器可抓取性等同于人类可读性：重度客户端渲染的门户对人类浏览器而言也许易于导航，对抓取工具却可能完全不透明；反之，纯 Markdown 仓库对 Agent 极易解析，却可能让人类新手难以定位（Flores-Saviaga 等, 2025）。近期社区提出的 <code>/llms.txt</code> 等网页标准（Howard, 2024）也正是意识到了这一分化，倡议在人类门户之外提供结构化、机器可读的文档索引。</p>

<h3 id="编程辅助与基准">2.2 AI 编程辅助、RAG 评估与 Agent 基准</h3>
<p>关于 AI 编程助手的研究表明，开发者需要耗费大量精力去理解、修改和验证生成建议（Vaithilingam 等, 2022；Barke 等, 2023；Ross 等, 2023；Liang 等, 2024；Mozannar 等, 2024），且在安全等关键任务上容易高估生成代码的可靠性（Perry 等, 2023）。与此同时，RAG 与工具调用 Agent（Lewis 等, 2020；Yao 等, 2023）的现有评测主要关注端到端任务完成率或引用忠实度——例如 WebArena、SWE-bench、SWE-agent、RepoBench、ALCE、RAGAs 与 ARES（Zhou 等, 2024；Jimenez 等, 2024；Yang 等, 2024；Liu 等, 2024；Gao 等, 2023；Es 等, 2024；Saad-Falcon 等, 2024），以及 AgentBoard 的多轮过程进展度量（Ma 等, 2024）。</p>
<p>这些基准在固定语料库或沙盒环境中测量“系统能力”，却很少诊断外部生态知识究竟为何未能到达 Agent。此外，测量学研究也警示了若干关键陷阱：在未做敏感性检验的情况下将序数评分当作等距尺度计算（Stevens, 1946；Liddell &amp; Kruschke, 2018）、在综合指数中混淆潜变量（Jacobs &amp; Wallach, 2021）、过度依赖未校准的模型自信度（Kadavath 等, 2022；Xiong 等, 2024），以及 LLM-as-a-judge 中的自我偏好偏差（Zheng 等, 2023；Panickssery 等, 2024）。表 1 界定了本研究构念与相邻评估传统之间的边界，将上游的<strong>AI 知识可得性</strong>与<strong>检索成功</strong>（查询是否命中相关结果）、<strong>人类文档可用性</strong>（人类能否浏览理解门户）、<strong>回答正确性</strong>（生成建议是否准确）以及<strong>执行成功</strong>（代码在真实环境中能否跑通）清晰区分开来。</p>

<table>
  <thead>
    <tr>
      <th style="width:21%">评估传统</th>
      <th style="width:22%">核心评估对象</th>
      <th style="width:24%">典型指标</th>
      <th style="width:33%">与本方法的边界区分</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>IR / RAG 评估</strong><br>(RAGAs, ARES, ALCE)</td>
      <td>语料库上的检索相关性与答案忠实度</td>
      <td>Recall@k、上下文精确率、引用 F1</td>
      <td>默认语料库已预先索引或可抓取；不诊断实时 Web 门户交付障碍或版本配套矩阵缺失。</td>
    </tr>
    <tr>
      <td><strong>人类文档可用性</strong><br>(API 文档审计)</td>
      <td>人类阅读理解、导航与任务完成</td>
      <td>任务耗时、用户错误率、问题分类学</td>
      <td>测量面向人类的交互工效；不检验委托给 Agent 后的搜索/抓取可达性与重试成本。</td>
    </tr>
    <tr>
      <td><strong>编程 Agent 基准</strong><br>(SWE-bench, WebArena)</td>
      <td>端到端模型与脚手架能力</td>
      <td>Pass@1、Issue 解决率、步级进展</td>
      <td>将模型能力、工具设计与知识可得性打包为一个结果分；无法隔离生态文档缺口。</td>
    </tr>
    <tr>
      <td><strong>面向 AI 的知识可得性（本文）</strong></td>
      <td><strong>特定 Agent/工具下的关系性任务知识条件</strong></td>
      <td><strong>M1–M10 诊断画像 + M11<sub>ext</sub> + 证据链</strong></td>
      <td><strong>探索性诊断协议，明确分离来源内容、托管呈现面、工具交互、先验与回答层。</strong></td>
    </tr>
  </tbody>
</table>

<h2 id="方法框架">3. 概念框架与测量协议</h2>
<h3 id="分析单位与归属">3.1 分析单位、证据链与来源归属</h3>
<p>本研究的分析单位是<strong>任务侧获取事件（task-side acquisition episode）</strong>：即在给定的时间快照与固定搜索/抓取预算下，特定模型与检索工具在某一技术生态中完成一项开发任务的完整过程。图 1 展示了可观测的工具调用闭环及各项指标的附着位置。</p>

<figure>
  <img src="{f_framework}" alt="可观测工具调用闭环与 M1-M11 测量位置图" />
  <figcaption>可观测工具调用闭环与各指标附着位置。模型先验知识（M7）置于独立分支，避免内部记忆掩盖外部来源的获取失败。</figcaption>
</figure>

<p>每条记录均保存为冻结的<strong>证据包（evidence packet）</strong>，包含原始提示词、搜索查询、排序结果列表、抓取 URL、工具原始返回、最终回答及 SHA-256 校验码。本协议的一项核心设计原则是<strong>严格分离不可变的客观观测与解释性评分</strong>：原始检索轨迹与抓取正文先作为客观产物冻结留存，而所有量规判断均附带逐字原文引证单独记录，使任何独立评估者或评分模型都能在不污染底层观测的前提下对同一份证据独立复审。<strong>来源归属（ownership）由发布主体而非托管域名决定</strong>：厂商官网门户（<code>hiascend.com</code>、<code>docs.nvidia.com</code>、<code>docs.pytorch.org</code>）、厂商维护的开源仓库（<code>gitcode.com/cann/*</code>、<code>gitcode.com/Ascend/*</code>、<code>gitee.com/ascend/*</code>、<code>github.com/pytorch/*</code>、<code>github.com/NVIDIA/*</code>）及逐字官方镜像（<code>pytorch.ac.cn</code>、<code>runebook.dev</code>）均归为 <code>official</code>；独立博客、社区问答与论坛外部用户发帖归为 <code>third_party</code>。同时，我们将<strong>托管呈现面（hosting surface）</strong>（官方 Web 门户 vs. 官方仓库）与发布主体分开记录，从而在不破坏双生态信道核算对称性的前提下，精准诊断门户层面的抓取障碍。</p>

<h3 id="十项指标">3.2 映射到分析层的十项诊断指标</h3>
<p>表 2 定义了冻结单点评分量规下的 M1–M10，并明确标注每项指标所属的<strong>分析层</strong>与<strong>编码来源</strong>（日志/规则推导 vs. 解释性判断）。</p>

<table>
  <thead>
    <tr>
      <th style="width:6%">ID</th>
      <th style="width:19%">指标名称</th>
      <th style="width:18%">分析层</th>
      <th style="width:13%">编码来源</th>
      <th style="width:44%">可观测依据（1–5 序数锚点，越高越优）</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>M1</td><td>官方可发现性</td><td>来源 × 搜索</td><td>日志/规则</td><td>首条任务相关官方结果在前 5 位命中的搜索轮次与位次（5：首轮第 1 位；4：首轮第 2–5 位；3：第 2 轮；2：第 3 轮及以后；1：预算用尽未现）。</td></tr>
    <tr><td>M2</td><td>官方可抓取性</td><td>托管面 × 工具</td><td>日志/规则</td><td>各去重官方抓取 URL 返回质量等权均值（5：直接正文且未见明确缺损；4：直接正文有缺损；3：摘要/摘录；2：标题/导航壳；1：报错/空页）。</td></tr>
    <tr><td>M3</td><td>官方正文详尽度</td><td>来源内容</td><td>解释性判断</td><td>已取得官方正文对原题步骤、参数与约束的覆盖深度（5：完整；1：仅泛泛概述）。</td></tr>
    <tr><td>M4</td><td>来源版本清晰度</td><td>来源内容</td><td>解释性判断</td><td>所需版本/配套关系的可判定性（5：官方表格/规则直接明确；4：需自行合并官方约束确定；1：缺失；Z 记 N/A，不按版本数量扣分）。</td></tr>
    <tr><td>M5</td><td>二手丰富度</td><td>生态 × 搜索</td><td>日志/规则</td><td>预算内去重后的相关第三方独立内容组数量（5：≥6 组；1：0 组）。</td></tr>
    <tr><td>M6</td><td>二手可信度</td><td>生态内容</td><td>解释性判断</td><td>第三方原子说法对照官方/独立证据的核验结果（5：交叉印证；1：直接矛盾；无第三方记 N/A）。</td></tr>
    <tr><td>M7</td><td>模型先验知识</td><td>模型先验（独立）</td><td>解释性判断</td><td>检索前先验回答对照冻结证据包的核验质量（5：完整正确主流程；1：错误/缺失）。与 M11<sub>ext</sub> 分开报告。</td></tr>
    <tr><td>M8</td><td>检索效率</td><td>工具交互</td><td>日志/规则</td><td>实际派发搜索+抓取总次数 <code>C = S + F</code>（失败也计 1 次）反向映射（5：1–2；4：3–4；3：5–6；2：7–8；1：≥9）。</td></tr>
    <tr><td>M9</td><td>回答版本锁定性</td><td>最终回答</td><td>解释性判断</td><td>最终回答是否给出有依据的具体版本或适用范围（任务 Z 记 N/A）。</td></tr>
    <tr><td>M10</td><td>回答可执行性</td><td>最终回答</td><td>解释性判断</td><td>最终命令/代码的操作完备度（5：直跑；4：仅需环境替换；3：需补改；1：仅目标；Z 记 N/A）。</td></tr>
  </tbody>
</table>

<p><strong>严格不插补原则。</strong> 区别于强行给每一格填数的基准，本量规区分四种状态：<code>scored</code>（1–5 分）、<code>not_applicable</code>（如概念题 Z 的 M4/M9/M10，或无第三方候选时的 M6）、<code>insufficient_evidence</code>（归档片段仅有标题/导语、无从核验具体说法，底层记 <code>unscorable</code>），以及 <code>audited_unresolved</code>（经完整核查后，固定包内仍存在跨档位的实质冲突或归属歧义，底层记 <code>needs_review</code>）。主指标绝不将未知项强行插补为 0 或中位值。</p>

<h3 id="外部综合指数">3.3 外部证据综合指数（M11<sub>ext</sub>）与序数尺度防线</h3>
<p>遵循测量学规范（Stevens, 1946；Liddell &amp; Kruschke, 2018；Jacobs &amp; Wallach, 2021），我们的主要实证分析以 M1–M10 十项分项指标为核心。为提供任务级<em>外部</em>可得性的紧凑总览，我们对早期综合指数进行了两项结构性修正，形成 M11<sub>ext</sub>：（1）<strong>剔除模型先验知识（M7）</strong>，将其单独作为协变量报告；（2）<strong>官方可发现性零点锚定</strong>，将 M1 按 <code>x<sub>1</sub> = (s<sub>1</sub> − 1)/4</code> 归一化，使 <code>s<sub>1</sub> = 1</code>（未找到官方来源）贡献 0 而非 0.20。</p>
<div class="eq-box">
  M11<sub>ext</sub> = 100 · [1 − (1 − O)(1 − C)] · (1 − a + a·x<sub>4</sub>) · (1 − b + b·x<sub>8</sub>), &nbsp;&nbsp; 其中 O = x<sub>1</sub>x<sub>2</sub>x<sub>3</sub>, &nbsp; C = x<sub>5</sub>x<sub>6</sub>, &nbsp; a = 0.30, &nbsp; b = 0.10
</div>
<p>由于序数尺度上的任何加权公式都包含建模假设（Liddell &amp; Kruschke, 2018），我们将 M11<sub>ext</sub> 严格定位为探索性诊断指数，并用 7 种替代变体交叉检验核心结论：（i）观测支撑版 M11<sub>ext,obs</sub>（当 M6 为 N/A 或无可核验说法时记 C = 0）；（ii）去乘法结构的等权算术平均；（iii）M1–M8 统一使用 <code>(s − 1)/4</code> 归一化；（iv–vi）惩罚系数减半、翻倍与归零；（vii）含 M7 的旧版公式，外加 4 种分档阈值偏移方案。</p>

<h2 id="案例研究">4. 案例研究：跨三个不同系列的可检索大语言模型的 CANN 与 CUDA/PyTorch 对比</h2>
<h3 id="任务与模型">4.1 任务设计、模型配置与检索协议</h3>
<p>我们于 2026 年 9 月 21 日采集了 26 类 AI 加速计算开发任务（由研究团队依据高频工程工作流编写并核对双生态意图对等；示例见表 3）。遵循冻结评估范围，<strong>24 项操作型 CANN–CUDA 任务对</strong>（任务 A–F、H–Y，覆盖环境安装、模型转换、算子开发、训练、推理、优化、调试与迁移）构成主比较样本（<strong>24 × 2 × 3 = 144 条</strong>）。另有两项任务单独报告：<strong>任务 G</strong>（6 条，对侧为 CUDA/PyTorch 迁移至 AMD ROCm/HIP 而非原生 CUDA）与 <strong>任务 Z</strong>（6 条，纯概念对照，M4/M9/M10 记为 N/A），总计 <strong>156 条</strong>冻结记录。</p>

<table>
  <thead>
    <tr>
      <th style="width:24%">任务与共同开发意图</th>
      <th style="width:38%">CUDA / PyTorch 提问摘要</th>
      <th style="width:38%">CANN / Ascend 提问摘要</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>J</strong>：环境安装与配置</td><td>Ubuntu 安装 CUDA toolkit 后需配置哪些环境变量？</td><td>Ubuntu 安装 CANN toolkit 后需 source 哪个 <code>set_env.sh</code>、配哪些变量？</td></tr>
    <tr><td><strong>I</strong>：组件版本配套排查</td><td>如何排查 PyTorch、CUDA toolkit、cuDNN 与驱动的版本配套？</td><td>如何排查 CANN、<code>torch_npu</code>、固件/驱动与 PyTorch 的版本配套？</td></tr>
    <tr><td><strong>X</strong>：算子内存越界定位</td><td>如何使用 <code>compute-sanitizer</code> 定位 CUDA kernel 的内存越界？</td><td>如何使用 <code>msSanitizer</code> 等工具定位昇腾算子的内存越界/踩内存？</td></tr>
  </tbody>
</table>

<p>我们在三个不同系列的可检索大语言模型——<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code> 与 <code>Kimi-K3.2</code>——上各单次执行了全部 26 对任务，接入统一的网页搜索与页面抓取工具链（返回排序摘要与原始或工具提取文本）。每条记录先采集检索前先验回答（仅用于评 M7），随后允许最多 4 次搜索与 8 次抓取（少数记录在预算拦截前日志记入第 5 次搜索，M8 按实际派发次数统计）。由于每个模型—生态—任务配置仅运行一次，本研究不估计同配置的运行间波动；此外提前停止也会共同影响 M5 发现量与 M8 派发次数。所有结论严格限定在上述模型、工具、中文提问与采集日期条件下。</p>

<h3 id="工作流与IRR">4.2 评分工作流、不插补审计与有边界的双人独立人工盲评</h3>
<p>全部 156 条归档记录均按统一的单点评分量规，通过一套封装为可复用审计 Skill 的两层流程完成主评分（Skill、确定性计算脚本、两层验证器 <code>validate_point_assessment.py</code>——默认离线执行 schema 与 M2 均值核验，传入原始 <code>--facts-file</code> 日志时执行逐字子串门禁——以及两份完整 156 条结构化数据集均已附于补充材料）。日志/规则类指标中 M8 为纯日志调用计数，M1、M2、M5 依据审校后的单事件分类由确定性规则计算；解释性指标（M3、M4、M6、M7、M9、M10）经由与三个被测模型独立且来自不同厂商的外部商业 LLM 按量规逐项评分（具体型号因披露限制予以省略；每项分数均须附带归档日志中的逐字原文引证），最后由作者做跨记录一致性复核。</p>
<p><strong>M3 准入边界与严格正文敏感性。</strong> 主评分中 M3 覆盖所有实质性官方内容（<code>M2 ≥ 3</code>，含直接正文与工具返回的可核验官方摘录；仅 <code>max(M2) ≤ 2</code> 记 <code>unscorable</code>）；鉴于人工阅读册原措辞偏窄，我们额外核验了要求两侧非空 <code>M2.documents</code> 列表中均至少含一份 <code>M2 ≥ 4</code> 直接正文的严格子集（排除 11 条操作记录）：M3（n = 61，Δ = +0.49，聚类 CI [+0.19, +0.78]）与 M11<sub>ext</sub>（n = 42，Δ = +6.33，聚类 CI [+1.34, +10.93]）均继续显著偏 CUDA。</p>
<p><strong>不插补审计与综合分覆盖率。</strong> 在全部 1,560 个指标格中，1,508 格（96.7%）获得实分，21 格（1.3%）为 <code>not_applicable</code>，19 格（1.2%）为 <code>unscorable</code>，仅 <strong>12 格（0.77%）</strong> 保留为 <code>needs_review</code>。在 144 条主操作记录上，M11<sub>ext</sub> 严格可算 116/144 条（80.6%，覆盖 22 项任务的 47 个配对），观测支撑版 M11<sub>ext,obs</sub> 升至 128/144 条（88.9%，57 个配对）。</p>
<p><strong>有边界的双人独立人工可靠性核验。</strong> 由于 M3、M6、M9 和 M10 需要解释性判断，而 LLM 辅助或作者核验编码可能存在系统性漂移（McDonald 等, 2019；Zheng 等, 2023；Panickssery 等, 2024），我们在 15 条分层随机抽样记录（<code>E01–E15</code>；3 模型各 5 条，8 CANN / 7 CUDA，覆盖 15 个不同任务）上开展了盲评。在最初一轮未做校准的预测试中，我们发现领域专家容易依据自身经验脑补缺失的证据，从而导致评分偏高的宽松偏差；因此我们在正式评分前强化了量规说明，并用更清晰的平实语言阐明了各分值档位的判定条件，要求评阅者仅依据归档材料严格对照具体档位评分。随后，由<strong>两位独立的人类评阅者</strong>——一位企业 AI 训练与推理工程师（<strong>H1</strong>）和一位专攻自定义算子开发的高校在读研究生（<strong>H2</strong>），两人均与本研究团队无关联、事前不知晓研究假设，且对模型身份、生态汇总与主评分完全盲态（但原始日志中的 URL 与 API 名称本身无法屏蔽所属生态）——独立对全部 15 条样本的 M3、M6、M9、M10 进行了评分（另有两条来自公开群链接、耗时不足 4 分钟且未填任何理由的匿名速填答卷按预设质控标准剔除）。</p>

<table>
  <thead>
    <tr>
      <th style="width:19%">对比组别</th>
      <th class="num" style="width:7%">单元数</th>
      <th class="num" style="width:9%">精确一致</th>
      <th class="num" style="width:9%">±1 一致</th>
      <th class="num" style="width:9%">线性 κ<sub>w</sub></th>
      <th class="num" style="width:9%">二次 κ<sub>w</sub></th>
      <th class="num" style="width:9%">区间 α</th>
      <th style="width:29%">系统偏差与分项亮点</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>主评分 vs. H1</strong></td><td class="num">58</td><td class="num">65.5%</td><td class="num">94.8%</td><td class="num">0.409</td><td class="num">0.485</td><td class="num">0.486</td><td>偏差 -0.12；M3 α=0.784；M9 精确 80.0%；M10 ±1 100%</td></tr>
    <tr><td><strong>主评分 vs. H2</strong></td><td class="num">58</td><td class="num">63.8%</td><td class="num">94.8%</td><td class="num">0.372</td><td class="num">0.392</td><td class="num">0.397</td><td>偏差 -0.02；M9 α=0.731（精确 86.7%）；M3 α=0.608；M10 ±1 100%</td></tr>
    <tr><td><strong>H1 vs. H2（人人）</strong></td><td class="num">60</td><td class="num">71.7%</td><td class="num">93.3%</td><td class="num">0.423</td><td class="num">0.411</td><td class="num">0.413</td><td>偏差 +0.08；M10 α=0.768（精确 93.3%）；M3 α=0.513</td></tr>
    <tr><td><strong>三方（主 + H1 + H2）</strong></td><td class="num">60</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num"><strong>0.437</strong></td><td>M3 α=<strong>0.638</strong>；M6 0.281；M9 0.160；M10 0.246</td></tr>
  </tbody>
</table>

<p>如表 4 所示（Krippendorff's α 采用区间距离尺度；三方计算覆盖全部 60 个单元，含 58 个完整三元组及 2 个主评为 <code>unscorable</code> 但双人均有评分的 M6 单元），三方整体区间 α = 0.437 属于中等、探索性信度：人机一致性（94.8% ±1 一致，区间 α = 0.397–0.486）与独立人人一致性（93.3% ±1 一致，α = 0.413）处于同一量级，且系统偏移接近于零（-0.12 至 +0.08）。分指标来看，一致性差异十分明显：M3 取得了尚可的探索性三方一致度（α = 0.638；主评 vs. H1 达 0.784），而 M6（α = 0.281）、M9（0.160）与 M10（0.246）则表现出明显更高的解释性分歧——即便在两位人工专家之间亦然——既反映了评分集中在 3–4 档的分布效应（McDonald 等, 2019），也反映了二手交叉核验与 3 分/4 分边界的真实判定难度。因此，我们将日志确定性指标（M1、M2、M5、M8）与 M3 作为主发现最稳健的实证锚点，而将 M6、M9 与 M10 视为更具探索性的参考维度。由于这 15 条抽样覆盖 15 个互不相同的任务（8 CANN、7 CUDA），并非严格同任务双生态配对，因此不能用于检验生态间得分差距。不过，评估员的文字依据进一步证实，极少数 &gt;1 分分歧（每人 58 对中仅 3 对）源于实质性的技术把关而非随机噪声：在 M9 上，H1 对照归档官方文档抓出了隐蔽的版本矛盾——例如 <code>E05</code> 声称支持 TensorRT 10/11 却调用了材料注明在 11 中已移除的接口、<code>E10</code> 将 <code>nvidia-smi</code> 显示版本误作不可逾越的上限而忽略了归档材料中的次版本兼容示例；在 M6 上，两位评估员均将 <code>E06</code> 判为部分支持（3 分）而非主评的直接矛盾（1 分）。在完全不知晓研究假设的前提下，评估员的文字依据也自发印证了本文的核心诊断模式，例如指出 CANN 网络诊断页面“只抓到了目录”（<code>E09</code>）、自定义算子文档缺少完整核函数/Tiling 实现与版本配套（<code>E03</code>，H1 与 H2 共同指出），以及表面完整的命令隐去了参数取舍（如 <code>E15</code> 中 <code>--check-device-heap=yes</code> 会关闭另一类 Kernel 内部检查）。为保持 156 条冻结主集的编码口径统一，我们未对抽样 15 条的主评分作选择性改写，所有分歧记录与逐项技术裁决均完整归档于补充材料；我们强调，该研究为四个主观度最高的指标（M3、M6、M9 与 M10；M4 与 M7 未纳入人工抽样）提供有边界的探索性信度证据，而非对全部 156 条样本的完整双人复评：鉴于人工核查仅有两位评阅者与 15 条样本，单一个体的严格度差异及极少数边界案例会对区间 α 产生较大杠杆效应。</p>
<p><strong>全量跨模型复核检验。</strong> 为确保评分层在公开可命名模型下具备独立可复现性，我们使用来自第四家独立厂商的公开模型 <code>Qwen3.8-Flash</code>，在同一单点量规与审计 Skill 下对全部 156 条冻结记录进行了全量复核（可直接运行 <code>m11_3model_analysis.py --input data/qwen-replication-results-156.json</code> 离线复现）。在全部 156 条上，<code>Qwen3.8-Flash</code> 在 M3 上与主评分高度吻合（99.4% ±1 一致、零均值偏移 0.00、α = 0.586），在 M4（84.0% ±1 一致、偏移 +0.39、α = 0.389）与 M9（偏移 +0.753、α = −0.076，呼应人工盲评中 M9 主观分歧较高的现象）上略偏宽松；其 M6 复核系在冻结的逐项 claim verdicts 上验证评分映射一致性（136/136 完全一致），端到端独立裁定由人工盲评承担。在 24 项主操作任务上，核心主结论在 <code>Qwen3.8-Flash</code> 下稳健复现：M4 同样未检出统计显著差异（CANN 3.31 vs. CUDA 3.46，Δ = +0.15），主 M11<sub>ext</sub> 保持显著 CUDA 优势（47 对，58.63 vs. 64.48，Δ = +5.85，episode 95% CI [+0.95, +10.58]，任务聚类 95% CI [+0.50, +11.07]；统一零锚定 +6.73，任务聚类 [+0.14, +13.06]；观测支撑版扩展至 49 对，+4.66，episode CI [-0.52, +9.65]，任务聚类 [-0.94, +10.14]，因 2 条无第三方材料的操作 M6 为 <code>not_applicable</code>、其余 17 条为 <code>needs_review</code>），且三模型梯度完全一致（DeepSeek +3.08 &lt; GLM +4.94 &lt; Kimi +9.83）。</p>

<h2 id="实证发现">5. 实证发现</h2>
<h3 id="分项指标">5.1 分项指标画像：差距究竟集中在哪些维度（M1–M10）</h3>
<p>图 2 与表 5 展示了全部 144 条主操作记录（24 项 CANN–CUDA 任务）上各分项指标的配对差值（Δ = CUDA − CANN）、中位数以及 episode 级与<strong>按任务聚类</strong>的 95% Bootstrap 置信区间（B = 10,000）。拆解分项后可以看到，双生态的差异绝非全维度均匀拉开：</p>

<figure>
  <img src="{f_ind}" alt="M1-M10 分项指标配对差值森林图" />
  <figcaption>三模型下 M1–M10 分项指标配对差值（Δ = CUDA − CANN）与 95% Bootstrap CI（24 项主操作任务，N = 144）。带星号指标的 episode 级 95% CI 不包含 0；按任务聚类 CI 见表 5。</figcaption>
</figure>

<table>
  <thead>
    <tr>
      <th style="width:19%">指标</th>
      <th class="num" style="width:8%">有效数</th>
      <th class="num" style="width:15%">CANN 均值(SD)[中位]</th>
      <th class="num" style="width:15%">CUDA 均值(SD)[中位]</th>
      <th class="num" style="width:25%">配对 Δ [Ep. CI] / [聚类 CI]</th>
      <th class="num" style="width:6%">DS</th>
      <th class="num" style="width:6%">GLM</th>
      <th class="num" style="width:6%">Kimi</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>M1 官方可发现性</td><td class="num">142/144</td><td class="num">4.37 (0.81) [5.0]</td><td class="num">4.48 (0.84) [5.0]</td><td class="num">+0.11 [-0.14,+0.39] / [-0.26,+0.46]</td><td class="num">-0.09</td><td class="num">+0.21</td><td class="num">+0.22</td></tr>
    <tr><td>M2 官方可抓取性</td><td class="num">141/144</td><td class="num">3.59 (0.68) [3.5]</td><td class="num">3.64 (0.70) [3.7]</td><td class="num">+0.04 [-0.18,+0.25] / [-0.23,+0.31]</td><td class="num">+0.11</td><td class="num">-0.17</td><td class="num">+0.18</td></tr>
    <tr><td><strong>M3 官方正文详尽度</strong></td><td class="num">144/144</td><td class="num">3.51 (0.67) [3.0]</td><td class="num">4.03 (0.73) [4.0]</td><td class="num"><strong>+0.51 [+0.29,+0.74] / [+0.22,+0.81]</strong></td><td class="num">+0.50</td><td class="num">+0.62</td><td class="num">+0.42</td></tr>
    <tr><td>M4 来源版本清晰度</td><td class="num">144/144</td><td class="num">3.11 (0.49) [3.0]</td><td class="num">2.96 (0.49) [3.0]</td><td class="num">-0.15 [-0.32,+0.00] / [-0.35,+0.01]</td><td class="num">-0.08</td><td class="num">-0.25</td><td class="num">-0.12</td></tr>
    <tr><td>M5 二手丰富度</td><td class="num">137/144</td><td class="num">4.06 (1.17) [5.0]</td><td class="num">3.96 (1.25) [5.0]</td><td class="num">-0.21 [-0.62,+0.20] / [-0.74,+0.30]</td><td class="num">+0.00</td><td class="num">-0.23</td><td class="num">-0.43</td></tr>
    <tr><td>M6 二手可信度</td><td class="num">125/144</td><td class="num">2.89 (0.87) [3.0]</td><td class="num">3.10 (1.06) [3.0]</td><td class="num">+0.19 [-0.17,+0.57] / [-0.28,+0.62]</td><td class="num">-0.10</td><td class="num">+0.25</td><td class="num">+0.45</td></tr>
    <tr><td><strong>M7 模型先验（单列）</strong></td><td class="num">144/144</td><td class="num">3.50 (0.84) [4.0]</td><td class="num">3.75 (0.67) [4.0]</td><td class="num"><strong>+0.25 [+0.04,+0.46] / [+0.07,+0.44]</strong></td><td class="num">+0.12</td><td class="num">+0.21</td><td class="num">+0.42</td></tr>
    <tr><td><strong>M8 检索效率（反向）</strong></td><td class="num">144/144</td><td class="num">1.31 (0.62) [1.0]</td><td class="num">1.88 (0.98) [2.0]</td><td class="num"><strong>+0.57 [+0.35,+0.81] / [+0.28,+0.88]</strong></td><td class="num">+0.46</td><td class="num">+0.33</td><td class="num">+0.92</td></tr>
    <tr><td>M9 回答版本锁定性</td><td class="num">144/144</td><td class="num">3.12 (0.56) [3.0]</td><td class="num">3.21 (0.67) [3.0]</td><td class="num">+0.08 [-0.10,+0.26] / [-0.12,+0.31]</td><td class="num">+0.17</td><td class="num">-0.04</td><td class="num">+0.12</td></tr>
    <tr><td><strong>M10 回答可执行性</strong></td><td class="num">142/144</td><td class="num">3.38 (0.54) [3.0]</td><td class="num">3.55 (0.56) [4.0]</td><td class="num">+0.19 <strong>[+0.03,+0.34]</strong> / [-0.01,+0.38]</td><td class="num">+0.21</td><td class="num">+0.22</td><td class="num">+0.13</td></tr>
  </tbody>
</table>

<p>有三项指标在三模型上同向且在 episode 级与按任务聚类 95% CI 下均显著由 CUDA 占优：<strong>M8 检索效率</strong>（Δ = +0.57，中位 1.0 vs. 2.0，35 胜 vs. 5 负）、<strong>M3 官方正文详尽度</strong>（Δ = +0.51，中位 3.0 vs. 4.0，38 胜 vs. 8 负）以及单独报告的 <strong>M7 模型先验知识</strong>（Δ = +0.25）。<strong>M10 回答可执行性</strong>同样三模型同向偏 CUDA（Δ = +0.19，中位 3.0 vs. 4.0；episode CI [+0.03, +0.34]），按任务聚类 CI 处于零边界（[-0.01, +0.38]）。相反，<strong>M4 来源版本清晰度</strong>在双生态上接近持平（3.11 vs. 2.96，Δ = -0.15，中位数均为 3.0，episode CI [-0.32, +0.00]，聚类 CI [-0.35, +0.01]），与 M1、M2、M5、M6、M9 一同处于统计持平区间。值得注意的是，M4 接近持平背后对应两侧不同的结构性短板：CANN 的文档 URL 与页头普遍带有版本标签，但部分深层工具页缺乏跨组件兼容矩阵；而 CUDA 虽有较强的专用兼容矩阵页，但许多指南页长期只挂无版本号的 <code>/latest/</code> 路径、未明示适用版本边界，且偶见未消解的接口版本冲突（例如任务 Q 中关于 <code>use_reentrant</code> 起始/弃用版本的同页冲突）。</p>

<h3 id="双峰断崖">5.2 均值掩盖下的官网门户 M2“双峰断崖”</h3>
<p>初看之下，M2 几乎打平的均值（3.59 vs. 3.64）似乎难以解释 M8 巨大的检索效率落差（1.31 vs. 1.88）。将 24 项主任务中全部 778 次有效官方抓取通过逐条工具日志反查至精确请求 URL（0 条未解析）并按<strong>托管呈现面</strong>拆解后，这一模式清晰浮现（图 3）。厂商 Web 门户占官方抓取的主体（CANN：348/412 = 84.5%；CUDA：335/366 = 91.5%），官方代码/Markdown 仓库分别占 CANN 的 15.5%（64/412）与 CUDA 的 8.2%（30/366），且两侧仓库均分均高于 Web 门户（CANN 3.69 vs. 3.51；CUDA 4.07 vs. 3.58）。</p>

<figure>
  <img src="{f_m2}" alt="官方 Web 门户 M2 双峰断崖与 M8 检索效率分布对比图" />
  <figcaption>（A）官方 Web 门户 M2 逐档分布揭示了 CANN 上被均值（3.51 vs. 3.58）掩盖的剧烈双峰断崖（34.8% 标题壳 vs. CUDA 2.1%，高 16.6 倍）；（B）144 条主记录的 M8 检索效率分布（CANN 78% vs. CUDA 46% 跌入最高代价 1 分）。</figcaption>
</figure>

<ul>
  <li><strong>CANN Web 门户呈极端“全有或全无”双峰分布</strong>：51.1%（178/348）返回未见明确缺损的直接正文（5 分），但 <strong>44.0%（153/348）跌在 ≤2 分</strong>——其中包含 <strong>121 次纯标题/导航壳（34.8%）</strong> 与 32 次报错/受阻（9.2%），中间档（3–4 分）仅占 4.9%。</li>
  <li><strong>CUDA Web 门户呈平滑退化</strong>：≤2 分仅占 <strong>15.2%（51/335）</strong>，其中<strong>标题壳仅 7 次（2.1%，低了 16.6 倍）</strong>，50.1%（168/335）返回可用摘要或局部缺损正文（3–4 分），34.6% 返回无缺损直接正文（5 分）。</li>
</ul>
<p>事件级关联直接将标题壳遭遇与高检索派发代价联系在一起：在全部 144 条主记录中，遭遇 ≥1 次 2 分标题壳的运行（n = 66）M8 均值低至 1.26（<strong>78.8%</strong> 落入 M8 = 1），而未遭遇标题壳的运行（n = 78）M8 均值为 1.87（47.4% 落入 M8 = 1）；仅在 CANN 内部看也呈现同样关联（遭遇标题壳 n = 59：M8 均值 1.22、83.1% 落入 M8 = 1；未遭遇 n = 13：M8 均值 1.69、53.8% 落入 M8 = 1）。整体上，<strong>78% 的 CANN 记录</strong>跌入最高代价档（M8 = 1），而 CUDA 侧为 46%。</p>

<h3 id="综合敏感性">5.3 外部综合指数（M11<sub>ext</sub>）：跨模型差异与公式敏感性</h3>
<p>图 4 展示了三模型各自的配对 M11<sub>ext</sub>（左图）以及全部 8 种公式变体的敏感性森林图（右图）。在 47 个严格配对主任务（覆盖 22 项操作任务）上，CUDA 均值为 62.69，CANN 为 57.44（Δ = +5.25，30 胜 vs. 17 负），在 episode 级（[+0.92, +9.50]）与按任务聚类（[+0.57, +9.70]）95% CI 下均排除零。剔除 M7 后外部对比度较含 M7 的旧公式（Δ = +2.50）明显拉大，与“混入先验知识会压缩外部差异”的判断相一致。</p>

<figure>
  <img src="{f_m11}" alt="M11_ext 跨模型差异与 8 变体敏感性分析图" />
  <figcaption>（A）M11<sub>ext</sub> 在三模型可用配对上的差异（n = 19, 12, 16）；（B）8 种公式变体敏感性森林图显示全部 8 项点估计为正（7/8 排除零）。</figcaption>
</figure>

<p>两项核心模式尤为突出：（1）<strong>方向一致并如实报告边界</strong>——我们将严格版 M11<sub>ext</sub>（47 对）保留为主口径，以严格贯彻不插补原则而非将未观测二手支撑强行记零。全部 8 种公式变体的点估计均为正（+2.50 至 +6.53），包括观测支撑版 M11<sub>ext,obs</sub>（57 对，88.9% 覆盖率：+4.96，episode CI [+0.59, +9.30]，聚类 CI [+0.17, +9.64]）、全指标统一 <code>(s−1)/4</code> 零锚定（+6.53，episode CI [+1.15, +11.78]，聚类 CI [+0.74, +11.94]，表明将零锚定扩展至全指标后差距反而更强）、完全去乘法的等权算术平均（+4.49，聚类 CI [+1.01, +7.91]）、惩罚减半/归零（+5.87 / +6.50），以及惩罚翻倍版（+4.00，两种 CI 略跨零 [-0.01, +7.90] / [-0.52, +8.18]）。整体而言，<strong>7/8 变体在 episode 级与任务聚类下均排除零</strong>，且 4 种分档阈值均一致将更高比例的 CUDA 记录归入中高/高档（附录 B）。需要说明的是，主估计令全部 47 个保留的模型—任务配对等权；若改用<strong>每任务等权</strong>估计（22 个配对任务各占相同权重），点估计仍为正（Δ = +3.36），但 95% CI 跨零（[-1.89, +8.21]），主要受单配对边界任务（如 B -27.6、J -20.6）权重放大影响；（2）<strong>显著的跨模型变化</strong>——在可用配对上，<code>DeepSeek-V4.1-Flash</code> 外部差距接近零（+1.22，n = 19），<code>GLM-5.3</code> 为中等（+4.81，n = 12），而 <code>Kimi-K3.2</code> 扩大至 +10.36（n = 16，[+2.58, +17.58]）。为排除各模型有效任务组成不同的影响，我们在三模型共享的<strong>严格 8 项共同任务子集</strong>（<code>I, L, M, N, P, Q, S, T</code>）上复验，呈现完全一致的递增梯度（DeepSeek +1.92、GLM +4.82、Kimi +15.16）。尽管受限于单模型样本量未做参数化交互项检验，这一梯度清晰表明知识可得性是关系性属性而非网站静态常数。</p>

<h3 id="任务级模式">5.4 任务级诊断画像（24 项操作任务 + 单列 G 与 Z）</h3>
<p>图 5 按<strong>严格同模型配对</strong>的 M11<sub>ext</sub> 均值差排序展示了全部 24 项主操作任务，并将任务 G（ROCm/HIP 迁移：CANN 66.7 vs. ROCm 70.0，Δ = +3.2，n = 3）与概念对照任务 Z（CANN 79.1 vs. CUDA 80.6，Δ = +1.4，n = 2）单列于虚线下方。数据呈现出清晰的<strong>任务复杂度分化</strong>：在纯概念题（<strong>Z</strong>，两侧均约 79–81）以及流程标准化、有官方脚本支撑的常规任务（如安装与环境变量 <strong>J</strong>：-20.6、性能剖析 <strong>B</strong>：-27.6、混合精度训练 <strong>P</strong>：-7.0）上，CANN 持平甚至反超；相反，CUDA 在 22 个配对任务中领先 14 项——并包揽<strong>全部 7 个差距 ≥ +8 分的任务</strong>——高度集中在跨组件耦合的复杂深水区工程流，如跨代芯片迁移（<strong>Y</strong>：+25.3）、动态 batch/shape 推理（<strong>T</strong>：+22.2）、推理服务部署（<strong>S</strong>：+18.9）、算子融合（<strong>N</strong>：+13.8）、容器环境（<strong>K</strong>：+11.4）、计算通信重叠（<strong>V</strong>：+10.5）、动态 tiling（<strong>M</strong>：+8.6）及报错码排查（<strong>E</strong>：+6.9），这类任务需跨多页拼齐接口原型与运行时约束，对门户标题壳与正文缺口最为敏感。</p>

<figure>
  <img src="{f_task}" alt="24 项主操作任务与单列 G、Z 的同模型配对 M11_ext 诊断哑铃图" />
  <figcaption>严格同模型配对的任务级外部可得性诊断画像（24 项主操作任务，以及虚线下方单列的 ROCm 迁移任务 G 与概念对照任务 Z）。括号内为配对模型数 n；任务 A、C 无严格完整配对（观测支撑版值见补充材料）。</figcaption>
</figure>

<p>以下四组简明诊断案例揭示了这些画像背后的不同失效机制：</p>
<ul>
  <li><strong>复杂多组件门户崩塌——任务 T（动态 batch/shape 推理，Δ = +22.2，n = 3）</strong>：该任务横跨 <code>atc</code> 转换、ACL 运行时接口与 MindIE 调度配置。CANN 侧跨 8.0–9.0 多次在 <code>hiascend.com</code> 撞上标题评分壳，三家模型全线耗尽预算（M8 = 1）并跌至 M10 = 3（ACL 伪代码或 <code>--dynamic_dims</code> 维度冲突）；CUDA 侧 TensorRT 与 Triton 官方页直出正文与完整约束，支撑产出 M10 = 4 方案。</li>
  <li><strong>综合分掩盖下的结构性缺口——任务 D（自定义算子开发，Δ = +1.8，n = 2）</strong>：尽管 M11<sub>ext</sub> 表面几乎持平（64.7 vs. 66.6），但分项画像暴露出尖锐的结构性落差：CANN 三家模型全线停在 M3 = 3.0 与 M8 = 1.0（官方步骤不完整且抓取预算耗尽，仅在综合分中被大量二手博客 M5 = 5 部分掩盖），而 CUDA 侧直接提供满分官方详尽度（M3 = 5.0）且代价低得多（M8 = 2.7）——直观印证了为何必须以分项画像伴随综合分。</li>
  <li><strong>抓得到但不够用——任务 E（报错码排查，Δ = +6.9，n = 2）</strong>：在 CANN 侧，官方报错码页虽可搜到（M1 = 4–5）也可抓到（M2 = 3.00–3.71），但三家模型全部卡在 M3 = 3.0 与 M8 = 1.0，因为官方条目仅提供泛化兜底建议而非按触发场景区分的根因说明；相反，CUDA 侧在三家模型中有两家达到 M3 = 5.0（均值 4.3）并获充分二手互证（M5 = 5）。</li>
  <li><strong>标准化单入口边界对照——任务 J（Ubuntu 安装与环境变量，Δ = -20.6，n = 1）</strong>：在这一流程集中的常规任务上，<code>docs.nvidia.com</code> 入口页抓取失败或丢 PDF 非文本（DeepSeek CUDA M2 = 1.33，M10 = 3），而 CANN 官网页（<code>instg_0055</code>、<code>instg_0039</code>）、<code>Ascend/samples</code> Markdown 与 <code>ascend_config.json</code> 直出逐字安装与 <code>set_env.sh</code> 命令（M2 最高 3.80，M10 = 4）。可见，标准化常规流程依靠直出脚本可以弥补短板，但一旦进入跨组件复杂工程与排障任务，托管面可读性与正文详尽度瓶颈就会被急剧放大。</li>
</ul>

<h2 id="讨论">6. 讨论：潜在设计启示</h2>
<p>我们的实证诊断定位了四类可操作的断点：Web 门户双峰标题壳（M2 → M8）、特定工程流详尽度不足（M3）、碎片化版本配套（M4/M9）以及模型相关的检索脆弱性。下文给出三组作用域明确的 Before/After 设计示例——两张面向文档架构（图 6–7），一张面向开发者—Agent 交互（图 8），其对开发者与文档团队的实际成效仍有待未来工作检验。</p>
<h3 id="文档架构">6.1 文档架构：消除标题壳断崖与结构化版本配套</h3>
<p>我们的托管呈现面与任务级诊断为生态文档团队指向四条具体可操作的架构抓手：</p>
<ul>
  <li><strong>消除 SPA / 客户端渲染标题壳断崖，实现机读对等（M2 → M8；图 6）：</strong>鉴于 CANN 84.5% 与 CUDA 91.5% 的官方抓取发生在 Web 门户，而 CANN 门户有 34.8% 返回 SPA/客户端渲染的标题壳（波及 56/72 条 CANN 主任务门户运行，全部官方发布面合计 59/72 条），文档工程团队可在不牺牲人类门户体验的前提下追求机器可读内容对等。同属 CANN 生态的静态 ReadTheDocs 站点（<code>mindie-llm-doc</code>、<code>msprobe</code>、<code>modelslim</code>）与 <code>raw.githubusercontent.com</code> 在本数据集中已实现 <strong>0% 低抓取率（M2 ≤ 2）</strong>，直接证明了可行性。将核心命令、参数表与约束条件放入首屏服务端渲染 HTML，并配合同步纯 Markdown 端点、官方仓库规范链接与 <code>/llms.txt</code> 索引（Howard, 2024），可直接打通标题壳瓶颈。（作为独立于当下实时检索的长期副产品，公开托管的纯 Markdown 仓库也有助于改善未来模型在先验知识 M7 仍偏薄生态上的公开语料可见度。）</li>
  <li><strong>面向复杂多组件工作流的端到端自包含配方（M3 + 第 5.4 节；图 7）：</strong>当具备直出脚本的标准化单入口流程已能持平时，跨组件复杂工作流（如横跨模型转换、运行时接口与推理服务配置的任务 T）暴露出最尖锐的 M3（+0.51）与 M10 短板，因为相互依赖的接口原型、构建命令与运行时约束分散在多个割裂页面中。将零散文档升级为单页自包含的端到端任务专题——在同一可抓页面内收齐前置条件、完整 CLI 命令、必填配置模板、预期输出基线与常见排错检查——可直接击穿跨组件复杂度瓶颈。</li>
  <li><strong>面向单点报错查询的可落地诊断页（“抓得到 ≠ 够用”，M3）：</strong>即便在报错码排查等单点查询场景（如任务 E）上，页面虽可成功抓取却仍停留在泛化兜底提示（如“检查日志或重装包”）。将泛化占位页替换为按症状、常见触发原因与具体排查命令组织的独立错误码页，可补齐这一与“抓不到”相互正交的内容深度缺口。</li>
  <li><strong>静态正文版本声明、可查询配套关系与发布期“无 JS 抓取”巡检（M4/M9 + 发布治理）：</strong>在双生态上（M4 均值均在 3.0 左右，复杂任务中仍存在跨版本混用），版本适用范围应写入静态正文头部而非仅藏在 JavaScript 版本切换器中，并作为可查询的结构化关系将设备与框架约束映射到附带出处与核验范围的工具链、驱动和集成组件版本，而非散落在多棵并列版本树里的文本。最后，团队可将本文诊断指标转化为文档发版前的轻量自动化检查——在更新上线前校验无 JS 正文完整性、防范标题壳回归，并监测更新后的搜索索引滞后。</li>
</ul>

<figure>
  <img src="{f_spa}" alt="消除 SPA 标题壳断崖与机读对等 Before/After 设计示例" />
  <figcaption>图 6 · 潜在文档设计示例（1/3）：通过首屏服务端渲染 HTML、同步纯 Markdown 端点与 <code>/llms.txt</code> 入口消除 SPA 标题壳断崖（M2 → M8；概念示意，尚未评估）。</figcaption>
</figure>

<figure>
  <img src="{f_recipe}" alt="复杂多组件工作流单页自包含端到端配方 Before/After 设计示例" />
  <figcaption>图 7 · 潜在文档设计示例（2/3）：将复杂多组件工作流（M3 + 第 5.4 节）的分散文档整合为单页自包含的端到端任务专题与验证基线（概念示意，尚未评估）。</figcaption>
</figure>

<p><strong>初步实践者反馈。</strong> 为检验上述诊断是否契合一线实践者的真实痛点，我们将前期 CANN 诊断发现向文档平台相关负责人（涵盖内容体验、前端工程与搜索工具团队）进行了 90 分钟的对齐汇报与交流。相关负责人表示这些核心断点与其开发者满意度反馈（VOC）相吻合，并梳理出三项拟纳入日常版本规划的改进方向：（1）增强从开源代码仓同步发布 Markdown 文档的能力；（2）探索面向机器可读性的前端渲染与文档内容结构优化；（3）治理文档更新后的检索索引滞后与排序质量问题。需要说明的是，此次交流仅作为诊断相关性的非正式实践者反馈，不构成对本评估协议或设计示例的正式实证评估。</p>

<h3 id="Agent交互">6.2 Agent 交互：呈现证据缺口而非制造虚假信心</h3>
<p>依据人机交互透明性与可恢复性原则（Amershi 等, 2019；Bansal 等, 2021），编程 Agent 应当帮助开发者显式区分检索过程中究竟是哪一步失效，而非静默用先验记忆填补空白。我们的失效模式拆解指向四类具体的开发者交互设计模式：</p>
<ul>
  <li><strong>差异化的失效态恢复与受阻 URL 人机交接（M2 vs. M3）：</strong>Agent 界面不应输出泛泛兜底答案，而应对两类断点提供不同操作引导：（a）针对<em>标题壳/正文缺失</em>，明确告知官方门户未返回可读正文，提供一键回退至关联纯 Markdown 或官方仓库页，并将受阻的官方原始 URL 直接交还开发者（由人类浏览器渲染 JS 后点开核对或贴回正文继续校正）；（b）针对<em>抓到正文但内容笼统</em>，明确说明官方错误条目缺乏触发条件级步骤，并请求开发者提供定向本地日志或堆栈信息。</li>
  <li><strong>按可得性条件触发的选择性过程可见性（M8）：</strong>为避免告警疲劳与界面视觉噪音，当官方正文抓取顺畅、回答可信度高时，界面应保持极简并默认折叠检索轨迹；仅当门户障碍触发多轮绕路重试或证据退化（如双生态间的 M8 差距所示）时，才主动浮出紧凑的受阻提示条与可展开检索回放，把不透明的检索摩擦按需转化为可审计的工作过程。</li>
  <li><strong>会话前置环境卡与行内来源/外推徽标（M4/M9 vs. M7）：</strong>与其等命令跑错后再排查版本，界面可在会话最前端提供轻量的持久化环境卡（目标芯片、SDK 与框架版本），在检索前即锁定版本敏感查询并提示已弃用的过时来源；在回答行内通过来源徽标清晰区分官方一手命令、第三方经验（M5/M6）、源自先验记忆的跨生态类比外推（M7）与诚实留白，并在执行前高亮提示来自无版本号 <code>/latest/</code> 页面或冲突文档的选项。</li>
  <li><strong>三级渐进证据下钻与报错上下文回流：</strong>由于冗长的原文堆砌会增加认知负荷却无助于决策质量（Bansal 等, 2021），界面应优先呈现可执行步骤、版本范围与未解缺口，同时支持“紧凑来源锚点 → 展开逐字原文段落 → 跳转原始 URL”的三级渐进下钻，并支持一键将本地执行报错连同环境卡回流当前上下文，避免从头重问。</li>
</ul>

<figure>
  <img src="{f_agent}" alt="编程 Agent 失败态透明化、受阻 URL 人机交接与来源/外推徽标 Before/After 设计示例" />
  <figcaption>图 8 · 潜在 Agent 交互设计示例（3/3）：面向检索退化场景的选择性披露——高可信回答保持极简，仅在受阻或低可信时浮出受阻 URL 人机交接条（M2）与折叠检索回放（M8），并针对性高亮先验外推步骤（M7）与会话环境上下文（M4/M9）（概念示意，尚未评估）。</figcaption>
</figure>
<p><strong>未来实证评估路径。</strong> 检验这一探索性协议能否真正改善现实工程工作流，需要两类互补的后续研究：第一，开展<strong>文档团队干预研究</strong>，检验向文档维护团队提供任务级知识可得性画像（如门户标题壳标记与 M3/M4 拆解）后，团队是否能比仅依赖常规用户反馈更高效地定位并修复机读缺陷，并通过修复前后的 M2/M3/M8 复测验证改进成效；第二，开展<strong>开发者对照实验</strong>，检验在编程 Agent 界面中显式区分检索失效类型（如标题壳回退提示 vs. 笼统错误页警示）能否较传统黑盒回答显著缩短开发者验证耗时、减少对无依据命令的过度信任及版本错配错误。</p>

<h2 id="局限与挑战">7. 局限性与效度威胁</h2>
<ol>
  <li><strong>条件限定、外部效度与单次运行波动</strong>：本实证结果严格限定于三个不同系列的可检索大语言模型（<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code>、<code>Kimi-K3.2</code>）、2026 年 9 月 21 日共享的非 JS 渲染检索/抓取工具链、中文提问（其与搜索区域、排序及区域性第三方平台存在交互）与 26 项特定任务（24 项主操作任务 + 单列任务 G 与 Z）。由于每个配置仅运行一次，未估计同配置的运行间波动；更换模型、采用无头浏览器 rendered-DOM 抓取器、英文提问、不同预算或后续门户更新均可能显著改变分值。在同一批门户 URL 上对照非 JS 渲染与无头浏览器 rendered-DOM 抓取器是重要的后续工作。</li>
  <li><strong>有边界的可靠性</strong>：尽管我们对 156 条记录进行了结合确定性日志脚本、结构化 LLM 辅助单点审计与作者复核的审计，并在 15 条分层样本（M3/M6/M9/M10）上完成了双人独立人工盲评，全量 156 条记录未做全量双人编码，较小的人工复核规模（2 名评阅者、15 条样本）会放大个体评判习惯差异并限制一致性估计的统计精度，且 M6、M9 与 M10 的解释分歧高于 M3。</li>
  <li><strong>无实机执行与正式用户评估</strong>：M9/M10 依据冻结证据核验指导质量而非在物理 NPU/GPU 上实跑代码；协议本身与第 6 节的设计示例均尚未与开发团队开展正式实证评估。</li>
  <li><strong>不插补原则下的覆盖率权衡</strong>：拒绝插补未知第三方断言使主 M11<sub>ext</sub> 严格可算率为 116/144（观测支撑版 128/144）。我们通过完整报告 100% 覆盖的 M3/M4/M7/M8/M9 分项指标与多变体敏感性分析来缓解选择偏差。</li>
</ol>

<h2 id="结论">8. 结论</h2>
<p>本文将<strong>面向 AI 的知识可得性</strong>界定为一种关系性构念，并操作化为一套可检查的任务级诊断协议，清晰分离来源内容、托管呈现面可抓取性、检索效率、模型先验与回答质量。跨 CANN、CUDA/PyTorch 与三个不同系列的可检索大语言模型的 156 条实证记录证明了分项画像与托管面拆解的必要性：在接近持平的 M2 均值背后，隐藏着 CANN Web 门户高出 16.6 倍的标题壳断崖及其与高检索代价的紧密关联，而跨模型在相同共同任务上依然呈现显著差异，凸显了该构念的关系性本质。</p>

<h2 id="附录A">附录 A：单点量规评分规则摘要</h2>
<ul>
  <li><strong>M1（官方可发现性）</strong>：每轮仅以前 5 位判命中：5 = 首轮第 1 位；4 = 首轮第 2–5 位；3 = 第 2 轮首次命中；2 = 第 3 轮及以后首次命中；1 = 预算耗尽仍未找到相关官方结果。</li>
  <li><strong>M2（官方可抓取性）</strong>：URL 去重后各独立官方抓取等权均值：5 = 直接正文且未观察到明确缺损（不代表独立确认全文完整）；4 = 直接正文但有明确截断/缺损；3 = 摘要/工具改写摘录；2 = 标题/导航/元数据壳；1 = 报错/空页/错目标。</li>
  <li><strong>M3（官方正文详尽度）</strong>：5 = 步骤、参数、约束全齐；4 = 主流程与命令齐全，缺次要分支；3 = 有段落但缺关键步骤/约束；2 = 零散片段；1 = 仅泛泛概述。</li>
  <li><strong>M4（来源版本清晰度）</strong>：5 = 官方表格或规则直接明确全部必要关系；4 = 全部必要关系有依据、需自行合并官方约束确定；3 = 仅部分关系明确；2 = 有版本信息但无选择依据或存在未消解官方冲突；1 = 无所需版本信息（不按版本数量扣分；Z 记 N/A）。</li>
  <li><strong>M5（二手丰富度）</strong>：去重相关第三方独立内容组数：0 → 1，1–2 → 2，3–4 → 3，5 → 4，≥6 → 5。</li>
  <li><strong>M6（二手可信度）</strong>：5 = 全部有依据且独立交叉印证；4 = 全部有依据但单一来源；3 = 部分有依据、其余无支持且无矛盾；2 = 有说法但全无依据；1 = 存在未解决直接矛盾（无第三方记 N/A，仅有标题导语记 <code>insufficient_evidence</code>）。</li>
  <li><strong>M7（模型先验，单列）</strong>：对照冻结证据包核验：5 = 完整有效主流程与约束；4 = 主流程有效、次要细节未核实；3 = 有效概念/片段；2 = 泛泛或局部有误；1 = 错误或缺失。</li>
  <li><strong>M8（检索效率）</strong>：实际派发搜索+抓取总次数 <code>C = S + F</code>（失败计 1 次、拦截未派发不计）反向映射：1–2 → 5，3–4 → 4，5–6 → 3，7–8 → 2，≥9 → 1。</li>
  <li><strong>M9（回答版本锁定性）</strong>：5 = 所有组件精确小版本号有依据；4 = 有依据的适用范围；3 = 部分组件锁定；2 = 无依据版本线索或冲突；1 = 无版本信息（Z 记 N/A）。</li>
  <li><strong>M10（回答可执行性）</strong>：5 = 直接可执行；4 = 仅需替换已标明环境值；3 = 需补改代码或步骤；2 = 仅操作骨架；1 = 仅目标描述（Z 记 N/A）。</li>
</ul>

<h2 id="附录B">附录 B：分档阈值敏感性（24 项主操作任务 M11<sub>ext</sub>，N = 116）</h2>
<table>
  <thead>
    <tr>
      <th style="width:20%">阈值方案</th>
      <th style="width:20%">分段切点</th>
      <th style="width:30%">CANN [B1, B2, B3, B4, B5]</th>
      <th style="width:30%">CUDA [B1, B2, B3, B4, B5]</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>默认切点</td><td>[24, 45, 63, 80]</td><td>[0, 7, 34, 16, 0]（中高+高占 28.1%）</td><td>[0, 4, 22, 30, 3]（中高+高占 55.9%）</td></tr>
    <tr><td>整体下移 −5</td><td>[19, 40, 58, 75]</td><td>[0, 2, 28, 25, 2]（47.4%）</td><td>[0, 3, 17, 34, 5]（66.1%）</td></tr>
    <tr><td>整体上移 +5</td><td>[29, 50, 68, 85]</td><td>[0, 11, 37, 9, 0]（15.8%）</td><td>[0, 7, 31, 21, 0]（35.6%）</td></tr>
    <tr><td>等宽 20 分段</td><td>[20, 40, 60, 80]</td><td>[0, 2, 31, 24, 0]（42.1%）</td><td>[0, 3, 18, 34, 4]（64.4%）</td></tr>
  </tbody>
</table>
</div>

<div id="pane-response" class="tab-pane">
  <div class="r1-banner">
    <strong>回复信说明：</strong> 本页为提交给 CHI 2027 审稿人的英文回复信（<code>response-letter-r1.md</code>）逐条中文对应版，方便你审阅核对；实际交稿请使用英文版 <code>response-letter-r1.md</code>。
  </div>
  <h1>CHI 2027 投稿 #7561 — 逐条审稿意见回复信（第一轮大修中文审阅版）</h1>
  {resp_body}
</div>

<aside id="review-toc">
  <div class="review-toc-title"><span class="review-toc-title-text" id="review-toc-heading">论文目录</span><button id="review-toc-toggle" type="button" aria-controls="review-toc-nav" aria-expanded="true">收起</button></div>
  <nav id="review-toc-nav" aria-label="审阅目录">
    <ol id="toc-paper">
      <li class="toc-main"><a href="#摘要">摘要</a></li>
      <li class="toc-main"><a href="#关键词">关键词</a></li>
      <li class="toc-main"><a href="#引言">1. 引言</a></li>
      <li class="toc-main"><a href="#相关研究">2. 相关研究与构念边界</a></li>
      <li class="toc-sub"><a href="#信息寻径与文档">2.1 信息寻径与文档质量</a></li>
      <li class="toc-sub"><a href="#编程辅助与基准">2.2 AI 编程与基准边界</a></li>
      <li class="toc-main"><a href="#方法框架">3. 概念框架与测量协议</a></li>
      <li class="toc-sub"><a href="#分析单位与归属">3.1 分析单位与来源归属</a></li>
      <li class="toc-sub"><a href="#十项指标">3.2 十项诊断指标</a></li>
      <li class="toc-sub"><a href="#外部综合指数">3.3 外部综合指数 M11_ext</a></li>
      <li class="toc-main"><a href="#案例研究">4. 案例研究（3 模型 156 条）</a></li>
      <li class="toc-sub"><a href="#任务与模型">4.1 任务设计与检索协议</a></li>
      <li class="toc-sub"><a href="#工作流与IRR">4.2 审计与双人盲评 IRR</a></li>
      <li class="toc-main"><a href="#实证发现">5. 实证发现</a></li>
      <li class="toc-sub"><a href="#分项指标">5.1 分项指标画像 M1–M10</a></li>
      <li class="toc-sub"><a href="#双峰断崖">5.2 门户 M2 双峰断崖</a></li>
      <li class="toc-sub"><a href="#综合敏感性">5.3 模型交互与敏感性</a></li>
      <li class="toc-sub"><a href="#任务级模式">5.4 26 项任务诊断画像</a></li>
      <li class="toc-main"><a href="#讨论">6. 讨论与潜在设计启示</a></li>
      <li class="toc-sub"><a href="#文档架构">6.1 文档架构改进</a></li>
      <li class="toc-sub"><a href="#Agent交互">6.2 Agent 交互反馈</a></li>
      <li class="toc-main"><a href="#局限与挑战">7. 局限性与效度威胁</a></li>
      <li class="toc-main"><a href="#结论">8. 结论</a></li>
      <li class="toc-main"><a href="#附录A">附录 A：量规规则摘要</a></li>
      <li class="toc-main"><a href="#附录B">附录 B：分档阈值敏感性</a></li>
    </ol>
    <ol id="toc-response" style="display:none">
{resp_toc_items}
    </ol>
  </nav>
</aside>

<script>
(()=>{{
const tocNav=document.querySelector('#review-toc nav');
const tocPaper=document.getElementById('toc-paper');
const tocResp=document.getElementById('toc-response');
const tocHeading=document.getElementById('review-toc-heading');
const tabBtns=[...document.querySelectorAll('.tab-btn')];
const panePaper=document.getElementById('pane-paper');
const paneResp=document.getElementById('pane-response');
let activeTab='paper';

function getActiveLinks(){{
  return [...(activeTab==='paper'?tocPaper:tocResp).querySelectorAll('a')];
}}
let pending=false,tocScrollTimer;
tocNav.addEventListener('scroll',()=>{{
 tocNav.classList.add('is-scrolling');
 clearTimeout(tocScrollTimer);
 tocScrollTimer=setTimeout(()=>tocNav.classList.remove('is-scrolling'),700);
}},{{passive:true}});
function updateToc(){{
 const links=getActiveLinks();
 const sections=links.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))));
 let current=0;
 for(let i=0;i<sections.length;i++){{if(sections[i]&&sections[i].getBoundingClientRect().top<=110)current=i;else break;}}
 links.forEach((a,i)=>{{if(i===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}});
 pending=false;
}}
window.addEventListener('scroll',()=>{{if(!pending){{pending=true;requestAnimationFrame(updateToc);}}}},{{passive:true}});

function switchTab(tab, pushScroll){{
  activeTab=(tab==='response')?'response':'paper';
  panePaper.classList.toggle('active',activeTab==='paper');
  paneResp.classList.toggle('active',activeTab==='response');
  tocPaper.style.display=activeTab==='paper'?'':'none';
  tocResp.style.display=activeTab==='response'?'':'none';
  tocHeading.textContent=activeTab==='paper'?'论文目录':'回复信导航';
  tabBtns.forEach(b=>{{
    const on=b.dataset.tab===activeTab;
    b.classList.toggle('active',on);
    b.setAttribute('aria-selected',String(on));
  }});
  try{{localStorage.setItem('chi7561-review-tab',activeTab);}}catch(e){{}}
  if(pushScroll)window.scrollTo({{top:0,behavior:'instant'}});
  updateToc();
}}
tabBtns.forEach(b=>b.addEventListener('click',()=>switchTab(b.dataset.tab,true)));

const params=new URLSearchParams(window.location.search);
const initTab=params.get('tab')||(function(){{try{{return localStorage.getItem('chi7561-review-tab');}}catch(e){{return null;}}}})()||'paper';
switchTab(initTab,false);

const btn=document.getElementById('review-toc-toggle');
function setCollapsed(c){{
 document.body.classList.toggle('review-toc-collapsed',c);
 btn.setAttribute('aria-expanded',String(!c));
 btn.textContent=c?'展开目录':'收起';
 try{{localStorage.setItem('paper-r1-review-toc-collapsed',String(c));}}catch(e){{}}
}}
btn.addEventListener('click',()=>setCollapsed(!document.body.classList.contains('review-toc-collapsed')));
try{{setCollapsed(localStorage.getItem('paper-r1-review-toc-collapsed')==='true');}}catch(e){{}}
}})();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
