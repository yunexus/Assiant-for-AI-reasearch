---
name: venue-style-adapt
description: Adapts a finished paper draft to match the writing style, structure, and rhetorical conventions of recent papers from a target conference or journal, without ever modifying empirical numbers, equations, or citations (MIT).
license: MIT
---

# Venue Style Adaptation（目标会议/期刊文风适配，MIT）

> 在阶段 9 初稿完成后运行，帮助稿件贴合目标会议/期刊近 2–3 年已录用论文的叙述节奏与结构习惯。

## 绝对不变量（红线）
- **严禁改动任何实测数字、置信区间、p 值、表格结果**；
- **严禁改动数学公式语义与符号定义**；
- **严禁增删或篡改已核实的引用条目（`refs.bib`）**；
- **严禁将限定范围的新颖性陈述夸大为“全球首次/SOTA 全面碾压”**。

## 执行步骤
1. **收集语料**：请用户将目标 venue 近 2–3 年的 5–15 篇高质量正式论文（PDF 或纯文本，若需转文本可配合 `markitdown`）放入 `PROJ/09_paper/corpus/`。若用户暂未提供语料，跳过改写并在 `09_paper/style_adaptation.md` 如实注明原因，不得凭记忆编造风格统计。
2. **提炼风格规则（先给用户审阅）**：分析语料并写入 `PROJ/09_paper/style/style_guide.md`，涵盖：
   - 摘要结构（问题 → 痛点 → 核心方法 → 关键定量结果 → 意义句，是否符合 `venue_profile.md` 字数上限）；
   - 引言漏斗节奏（几段引出 gap、贡献列表风格、是否放 teaser 图）；
   - 方法节与实验节小标题命名习惯、表格强调方式（加粗/下划线/标准差写法）、消融与局限讨论位置；
   - 高频学术衔接词与避坑表达（去口语化、去过度夸大）。
3. **逐节改写**：经用户确认 `style_guide.md` 后，按节（Abstract → Introduction → Method → Experiments → Conclusion）微调句式、衔接和段落节奏，同时对照 `07_results/` 与 `refs.bib` 逐项复核数值与引用零变化。
4. **记录归档**：写出 `PROJ/09_paper/style_adaptation.md`，列明语料篇数、采用规则、修改段落清单及数值/公式/引用一致性自检结论。
