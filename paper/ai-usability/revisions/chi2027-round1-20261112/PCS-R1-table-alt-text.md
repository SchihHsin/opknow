# PCS 可访问性替代文本（Revision 1）

正文中的 8 张图均已在 LaTeX 源码中提供 `\Description{...}`。以下为 6 张表的替代文本，可复制到 PCS 对应表格字段。

1. **Table 1 — Positioning knowledge availability for AI relative to adjacent evaluation traditions.** 比较 IR/RAG 评估、面向人的文档可用性、编码 Agent 基准与本文 AI 知识可用性诊断的研究对象、常用指标和测量边界；本文聚焦指定 Agent 与工具条件下的任务级知识供给，并区分来源、托管表面、工具交互、模型先验和回答层。
2. **Table 2 — Diagnostic indicators M1–M10.** 按指标列出分析层、证据来源类型和 1–5 分可观察判据：M1 官方来源可发现性，M2 官方页面可抓取性，M3 正文细节，M4 版本清晰度，M5 第三方内容丰富度，M6 第三方可靠性，M7 模型先验知识，M8 检索效率，M9 回答版本锁定，M10 回答可执行性；高分表示更有利，适用性例外另行注明。
3. **Table 3 — Representative paired task prompts.** 展示三个意图配对的 CUDA/PyTorch 与 CANN 任务摘要：J 环境变量配置、I 版本兼容性核验、X 内存越界调试；两侧问题保持相同开发意图。
4. **Table 4 — Bounded two-evaluator blind human reliability summary.** 汇总 15 个分层抽样 episode 上主评分者、两位盲评者之间的评分一致性，包括样本单元数、完全一致率、相差不超过 1 分比例、线性与二次加权 Kappa、区间 Krippendorff’s alpha，以及总体偏差和各指标表现。
5. **Table 5 — Individual indicator summaries.** 汇总 24 个主要任务、144 个 episode 的 M1–M10 结果：合计有效评分数（scored/144）、CANN 与 CUDA 的均值/标准差/中位数、CUDA 减 CANN 的配对差及 episode 级和任务聚类 95% bootstrap 区间，并列出 DeepSeek、GLM、Kimi 的分模型差值；粗体区间表示未跨零。
6. **Table 6 — Score-band cut-point sensitivity for M11_ext.** 在 116 个可计算 episode（CANN 57、CUDA 59）上比较默认、阈值整体下移 5 分、上移 5 分和等宽四种 5 档切点方案；表中给出各档 episode 数及落入最高两档的比例。四种方案下 CUDA 的最高两档占比均高于 CANN。
