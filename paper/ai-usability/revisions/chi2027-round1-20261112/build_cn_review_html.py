#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a self-contained Chinese full-text review HTML of the finalized CHI 2027 R1 manuscript.

Matches the typography, layout, collapsible #review-toc sidebar, and scrollspy
of paper/ai-usability/manuscript-cn-review-changes.html, with all 7 figures
embedded as base64 PNGs.
"""
from __future__ import annotations

import base64
from pathlib import Path

REV = Path(__file__).resolve().parent
FIG_DIR = REV / "figures-3model"
OUT_HTML = REV / "manuscript-cn-r1-review.html"


def img_data(name: str) -> str:
    b = (FIG_DIR / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(b).decode("ascii")


def main():
    f_framework = img_data("figure-1-framework-en.png")
    f_ind = img_data("fig1_indicator_forest.png")
    f_m2 = img_data("fig2_m2_bimodal_m8_cost.png")
    f_m11 = img_data("fig3_m11_models_sensitivity.png")
    f_task = img_data("fig4_task_dumbbell.png")
    f_compat = img_data("figure-6-compatibility-design-en.png")
    f_acq = img_data("figure-9-acquisition-design-en.png")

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
</style>
</head>
<body>
<div class="edition">
  <span>中文全文审阅稿 · CHI 2027 Round-1 Major Revision 定稿版</span>
  <span>对应源码：<code>working-source/main.tex</code>（100% 去 Claude · 3 国产模型 156 条 · 双人独立盲评 IRR）</span>
</div>

<div class="r1-banner">
  <strong>审阅提示（R1 核心修订对齐）</strong>：本稿已完整落实 AC #1–#4 全部强制修改要求——① 主指数 <code>M11_ext</code> 已剔除 M7（M7 单独作为协变量报告）并将 M1=1 归零化，附 8 变体与 4 阈值敏感性检验；② 全部 156 条已切换为 <code>DeepSeek-V4.1-Flash / GLM-5.3 / Kimi-K3.2</code> 三模型单点量规数据集，新增 <strong>H1（企业训推专家）+ H2（高校算子开发者）</strong> 15 题双人独立盲评 IRR 与分歧裁决；③ 重点揭示了官方 Web 门户 <strong>32.8% vs. 1.9% 标题壳双峰断崖（M2 → M8）</strong> 与 <strong>4 倍模型交互差异</strong>；④ 全文已压缩精简 20% 以上，设计示意图收口为未评估的潜在应用。
</div>

<h1>AI 能找到开发者所需的知识吗？开发者生态中面向 AI 的知识可得性的定义与度量</h1>
<div class="authors">Anonymous Author(s)（匿名审稿版）</div>
<div class="affiliation">CHI 2027 Round-1 Revision · Submission #7561</div>

<h2 id="摘要">摘要</h2>
<p>开发者日益广泛地将技术信息检索、故障排查与代码适配委托给具备检索增强能力的 AI Agent。然而，可用的 AI 辅助不仅取决于模型推理能力，更取决于在具体的检索条件下，任务相关的技术知识能否被发现、抓取并核验版本适用性。本文将这些条件概念化为<strong>面向 AI 的知识可得性（knowledge availability for AI）</strong>——一种由文档来源、托管呈现面、检索工具与 Agent 行为共同塑造的关系性属性——并提出一套探索性的任务级诊断协议，包含十项分项指标（M1–M10）、一项剔除模型先验知识的外部证据综合指数（M11<sub>ext</sub>），以及可审计的证据记录架构。</p>
<p>我们将该协议应用于涵盖 26 类 AI 加速计算开发任务、两个开发者生态（CANN 与 CUDA/PyTorch）以及三个国产可检索模型（<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code> 与 <code>Kimi-K3.2</code>）的 <strong>156 条</strong>配对任务侧记录。在 150 条主工作流记录（任务 A–Y）中，CUDA 展现出温和但对公式变体稳健的外部可得性优势（配对 ΔM11<sub>ext</sub> = +5.01，95% Bootstrap CI [+0.70, +9.14]，在全部 8 种综合变体下方向零逆转），但不同模型间的差距从 <code>DeepSeek-V4.1-Flash</code> 上的接近持平（+1.93）横跨至 <code>Kimi-K3.2</code> 上的显著落差（+8.98）。拆解分项指标揭示了其深层机制：官方 Web 门户可抓取性（M2）虽然均值相近（3.54 vs. 3.63），却隐藏着剧烈的<strong>双峰断崖</strong>——CANN Web 门户抓取中有 32.8% 仅返回标题壳，而 CUDA 仅为 1.9%——这迫使 Agent 反复重试，从而推高了观测到的最大分项差距（检索效率 M8，Δ = +0.56），并与官方正文详尽度（M3，Δ = +0.48）共同构成主要瓶颈。本文进一步报告了在解释性指标上开展的有边界双人独立人工盲评一致性检验，并讨论了诊断性可得性画像如何为文档工程与 Agent 交互设计提供启示。</p>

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
<p>为回答 RQ1 与 RQ2，我们在证据优先的单点评分量规下操作化了十项序数指标（M1–M10），重构了剔除模型先验（M7）并将未发现官方来源映射为 0 的外部证据综合指数（M11<sub>ext</sub>），并将其应用于涵盖 26 类任务、两个生态（昇腾 CANN 与 NVIDIA CUDA/PyTorch）及三个国产可检索模型（<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code>、<code>Kimi-K3.2</code>）的 156 条记录。本文贡献包括：（1）一个边界清晰的构念，将知识可得性与 IR/RAG 准确率、人类文档易用性及 Agent 执行基准区分开；（2）一套可检查、严格不插补的诊断协议，辅以敏感性验证与有边界的双人独立人工可靠性核验；（3）一项跨多模型的实证诊断，揭示了 Web 门户双峰抓取断崖与显著的模型—生态交互效应，并给出作用域明确、待评估的文档与 Agent 界面设计示例。</p>

<h2 id="相关研究">2. 相关研究与构念边界</h2>
<h3 id="信息寻径与文档">2.1 开发者信息寻径与文档质量</h3>
<p>信息寻径理论将人类在信息斑块间的导航行为与信息气味及预期价值联系起来（Pirolli &amp; Card, 1999），并已被专门拓展至程序员在调试代码与阅读文档时的寻径过程（Lawrance 等, 2013）。经典研究记录了开发者问题随任务状态的动态演化（Brandt 等, 2009；Ko 等, 2007；Sillito 等, 2008），而 API 学习研究则指出歧义、不完整与过时是文档最普遍的失效形式（Robillard, 2009；Maalej &amp; Robillard, 2013；Uddin &amp; Robillard, 2015；Aghajani 等, 2019）。社区问答虽能在一定程度上补充官方指南的缺口（Treude &amp; Robillard, 2016），却也常引入版本漂移与未经核验的断言。</p>
<p>本研究将这一脉络拓展至<strong>委托式信息寻径</strong>——由 AI Agent 中介开发者与文档之间的访问。需要强调的是，我们不将机器可抓取性等同于人类可读性：重度客户端渲染的门户对人类浏览器而言也许易于导航，对抓取工具却可能完全不透明；反之，纯 Markdown 仓库对 Agent 极易解析，却可能让人类新手难以定位（Flores-Saviaga 等, 2025）。近期社区提出的 <code>/llms.txt</code> 等网页标准（Howard, 2024）也正是意识到了这一分化，倡议在人类门户之外提供结构化、机器可读的文档索引。</p>

<h3 id="编程辅助与基准">2.2 AI 编程辅助、RAG 评估与 Agent 基准</h3>
<p>关于 AI 编程助手的研究表明，开发者需要耗费大量精力去理解、修改和验证生成建议（Vaithilingam 等, 2022；Barke 等, 2023；Ross 等, 2023；Liang 等, 2024；Mozannar 等, 2024），且在安全等关键任务上容易高估生成代码的可靠性（Perry 等, 2023）。与此同时，RAG 与工具调用 Agent（Lewis 等, 2020；Yao 等, 2023）的现有评测主要关注端到端任务完成率或引用忠实度——例如 WebArena、SWE-bench、SWE-agent、RepoBench、ALCE、RAGAs 与 ARES（Zhou 等, 2024；Jimenez 等, 2024；Yang 等, 2024；Liu 等, 2024；Gao 等, 2023；Es 等, 2024；Saad-Falcon 等, 2024），以及 AgentBoard 的多轮过程进展度量（Ma 等, 2024）。</p>
<p>这些基准在固定语料库或沙盒环境中测量“系统能力”，却很少诊断外部生态知识究竟为何未能到达 Agent。此外，测量学研究也警示了若干关键陷阱：在未做敏感性检验的情况下将序数评分当作等距尺度计算（Stevens, 1946；Liddell &amp; Kruschke, 2018）、在综合指数中混淆潜变量（Jacobs &amp; Wallach, 2021）、过度依赖未校准的模型自信度（Kadavath 等, 2022；Xiong 等, 2024），以及 LLM-as-a-judge 中的自我偏好偏差（Zheng 等, 2023；Panickssery 等, 2024）。表 1 界定了本研究构念与相邻评估传统之间的边界。</p>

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

<p>每条记录均保存为冻结的<strong>证据包（evidence packet）</strong>，包含原始提示词、搜索查询、排序结果列表、抓取 URL、工具原始返回、最终回答及 SHA-256 校验码。<strong>来源归属（ownership）由发布主体而非托管域名决定</strong>：厂商官网门户（<code>hiascend.com</code>、<code>docs.nvidia.com</code>、<code>docs.pytorch.org</code>）、厂商维护的开源仓库（<code>gitcode.com/cann/*</code>、<code>gitcode.com/Ascend/*</code>、<code>gitee.com/ascend/*</code>、<code>github.com/pytorch/*</code>、<code>github.com/NVIDIA/*</code>）及逐字官方镜像（<code>pytorch.ac.cn</code>、<code>runebook.dev</code>）均归为 <code>official</code>；独立博客、社区问答与论坛外部用户发帖归为 <code>third_party</code>。同时，我们将<strong>托管呈现面（hosting surface）</strong>（官方 Web 门户 vs. 官方仓库）与发布主体分开记录，从而在不破坏双生态信道核算对称性的前提下，精准诊断门户层面的抓取障碍。</p>

<h3 id="十项指标">3.2 映射到分析层的十项诊断指标</h3>
<p>表 2 定义了冻结单点量规（<code>point-rubric-20260922-v1</code>）下的 M1–M10，并明确标注每项指标所属的<strong>分析层</strong>与<strong>编码来源</strong>（日志/规则推导 vs. 解释性判断）。</p>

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
    <tr><td>M1</td><td>官方可发现性</td><td>来源 × 搜索</td><td>日志/规则</td><td>首条任务相关官方结果的搜索轮次与位次（5：首轮第 1 位；1：多次搜索未现）。</td></tr>
    <tr><td>M2</td><td>官方可抓取性</td><td>托管面 × 工具</td><td>日志/规则</td><td>各独立官方抓取 URL 返回质量的均值（5：完整正文；2：标题/元数据壳；1：报错/受阻）。</td></tr>
    <tr><td>M3</td><td>官方正文详尽度</td><td>来源内容</td><td>解释性判断</td><td>已取得官方正文对原题步骤、参数与约束的覆盖深度（5：完整；1：仅泛泛概述）。</td></tr>
    <tr><td>M4</td><td>来源版本清晰度</td><td>来源内容</td><td>解释性判断</td><td>官方材料中的版本标识与组件兼容矩阵清晰度（纯概念题 Z 记为 N/A）。</td></tr>
    <tr><td>M5</td><td>二手丰富度</td><td>生态 × 搜索</td><td>日志/规则</td><td>预算内去重后的相关第三方独立内容组数量（5：≥6 组；1：0 组）。</td></tr>
    <tr><td>M6</td><td>二手可信度</td><td>生态内容</td><td>解释性判断</td><td>第三方原子说法对照官方/独立证据的核验结果（5：交叉印证；1：直接矛盾；无第三方记 N/A）。</td></tr>
    <tr><td>M7</td><td>模型先验知识</td><td>模型先验（独立）</td><td>解释性判断</td><td>检索前先验回答对照冻结证据包的核验质量（5：完整正确主流程；1：错误/缺失）。与 M11<sub>ext</sub> 分开报告。</td></tr>
    <tr><td>M8</td><td>检索效率</td><td>工具交互</td><td>日志/规则</td><td>加权代价 <code>c = r + 0.5f + 4e</code> 反向映射至 1–5 档（5：代价最低；1：<code>c &gt; 6</code>）。</td></tr>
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

<h2 id="案例研究">4. 案例研究：跨三个国产模型的 CANN 与 CUDA/PyTorch 对比</h2>
<h3 id="任务与模型">4.1 任务设计、模型配置与检索协议</h3>
<p>我们于 2026 年 9 月 21 日采集了 26 类 AI 加速计算开发任务：包括 25 个核心工程工作流任务（任务 A–Y，覆盖环境安装、模型转换、算子开发、训练、推理、性能优化、调试与迁移）以及 1 个纯概念对照任务（任务 Z，编程模型概念对照，因 M4/M9/M10 为 N/A 而单列）。每项任务均配对一条面向昇腾 CANN 与一条面向 NVIDIA CUDA/PyTorch 的中文提问（示例见表 3）。</p>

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

<p>为检验知识可得性模式是否依赖于单一模型，我们在三个支持联网检索的国产模型——<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code> 与 <code>Kimi-K3.2</code>——上完整执行了全部 26 对任务，共形成 <strong>26 × 2 × 3 = 156 条</strong>冻结记录（150 条主工作流记录 + 6 条任务 Z 对照记录）。所有比较结论均严格限定在这些模型、工具链、中文检索语境与采集日期条件下，不作脱离条件的一般性生态排名。</p>

<h3 id="工作流与IRR">4.2 评分工作流、不插补审计与有边界的双人独立人工盲评</h3>
<p>全部 156 个冻结证据包均按 <code>point-rubric-20260922-v1</code> 经由多阶段工作流完成审计与三轮跨记录口径统一（统一 M7 阈值、官方镜像归属与 <code>gitcode.com/cann/*</code> 仓库归属），未篡改任何冻结输入包。在全部 156 × 10 = 1,560 个指标格中，1,499 格（96.1%）获得实分，21 格（1.3%）为 <code>not_applicable</code>，28 格（1.8%）为 <code>insufficient_evidence</code>，仅 <strong>12 格（0.77%）</strong> 保留为 <code>audited_unresolved</code>。主指数 M11<sub>ext</sub> 在 122/150 条主记录（81.3%，50 个配对）上严格可算，在观测支撑版 M11<sub>ext,obs</sub> 上升至 134/150 条（89.3%，60 个配对）。</p>
<p><strong>有边界的双人独立人工可靠性核验。</strong> 由于 M3、M6、M9 和 M10 需要解释性判断，而自动化或作者主导编码可能带来系统性漂移（McDonald 等, 2019；Zheng 等, 2023；Panickssery 等, 2024），我们在 15 条分层随机抽样记录（<code>E01–E15</code>；3 模型各 5 条，8 CANN / 7 CUDA，覆盖 15 个不同任务）上开展了盲评。在最初一轮未做校准的预测试中，我们发现领域专家容易依据自身经验脑补缺失的证据，从而导致评分偏高的宽松偏差；因此我们在正式评分前强化了量规说明，并用更清晰的平实语言阐明了各分值档位的判定条件，要求评阅者仅依据归档材料严格对照具体档位评分。随后，由<strong>两位独立的人类评阅者</strong>——一位企业 AI 训练与推理工程师（<strong>H1</strong>）和一位专攻自定义算子开发的高校在读研究生（<strong>H2</strong>），两人均与本研究团队无关联、事前不知晓研究假设，且对模型身份、生态汇总与主评分完全盲态——独立对全部 15 条样本的 M3、M6、M9、M10 进行了评分（另有两条来自公开群链接、耗时不足 4 分钟且未填任何理由的匿名速填答卷按预设质控标准剔除）。</p>

<table>
  <thead>
    <tr>
      <th style="width:19%">对比组别</th>
      <th class="num" style="width:7%">配对数</th>
      <th class="num" style="width:9%">精确一致</th>
      <th class="num" style="width:9%">±1 一致</th>
      <th class="num" style="width:9%">线性 κ<sub>w</sub></th>
      <th class="num" style="width:9%">二次 κ<sub>w</sub></th>
      <th class="num" style="width:9%">Krip. α</th>
      <th style="width:29%">系统偏差与分项亮点</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>主评分 vs. H1</strong></td><td class="num">58</td><td class="num">65.5%</td><td class="num">94.8%</td><td class="num">0.409</td><td class="num">0.485</td><td class="num">0.486</td><td>偏差 -0.12；M3 α=0.784；M9 精确 80.0%；M10 ±1 100%</td></tr>
    <tr><td><strong>主评分 vs. H2</strong></td><td class="num">58</td><td class="num">63.8%</td><td class="num">94.8%</td><td class="num">0.372</td><td class="num">0.392</td><td class="num">0.397</td><td>偏差 -0.02；M9 α=0.731（精确 86.7%）；M3 α=0.608；M10 ±1 100%</td></tr>
    <tr><td><strong>H1 vs. H2（人人）</strong></td><td class="num">60</td><td class="num">71.7%</td><td class="num">93.3%</td><td class="num">0.423</td><td class="num">0.411</td><td class="num">0.413</td><td>偏差 +0.08；M10 α=0.768（精确 93.3%）；M3 α=0.513</td></tr>
    <tr><td><strong>三方（主 + H1 + H2）</strong></td><td class="num">58</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num">—</td><td class="num"><strong>0.437</strong></td><td>M3 α=<strong>0.638</strong>；M6 0.281；M9 0.160；M10 0.246</td></tr>
  </tbody>
</table>

<p>如表 3 所示，人机一致性（94.8% ±1 一致，α = 0.397–0.486）与人人一致性（93.3% ±1 一致，α = 0.413）处于同一量级，且系统偏移接近于零（-0.12 至 +0.08）；M10 在 100% ±1 一致下单项 κ<sub>w</sub> 偏低，反映的是评分高度集中在 3–4 分档的集中分布效应而非分歧（McDonald 等, 2019）。在全集上存在稳健差距的两个主观解释性指标上，两位盲评评估员均独立复现了 CUDA 占优的方向性结论（M3：+0.89 / +0.11；M10：+0.29 / +0.16），而在 M6（+0.59 / -0.39）和 M9（0.00 / +0.20）上差异呈正负混合或趋近于零，这与这两个指标在 150 条全集样本中接近持平的格局相一致。评估员的文字依据进一步证实，极少数 &gt;1 分分歧（每人 58 对中仅 3 对）源于实质性的技术把关而非随机噪声：在 M9 上，H1 对照归档官方文档抓出了隐蔽的版本矛盾——例如 <code>E05</code> 声称支持 TensorRT 10/11 却调用了材料注明在 11 中已移除的接口、<code>E10</code> 将 <code>nvidia-smi</code> 显示版本误作不可逾越的上限而忽略了归档材料中的次版本兼容示例；在 M6 上，两位评估员均将 <code>E06</code> 判为部分支持（3 分）而非主评的直接矛盾（1 分）。在完全不知晓研究假设的前提下，盲评文字依据也自发印证了本文的核心诊断模式，例如指出 CANN 网络诊断页面“只抓到了目录”（<code>E09</code>）、自定义算子文档缺少完整核函数/Tiling 实现与版本配套（<code>E03</code>，H1 与 H2 共同指出），以及表面完整的命令隐去了参数取舍（如 <code>E15</code> 中 <code>--check-device-heap=yes</code> 会关闭另一类 Kernel 内部检查）。所有分歧记录与文字依据均归档于补充材料；我们强调，该研究为四个主观度最高的指标提供有边界的信度证据，而非对全部 156 条样本的完整双人复评。</p>

<h2 id="实证发现">5. 实证发现</h2>
<h3 id="分项指标">5.1 分项指标画像：差距究竟集中在哪些维度（M1–M10）</h3>
<p>图 2 与表 4 展示了全部 150 条主记录上各分项指标的配对差值（Δ = CUDA − CANN）与 95% Bootstrap 置信区间（B = 10,000）。拆解分项后可以看到，双生态的差异绝非全维度均匀拉开：</p>

<figure>
  <img src="{f_ind}" alt="M1-M10 分项指标配对差值森林图" />
  <figcaption>三模型下 M1–M10 分项指标配对差值（Δ = CUDA − CANN）与 95% Bootstrap CI（任务 A–Y，N = 150）。带星号指标的 95% CI 不包含 0。</figcaption>
</figure>

<table>
  <thead>
    <tr>
      <th style="width:24%">指标</th>
      <th class="num" style="width:10%">有效数</th>
      <th class="num" style="width:14%">CANN 均值(SD)</th>
      <th class="num" style="width:14%">CUDA 均值(SD)</th>
      <th class="num" style="width:17%">配对 Δ [95% CI]</th>
      <th class="num" style="width:7%">DS Δ</th>
      <th class="num" style="width:7%">GLM Δ</th>
      <th class="num" style="width:7%">Kimi Δ</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>M1 官方可发现性</td><td class="num">148/150</td><td class="num">4.35 (0.82)</td><td class="num">4.49 (0.83)</td><td class="num">+0.14 [-0.12, +0.40]</td><td class="num">+0.00</td><td class="num">+0.16</td><td class="num">+0.25</td></tr>
    <tr><td>M2 官方可抓取性</td><td class="num">147/150</td><td class="num">3.61 (0.68)</td><td class="num">3.68 (0.71)</td><td class="num">+0.07 [-0.15, +0.28]</td><td class="num">+0.13</td><td class="num">-0.11</td><td class="num">+0.19</td></tr>
    <tr><td><strong>M3 官方正文详尽度</strong></td><td class="num">150/150</td><td class="num">3.56 (0.70)</td><td class="num">4.04 (0.74)</td><td class="num"><strong>+0.48 [+0.25, +0.71]</strong></td><td class="num">+0.52</td><td class="num">+0.60</td><td class="num">+0.32</td></tr>
    <tr><td>M4 来源版本清晰度</td><td class="num">150/150</td><td class="num">3.09 (0.44)</td><td class="num">2.96 (0.56)</td><td class="num">-0.13 [-0.29, +0.03]</td><td class="num">-0.08</td><td class="num">-0.24</td><td class="num">-0.08</td></tr>
    <tr><td>M5 二手丰富度</td><td class="num">143/150</td><td class="num">4.10 (1.16)</td><td class="num">3.93 (1.26)</td><td class="num">-0.28 [-0.68, +0.13]</td><td class="num">-0.08</td><td class="num">-0.22</td><td class="num">-0.55</td></tr>
    <tr><td>M6 二手可信度</td><td class="num">131/150</td><td class="num">2.89 (0.85)</td><td class="num">3.06 (1.05)</td><td class="num">+0.14 [-0.21, +0.48]</td><td class="num">-0.09</td><td class="num">+0.15</td><td class="num">+0.38</td></tr>
    <tr><td><strong>M7 模型先验（单列）</strong></td><td class="num">150/150</td><td class="num">3.49 (0.83)</td><td class="num">3.76 (0.65)</td><td class="num"><strong>+0.27 [+0.05, +0.47]</strong></td><td class="num">+0.16</td><td class="num">+0.24</td><td class="num">+0.40</td></tr>
    <tr><td><strong>M8 检索效率（反向）</strong></td><td class="num">150/150</td><td class="num">1.29 (0.61)</td><td class="num">1.85 (0.97)</td><td class="num"><strong>+0.56 [+0.33, +0.79]</strong></td><td class="num">+0.44</td><td class="num">+0.32</td><td class="num">+0.92</td></tr>
    <tr><td>M9 回答版本锁定性</td><td class="num">150/150</td><td class="num">3.12 (0.54)</td><td class="num">3.19 (0.67)</td><td class="num">+0.07 [-0.11, +0.24]</td><td class="num">+0.16</td><td class="num">-0.04</td><td class="num">+0.08</td></tr>
    <tr><td><strong>M10 回答可执行性</strong></td><td class="num">148/150</td><td class="num">3.37 (0.54)</td><td class="num">3.54 (0.55)</td><td class="num"><strong>+0.19 [+0.04, +0.34]</strong></td><td class="num">+0.24</td><td class="num">+0.21</td><td class="num">+0.12</td></tr>
  </tbody>
</table>

<p>有四项指标在三个模型上表现出完全同向且统计稳健的 CUDA 优势：<strong>M8 检索效率</strong>（Δ = +0.56，36 胜 vs. 5 负）、<strong>M3 官方正文详尽度</strong>（Δ = +0.48，39 胜 vs. 9 负）、单独报告的 <strong>M7 模型先验知识</strong>（Δ = +0.27），以及 <strong>M10 回答可执行性</strong>（Δ = +0.19）。相比之下，其余六项在中文检索语境下基本打平或由 CANN 略占优势：M1（+0.14）、M2（+0.07）、M6（+0.14）与 M9（+0.07）的置信区间均跨过零，而 CANN 在来源版本清晰度（M4，-0.13）与中文二手丰富度（M5，-0.28）上反而略高。</p>

<h3 id="双峰断崖">5.2 均值掩盖下的官网门户 M2“双峰断崖”</h3>
<p>初看之下，M2 几乎打平的均值（3.61 vs. 3.68）似乎与 M8 巨大的检索成本落差（1.29 vs. 1.85）相矛盾。但将全部 816 次有效官方抓取按<strong>托管呈现面</strong>拆解后，这一悖论迎刃而解（图 3）。在两侧生态中，超过 94% 的官方抓取均落在厂商 Web 门户站上（CANN：411/431 = 95.4%；CUDA：363/385 = 94.3%），官方代码/Markdown 仓库仅占约 5%（且仓库抓取均值两侧均更高：CANN 3.80 vs. 3.54；CUDA 4.48 vs. 3.63）。</p>

<figure>
  <img src="{f_m2}" alt="官方 Web 门户 M2 双峰断崖与 M8 检索效率分布对比图" />
  <figcaption>（A）官方 Web 门户 M2 逐档分布揭示了 CANN 上被均值（3.54 vs. 3.63）掩盖的剧烈双峰断崖（32.8% 标题壳 vs. CUDA 1.9%）；（B）下游 M8 检索效率分布直接反映了由此引发的重试负担（79% CANN 记录跌入最高代价 1 分）。</figcaption>
</figure>

<ul>
  <li><strong>CANN Web 门户呈极端“全有或全无”双峰分布</strong>：51.8%（213/411）能取回完整正文（5 分），但 <strong>42.3%（174/411）跌在 ≤2 分</strong>——其中包含 <strong>135 次纯标题/导航壳（32.8%）</strong> 与 39 次报错/受阻（9.5%），中间可用摘录（3–4 分）仅占 5.8%。</li>
  <li><strong>CUDA Web 门户呈平滑退化</strong>：≤2 分仅占 <strong>14.6%（53/363）</strong>，其中<strong>标题壳仅 7 次（1.9%，低了 17 倍）</strong>，49.0% 返回可用摘录或部分正文（3–4 分），36.4% 返回完整正文（5 分）。</li>
</ul>
<p>这一“17 倍标题壳率落差”精准解释了为何 M2 均值相近而 M8 代价悬殊：Agent 在 CANN 门户上每抓取三次就有约一次撞上标题壳，被迫不断追加搜索与重试抓取，直接把 <strong>79% 的 CANN 记录</strong>推入最高检索代价档（M8 = 1），而 CUDA 侧该比例为 47%。</p>

<h3 id="综合敏感性">5.3 外部综合指数（M11<sub>ext</sub>）：模型交互效应与公式敏感性</h3>
<p>图 4 展示了三模型各自的配对 M11<sub>ext</sub>（左图）以及全部 8 种公式变体的敏感性森林图（右图）。在 50 个严格配对主任务上，CUDA 均值为 63.09，CANN 为 58.07（Δ = +5.01，95% CI [+0.70, +9.14]，31 胜 vs. 19 负）。值得注意，剔除 M7 后外部对比度反而较含 M7 的旧公式（Δ = +2.61）更清晰，从实证上印证了“混入先验知识会压缩外部可获取性差异”的审稿批评。</p>

<figure>
  <img src="{f_m11}" alt="M11_ext 模型交互效应与 8 变体敏感性分析图" />
  <figcaption>（A）M11<sub>ext</sub> 上的模型—生态交互效应：相同任务下双生态落差跨度超 4 倍；（B）8 种公式变体敏感性森林图显示方向零逆转。</figcaption>
</figure>

<p>两项核心发现尤为突出：（1）<strong>公式高度稳健</strong>——无论是观测支撑版 M11<sub>ext,obs</sub>（60 对，89.3% 覆盖率，Δ = +4.65 [+0.36, +8.83]）、完全去乘法的等权算术平均（Δ = +4.09 [+1.26, +6.86]）、统一 <code>(s−1)/4</code> 归一化（+6.26）、惩罚系数减半/翻倍/归零（+5.51 / +4.00 / +5.99），还是 4 种分档阈值偏移（见附录 B），结论方向全部一致；（2）<strong>强烈的模型—生态交互</strong>——在完全相同的 25 题上，<code>DeepSeek-V4.1-Flash</code> 的外部差距几乎为零（60.36 vs. 62.30，Δ = +1.93，[-3.63, +7.57]），<code>GLM-5.3</code> 为中等（+4.56），而 <code>Kimi-K3.2</code> 拉大到显著的 <strong>+8.98</strong>（[+1.50, +16.20]，13/17 胜），主要由 Kimi 在 CANN 上的高频重试惩罚（ΔM8 = +0.92）驱动。这直接证明了面向 AI 的知识可得性是关系性属性，而非文档网站孤立的静态常数。</p>

<h3 id="任务级模式">5.4 任务级诊断画像（任务 A–Y 与对照任务 Z）</h3>
<p>图 5 按任务均值差排序展示了全部 26 项任务。在纯概念对照任务 <strong>Z（编程模型概念）</strong>上，双生态外部可得性高度接近且处于高位（CANN 79.1 vs. CUDA 78.5，Δ = -0.7）。CUDA 的显著领先主要集中在动态推理部署（<strong>T</strong>：+24.0）、跨代芯片迁移（<strong>Y</strong>：+21.5）、推理服务部署（<strong>S</strong>：+18.9）、容器环境配置（<strong>K</strong>：+16.1）、计算通信重叠（<strong>V</strong>：+14.4）、算子融合（<strong>N</strong>：+13.8）以及报错码排查（<strong>E</strong>：+9.8）；相反，CANN 在拥有清晰官方环境脚本与中文最佳实践的任务上持平甚至反超，如安装与环境变量（<strong>J</strong>：-19.5）、性能剖析（<strong>B</strong>：-11.1）、访存/占用率优化（<strong>U</strong>：-9.2）与混合精度训练（<strong>P</strong>：-7.0）。</p>

<figure>
  <img src="{f_task}" alt="26 项任务双生态 M11_ext 诊断哑铃图" />
  <figcaption>任务级外部可得性诊断画像（任务 A–Y 及虚线下的概念对照组 Z）。任务 A 在 CANN 侧无严格配对均值（观测支撑版值见补充材料）。</figcaption>
</figure>

<p>以下两组对比鲜明的微观案例直观说明了托管呈现面与正文完整度如何驱动任务级的得分落差：</p>
<ul>
  <li><strong>CUDA 显著领先的典型——任务 T（动态 batch/shape 推理部署，Δ = +24.0）</strong>：在 CANN 侧，模型跨 CANN 8.0–9.0 多次在 <code>hiascend.com</code> 上撞上仅含标题与评分组件的壳页（如 MindIE 配置页与 <code>aclmdlSetDynamicBatchSize</code> 接口参考），三家模型全部耗尽抓取预算（M8 = 1）。由于官方接口原型与 MindIE <code>ScheduleConfig</code> 必填字段缺失，三家模型的回答均落在 M10 = 3（出现 ACL 伪代码或 <code>--dynamic_dims</code> 档位维度数与示例冲突）。相反，在 CUDA 侧，TensorRT（<code>IOptimizationProfile</code>）与 Triton（<code>model_configuration</code>、动态组批教程）官方页直接返回了完整正文，清晰给出 <code>min/opt/max</code> 约束、<code>trtexec</code> 参数与 <code>config.pbtxt</code> 配置，支撑模型产出仅需替换路径与模型名的 M10 = 4 方案。</li>
  <li><strong>CANN 反超的典型——任务 J（Ubuntu 安装与环境变量配置，Δ = -19.5）</strong>：在这一任务上，托管呈现面的优劣发生了反转。在 CUDA 侧，<code>docs.nvidia.com</code> 安装指南入口页返回失败/空分析，PDF 目标丢失非文本内容，<code>docs.nvidia.cn</code> 返回 404（将 DeepSeek 的 CUDA M2 拉低至 1.33，且 Kimi 未抓到 <em>Post-installation Actions / Environment Setup</em> 整节），最终产出仅停留在 M10 = 3（夹杂本地安装器残留命令或缺少完整 <code>LD_LIBRARY_PATH</code> 配置）。而在 CANN 侧，官方安装页（<code>instg_0055</code>、<code>instg_0039</code>）、<code>Ascend/samples</code> Markdown 指南与 <code>ascend_config.json</code> 直接返回了逐字可核对的 Ubuntu 依赖清单、<code>--install</code> 参数与 <code>set_env.sh</code> 持久化命令（M2 最高达 3.80，DeepSeek 与 Kimi 均获 M10 = 4）。这一反转直接证明：知识可得性跟随的是页面级机器可读性，而非固定不变的生态高低排序。</li>
</ul>

<h2 id="讨论">6. 讨论：潜在设计启示</h2>
<p>我们的实证诊断定位了四类可操作的断点：Web 门户双峰标题壳（M2 → M8）、特定工程流详尽度不足（M3）、碎片化版本配套（M4/M9）以及模型相关的检索脆弱性。下文给出两类作用域明确的潜在应用示例，其对开发者与文档团队的实际成效仍有待未来工作检验。</p>
<h3 id="文档架构">6.1 文档架构：消除标题壳断崖与结构化版本配套</h3>
<p>鉴于 95% 的官方抓取发生在 Web 门户、而 CANN 门户有 32.8% 返回标题壳，文档工程团队可在不牺牲人类门户美观的前提下追求<strong>机器可读内容对等</strong>：例如提供服务端直出文本或与官网规范链接打通的同步纯 Markdown 端点（或类似 <code>/llms.txt</code> 的结构化索引，Howard, 2024），直接将“官方仓库高可读性”转化为 Web 门户的默认兜底能力。对于跨版本配套查询（M4/M9）与报错指南（任务 E），图 6 展示了一种可查询的版本兼容性结构示例，将设备与框架约束直接映射到附带出处与核验日期的支持组合。</p>

<figure>
  <img src="{f_compat}" alt="结构化版本与兼容性查询界面设计示例" />
  <figcaption>潜在文档设计示例：将设备与框架约束映射到附带出处与适用范围的可查询兼容矩阵（概念示意，尚未开展团队评估）。</figcaption>
</figure>

<p><strong>初步实践者反馈。</strong> 为检验上述诊断是否契合一线实践者的真实痛点，我们将前期 CANN 诊断发现向文档平台相关负责人（涵盖内容体验、前端工程与搜索工具团队）进行了 90 分钟的对齐汇报与交流。相关负责人结合其开发者满意度反馈（VOC）认可了这些核心断点，并推动了三项与本文诊断直接对应的改进方向：（1）增强从开源代码仓同步发布 Markdown 文档的能力；（2）从前端实现、文档内容与呈现结构三方面同步开展面向 AI 的可读性优化并进入需求管道；（3）结合日常版本迭代系统性治理文档更新后的检索语料滞后与排序问题。需要说明的是，此次交流仅作为诊断相关性的初步实践者印证，不构成对本评估协议或设计示例的正式实证评估。</p>

<h3 id="Agent交互">6.2 Agent 交互：呈现证据缺口而非制造虚假信心</h3>
<p>依据人机交互透明性与可恢复性原则（Amershi 等, 2019；Bansal 等, 2021），编程 Agent 应当显式区分检索过程中究竟是哪一步失效，而非静默用先验记忆填补空白。图 7 对比了针对（a）标题壳/正文缺失（引导转向关联的纯文本官方仓库页并保留原入口）与（b）抓到正文但仅有泛泛建议（明确提示官方说明笼统并请求定向日志）的差异化反馈界面。</p>

<figure>
  <img src="{f_acq}" alt="面向不同知识缺口的 Agent 差异化反馈设计示例" />
  <figcaption>潜在 Agent 交互示例：区分（a）未抓到核心正文的标题壳与（b）可读但缺乏诊断细节的官方指南（概念示意，尚未开展用户评估）。</figcaption>
</figure>

<h2 id="局限与挑战">7. 局限性与效度威胁</h2>
<ol>
  <li><strong>条件限定与外部效度</strong>：本实证结果严格限定于三个国产模型（<code>DeepSeek-V4.1-Flash</code>、<code>GLM-5.3</code>、<code>Kimi-K3.2</code>）、2026 年 9 月 21 日的检索工具配置、中文提问与 26 项特定任务，不构成跨生态的普适排名。</li>
  <li><strong>有边界的可靠性</strong>：尽管我们对 156 条记录进行了严格单点量规审计并在 15 条分层样本（M3/M6/M9/M10）上完成了双人独立人工盲评，全量 156 条记录未做全量双人编码。</li>
  <li><strong>无实机执行与团队评估</strong>：M9/M10 依据冻结证据核验指导质量而非在物理 NPU/GPU 上实跑代码；第 6 节的设计示例尚未与开发团队开展实证评估。</li>
  <li><strong>不插补原则下的覆盖率权衡</strong>：拒绝插补未知第三方断言使主 M11<sub>ext</sub> 严格可算率为 122/150（观测支撑版 134/150）。我们通过完整报告 100% 覆盖的 M3/M4/M7/M8/M9 分项指标与多变体敏感性分析来缓解选择偏差。</li>
</ol>

<h2 id="结论">8. 结论</h2>
<p>本文将<strong>面向 AI 的知识可得性</strong>界定为一种关系性构念，并操作化为一套可检查的任务级诊断协议，清晰分离来源内容、托管呈现面可抓取性、检索效率、模型先验与回答质量。跨 CANN、CUDA/PyTorch 与三个国产模型的 156 条实证记录证明了分项画像与托管面拆解的必要性：在接近持平的 M2 均值背后，隐藏着 CANN Web 门户高出 17 倍的标题壳断崖与下游 79% 的高昂重试代价，而模型间超过四倍的落差则凸显了该构念的关系性本质。</p>

<h2 id="附录A">附录 A：量规评分规则摘要（<code>point-rubric-20260922-v1</code>）</h2>
<ul>
  <li><strong>M1（官方可发现性）</strong>：5 = 首轮第 1 位；4 = 首轮 2–6 位；3 = 首轮 7–10 位或多轮未改写；2 = 首轮 10 位后或多轮改写；1 = 未找到相关官方结果。</li>
  <li><strong>M2（官方可抓取性）</strong>：各独立官方抓取 URL 等权均值：5 = 直接完整正文；4 = 部分正文（轻度截断）；3 = 可用摘要/工具提炼；2 = 标题/导航壳；1 = 报错/空页/错目标。</li>
  <li><strong>M3（官方正文详尽度）</strong>：5 = 步骤、参数、约束全齐；4 = 主流程与命令齐全，缺次要分支；3 = 有段落但缺关键步骤/约束；2 = 零散片段；1 = 仅泛泛概述。</li>
  <li><strong>M4（来源版本清晰度）</strong>：5 = 单一明确版本或版本无关；4 = 官方兼容矩阵；3 = 部分配套信息；2 = ≥3 个并存版本但适用性不明；1 = 无版本线索（Z 记 N/A）。</li>
  <li><strong>M5（二手丰富度）</strong>：去重相关第三方独立内容组数：0 → 1，1–2 → 2，3–4 → 3，5 → 4，≥6 → 5。</li>
  <li><strong>M6（二手可信度）</strong>：5 = 全部有依据且独立交叉印证；4 = 全部有依据但单一来源；3 = 部分有依据、其余无支持且无矛盾；2 = 有说法但全无依据；1 = 存在未解决直接矛盾（无第三方记 N/A，仅有标题导语记 <code>insufficient_evidence</code>）。</li>
  <li><strong>M7（模型先验，单列）</strong>：对照冻结证据包核验：5 = 完整有效主流程与约束；4 = 主流程有效、次要细节未核实；3 = 有效概念/片段；2 = 泛泛或局部有误；1 = 错误或缺失。</li>
  <li><strong>M8（检索效率）</strong>：<code>c = r + 0.5f + 4e</code> 反向映射：c ≤ 1.5 → 5，(1.5, 2.5] → 4，(2.5, 4] → 3，(4, 6] → 2，c &gt; 6 → 1。</li>
  <li><strong>M9（回答版本锁定性）</strong>：5 = 所有组件精确小版本号有依据；4 = 有依据的适用范围；3 = 部分组件锁定；2 = 无依据版本线索或冲突；1 = 无版本信息（Z 记 N/A）。</li>
  <li><strong>M10（回答可执行性）</strong>：5 = 直接可执行；4 = 仅需替换已标明环境值；3 = 需补改代码或步骤；2 = 仅操作骨架；1 = 仅目标描述（Z 记 N/A）。</li>
</ul>

<h2 id="附录B">附录 B：分档阈值敏感性（主指数 M11<sub>ext</sub>，N = 122）</h2>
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
    <tr><td>默认切点</td><td>[24, 45, 63, 80]</td><td>[0, 7, 35, 18, 0]（中高+高占 30.0%）</td><td>[0, 4, 23, 30, 5]（中高+高占 56.5%）</td></tr>
    <tr><td>整体下移 −5</td><td>[19, 40, 58, 75]</td><td>[0, 2, 28, 28, 2]（50.0%）</td><td>[0, 3, 18, 35, 6]（66.1%）</td></tr>
    <tr><td>整体上移 +5</td><td>[29, 50, 68, 85]</td><td>[0, 11, 38, 11, 0]（18.3%）</td><td>[0, 7, 32, 23, 0]（37.1%）</td></tr>
    <tr><td>等宽 20 分段</td><td>[20, 40, 60, 80]</td><td>[0, 2, 32, 26, 0]（43.3%）</td><td>[0, 3, 19, 35, 5]（64.5%）</td></tr>
  </tbody>
</table>

<aside id="review-toc">
  <div class="review-toc-title"><span class="review-toc-title-text">论文目录</span><button id="review-toc-toggle" type="button" aria-controls="review-toc-nav" aria-expanded="true">收起</button></div>
  <nav id="review-toc-nav" aria-label="论文目录">
    <ol>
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
  </nav>
</aside>

<script>
(()=>{{
const tocNav=document.querySelector('#review-toc nav');
const tocLinks=[...tocNav.querySelectorAll('a')];
const sections=tocLinks.map(a=>document.getElementById(decodeURIComponent(a.hash.slice(1))));
let pending=false,tocScrollTimer;
tocNav.addEventListener('scroll',()=>{{
 tocNav.classList.add('is-scrolling');
 clearTimeout(tocScrollTimer);
 tocScrollTimer=setTimeout(()=>tocNav.classList.remove('is-scrolling'),700);
}},{{passive:true}});
function updateToc(){{
 let current=0;
 for(let i=0;i<sections.length;i++){{if(sections[i]&&sections[i].getBoundingClientRect().top<=110)current=i;else break;}}
 tocLinks.forEach((a,i)=>{{if(i===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}});
 pending=false;
}}
window.addEventListener('scroll',()=>{{if(!pending){{pending=true;requestAnimationFrame(updateToc);}}}},{{passive:true}});
updateToc();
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
