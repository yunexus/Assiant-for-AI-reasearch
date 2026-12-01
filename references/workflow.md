# 完整工作流（12 个阶段，全 AI 领域通用版）

每个阶段都按 `SKILL.md` 的标准循环执行：做完 → 写产出 → 记决策 → 查门槛 → 汇报 → 停下等用户确认。各阶段执行角色/模型与思考等级遵循 `AGENTS.md` 与 `stage-router.md`；机器门槛与人工确认项遵循 `references/gates.md`。

---

## 阶段 0 启动
**执行角色**：角色 A — Gemini 4 Neon（`medium`）；角色 B 协助只读算力检查。  
**目标**：把研究领域、问题、数据真实状态、独立分析单元与算力边界说清楚。
1. 运行 `init_project.py` 建项目（自动生成 `AGENTS.md` 与入口存根 `CLAUDE.md`/`GEMINI.md`，并写入本机私有的 `.pipeline_root`）。
2. 和用户逐项填 `research.yaml`：研究领域（`domain`）、目标、任务、模态、独立分析单元（`independent_unit`）、数据集（样本/单元数、获取状态）、截稿日期、目标 venue。不知道的写 `unknown`，**不替用户编**。
2a. **算力**：先运行 `check_compute.py`（只读），再按 `compute.md` 选本机 / Colab / 服务器 / 混合 / 未定。
3. 公开可申请的数据 ≠ 已取得；如实记录获取状态。
4. 列出“实施前未知项”，记入 `logs/decisions.md`。
5. **建立 `venue_profile.md`**：从 `templates/venue_profile_template.md` 复制，**打开目标会议/期刊官网复核**页数、模板、双盲要求与截止日期，写明官网链接与核对日期。

## 阶段 1 选题
**执行角色**：角色 A — Gemini 4 Neon（`high`）。  
**目标**：选定 1 个值得做、做得完、可证伪的 idea。
1. 用 `brainstorming-research-ideas` / `creative-thinking-for-research` 结合数据和算力约束发散 5–10 个机制不同的候选。
2. 用 `hypothesis-generation` + `scientific-critical-thinking` + `ai-research-handoff` 进行查重、可证伪性检查与多视角排序。
3. 产出 `01_ideas/selected_idea.md`：问题、核心假设、方法机制、**可证伪条件**、**最接近的已有工作**及差异、所需资源与主要风险。
4. 汇报 2–3 个备选及取舍理由，由用户选定。

## 阶段 2 相关工作
**执行角色**：角色 A — Gemini 4 Neon（`medium`）。  
**目标**：可核实的文献库，覆盖目标领域最新竞争工作。
1. `paper-lookup` 按目标领域（CV / NLP / 多模态情感 / 语音 / 时序 / 医疗 AI 等）检索近 2–3 年主流顶会顶刊及 arXiv 最新工作。
2. `citation-management` 生成 `refs.bib`，每条通过 DOI / 官方页面核实；arXiv 预印本在 `reference_audit.md` 中如实标注 `preprint`。
3. 写 `reference_audit.md`：每条文献的核实方式与结果；未核实单列，不进正文引用。
4. 发现几乎相同工作时停下汇报，决定调整 idea（回到阶段 1）或明确差异。

## 阶段 3 实验方案（编码前反冗余硬门禁）
**执行角色**：角色 A — Gemini 4 Neon（`high`，方案统筹 + 必要性审查 + 导出交接包）；角色 B — GPT-6.2 Astra（`high`，复核核心公式与损失规格）。  
**目标**：先砍掉一切无用实验，再冻结支撑核心主张的最小实验计划并封存交接包。
1. **【强制前置】实验必要性审查（编码前门禁）**：在冻结计划或进入阶段 5 编码前，必须对每个候选对比与消融运行 `skills/experiment-necessity-check/SKILL.md`，将裁决表与 `Run` / `Skip` / `Missing` 写入 `03_plan/necessity_check.md`：
   - 每个保留实验必须绑定明确的 `claim_id`；
   - 强制剔除未绑定具体 Claim 的防御性对比与排列组合消融；
   - 保留核心主张依赖的强公平基线、独立单元级划分与外部/留出验证。
2. 写 `experiment_plan.md`，包含核心主张（1–3 条）、强基线、最小必要消融、指标与统计方法、独立单元划分方案、**go/no-go 廉价证伪条件**、篇幅预算与算力预算。
3. **导出并封存标准化交接包 `03_plan/handoff/<run_id>/`**：
   ```powershell
   python PIPELINE/skills/ai-research-handoff/scripts/export_handoff.py --project PROJ --run-id run-001 --init
   # 填齐规格后执行校验与 SHA-256 封存：
   python PIPELINE/skills/ai-research-handoff/scripts/export_handoff.py --project PROJ --run-id run-001 --seal
   ```
   确保 `coding_agent_prompt.md` 已完成去敏感化（纯 PyTorch 张量规格书）并强制包含学习率/随机种子/损失权重 `assert` 启动校验。
4. 计划冻结后对角色 C 绝对只读；后续变更须建新 `run_id` 并在 `logs/decisions.md` 记录原因。

## 阶段 4 数据审查
**执行角色**：角色 B — GPT-6.2 Sol（`medium`，主审独立单元划分与防泄漏）；角色 C — Claude Sonnet 5.5（`low`，编写只读数据概况统计脚本）。  
**目标**：确认数据可用、按独立分析单元严格划分、零预处理泄漏。
1. 按模态检查数据完整性、类别分布、缺失模态/缺失值与标签质量（影像用 `imaging-data`，生理信号用 `neurokit2`，EHR 用 `pyhealth`，文本/音频/视频检查采样率、时长与对齐）。
2. 按**独立分析单元**（如受试者/患者/说话人/视频/文档/站点/时间截断，**严禁按切片、音频窗口或 patch**）生成 `train/val/test` 名单，放 `04_data_audit/splits/`。
3. 生成 `04_data_audit/preprocessing_manifest.json`（用 `subject_id` / `patient_id` / `id` 标明独立单元），由角色 B 运行：
   ```powershell
   python PIPELINE/skills/imaging-data/scripts/check_preprocessing_leakage.py --manifest PROJ/04_data_audit/preprocessing_manifest.json --strict --out PROJ/04_data_audit/leakage_audit.json
   ```
   退出码必须为 `0`（零跨划分重叠、所有数据拟合类变换严格仅在 `train` 集 fit、评估集无训练增强）。
4. 写 `data_audit.md` 记录概况、划分方式、泄漏脚本结果与预处理方案。

## 阶段 5 基线与方法实现（含上 GPU 前双审计关卡）
**执行角色**：核心算法/自定义损失/核心融合与训练主循环 — 角色 B（GPT-6.2 Astra，`high`）；DataLoader 与常规训练辅助模块 — 角色 C（Claude Sonnet 5.5，`low`）；出阶段独立质检 — 角色 B（GPT-6.2 Astra / Sol，`high`）。  
**目标**：基线与自有方法代码就位，通过 2-Epoch 固定种子冒烟与独立审计，可复现、零暗改。
1. `model-selection` 核查基线、预训练权重许可与预训练数据无测试集污染。
2. **严格角色分工（防暗改隔离）**：
   - **角色 B（GPT-6.2 Astra `high`）**：编写核心数学公式、自定义损失函数、核心聚合/融合模块与训练/评估主循环，锁定冻结配置读取与入口 `assert` 校验。
   - **角色 C（Claude Sonnet 5.5 `low`）**：**仅读取去敏感化的 `coding_agent_prompt.md` 与 `method_spec.md`**，在 `model-scaffold` 上实现 DataLoader、日志/TensorBoard、checkpoint 与 CLI 辅助模块；**严禁修改 `experiment_plan.yaml`、学习率、损失权重、随机种子、划分名单及评估指标逻辑**。
3. 写 `05_code/BASELINES.md` 记录每个基线的来源、配置、种子、状态（`not_run` / `smoke_passed` / `done`）。
4. **【强制上 GPU 前关卡 A】固定种子 2-Epoch 冒烟测试**：用冻结种子在 CPU 或极小开发子集跑完 2 个完整 Epoch，确认入口 `assert` 校验通过、loss 有限、checkpoint 与评估链路跑通，记为 `smoke_passed`（绝不作科学结论）。
5. **【强制上 GPU 前关卡 B】GPT-6.2 逐行 `git diff` 审计 + 三脚本联动**：
   - 角色 B 逐行审计 `git diff` 确认零暗改，审计结论写入 `logs/decisions.md`；
   - 角色 B 依次运行并确认全部通过：
     ```powershell
     python PIPELINE/scripts/check_compute.py --dir PROJ
     python PIPELINE/scripts/check_gate.py --dir PROJ --stage 5
     python PIPELINE/skills/imaging-data/scripts/check_preprocessing_leakage.py --manifest PROJ/04_data_audit/preprocessing_manifest.json --strict
     ```

## 阶段 6 训练
**执行角色**：角色 B — GPT-6.2 Sol（`medium`，复核审计记录与 go/no-go）；角色 C — Claude Sonnet 5.5（`low`，按冻结命令收集日志与回传，禁改超参）。  
**目标**：按冻结计划完成训练，每次运行全程可追溯。
1. 核查阶段 5 双审计关卡已通过，用户明确同意后设置 `training_authorized=true`（Colab 平台严格走 `compute.md` 报预算 → 同意 → 运行 → 回传 → 关机 → `sessions` 零残留协议）。
2. 先跑 go/no-go 证伪实验；未达标停下汇报，不擅自加实验或改方法。
3. `run_log.md` 每次运行一行，记录平台、GPU、时长、计算单元（Colab）、同意记录、状态与结果路径。
4. 若因代码 bug 需改代码，必须重新触发阶段 5 的 `git diff` 审计与 2-Epoch 冒烟。

## 阶段 7 评估与显著性
**执行角色**：角色 B — GPT-6.2 Astra（`high`，审计评估指标与统计口径）；角色 C — Claude Sonnet 5.5（`low`，编写 `analyze-stats` 统计脚本）。  
**目标**：可信的结果表与统计显著性结论。
1. `model-assessment` 在测试集按独立单元计算主要与次要指标，保存到 `07_results/metrics.csv`。
2. `analyze-stats` / `statistical-analysis` 计算 Bootstrap 95% 置信区间、配对显著性检验与多重比较校正，写入 `07_results/stats.md`；不显著如实报告。
3. 测试集仅评估一次；若反向触发方案修改，设 `test_set_used_for_revision=true`。

## 阶段 8 出图
**执行角色**：角色 C — Claude Sonnet 5.5（`low`，编写 `scientific-visualization` / `matplotlib` 绘图脚本）；角色 A — Gemini 4 Neon（`medium`，核对数字一致性）。  
**目标**：每张图可复现、色盲友好、数字与 `07_results` 完全一致。
1. 结果图用 `scientific-visualization` + `matplotlib` / `seaborn`；框架图用 `markdown-mermaid-writing` 起草；附代表性成功与**失败案例**分析。
2. 写 `08_figures/figure_check.md` 核对每张图对应的数据源、脚本与数值一致性。

## 阶段 9 写作
**执行角色**：角色 A — Gemini 4 Neon（`high`，撰稿与 `venue-style-adapt` 风格适配）；角色 B — GPT-6.2 Astra（`high`，核心公式与方法节校核）。  
**目标**：结构清晰、论证扎实、零占位符的完整稿件。
1. 会议用 `ml-paper-writing`，期刊用 `scientific-writing`，模板参考 `venue-templates`。
2. 每个数字溯源至 `07_results`，每条引用溯源至 `refs.bib`，写清局限与检索范围边界。
3. 使用 `venue-style-adapt` 基于 `09_paper/corpus/` 近期论文语料提炼风格规则并润色（绝不改数字、公式、引用），写出 `09_paper/style_adaptation.md`。

## 阶段 10 投稿前检查
**执行角色**：角色 A — Gemini 4 Neon（`high`，官网复核、投稿清单、`verify-refs`）；角色 B — GPT-6.2 Astra（`high`，独立 `self-review`）。  
1. `self-review` 预测审稿意见并修复，写 `10_review/self_review.md`。
2. `verify-refs` 核实全部参考文献，写 `10_review/reference_audit.md`。
3. 重新打开官网复核 `venue_profile.md`，生成 `10_review/submission_checklist.md`（写明官网链接与核对日期）。

## 阶段 11 返修
**执行角色**：角色 A — Gemini 4 Neon（`high`，逐条回复与必要性审查）；获批新增实验按阶段 5–7 分工与双审计关卡执行。  
1. 原文放 `11_revision/reviews/`，`revise` 编号分类并起草逐条回复。
2. 每个新增实验先过 `experiment-necessity-check`；必要则补，不必要则用论证/范围说明回应。
3. 产出 `11_revision/response_to_reviewers.md` 与修改稿。

## 阶段 12 报告与海报
**执行角色**：角色 A — Gemini 4 Neon（`medium`）；角色 C — Claude Sonnet 5.5（`low`，排版/图表代码）。  
1. `presenting-conference-talks` 生成 Beamer / PPTX 与讲稿；海报用 `latex-posters` / `pptx-posters`。
