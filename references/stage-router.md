# 阶段路由表（全 AI 领域通用版）

路径都相对 `PIPELINE/skills/`。"主用"每次必读；"按需"在条件满足时读。多模型分工与防暗改红线详见项目根目录的 `AGENTS.md`（`CLAUDE.md`、`GEMINI.md` 仅是入口存根）。

| 阶段 | 推荐执行角色与模型 | 思考等级（Reasoning Effort） | 主用 | 按需 |
|---|---|---|---|---|
| 0 启动 | 角色 A：Gemini 4 Neon（角色 B 协同运行 `check_compute.py`） | `medium` | 脚本 `init_project.py`；`check_compute.py` + `compute.md` 选算力平台；按 `venue-adaptation.md` 建 `venue_profile.md`（**官网复核**） | `scientific-critical-thinking`（帮用户澄清研究目标） |
| 1 选题 | 角色 A：Gemini 4 Neon | `high` | `brainstorming-research-ideas`、`creative-thinking-for-research`、`hypothesis-generation` → `ai-research-handoff`（多视角筛选与排序） | `scientific-brainstorming`、`scientific-critical-thinking` |
| 2 相关工作 | 角色 A：Gemini 4 Neon | `medium` | `paper-lookup`、`citation-management` | `literature-review`（系统梳理）、`verify-refs`（核实已有文献表）、`markitdown`（读 PDF）、`pyzotero`（用户用 Zotero 时） |
| 3 实验方案 | 角色 A：Gemini 4 Neon（主控方案 + 强制必要性审查 + 导出 `03_plan/handoff/<run_id>/`）；角色 B：GPT-6.2 Astra（复核核心公式与损失） | `high` | `experiment-necessity-check`（**编码前硬门禁**）、`ai-research-handoff`（`export_handoff.py --init/--seal`） | `model-selection`（定基线）、`analyze-stats`（预先定统计方法） |
| 4 数据审查 | 角色 B：GPT-6.2 Sol（主审独立单元划分与泄漏，运行 `check_preprocessing_leakage.py --strict`）；角色 C：Claude Sonnet 5.5（数据统计/划分辅助脚本） | B: `medium` / C: `low` | `imaging-data`（其 `check_preprocessing_leakage.py --strict` 通用支持 `subject_id` / `patient_id` / `id`） | 医学影像：`pydicom`、`simpleitk-image-registration`、`imaging-data-commons`；病理：`histolab` / `pathml`；EHR：`pyhealth`；生理信号/EEG：`neurokit2` |
| 5 基线与方法 | 核心公式/自定义损失/核心融合与训练主循环：角色 B（GPT-6.2 Astra）；DataLoader/常规辅助模块：角色 C（Claude Sonnet 5.5，仅读去敏 `coding_agent_prompt.md` + `method_spec.md`）；**出阶段强制审计**：角色 B（GPT-6.2 Astra / Sol） | B(核心/审计): `high` / C: `low` | `model-selection`、`model-scaffold`；**上 GPU 前硬门禁**：固定种子 2-Epoch 冒烟测试 + GPT `git diff` 逐行审计 + 三脚本联动（`check_compute.py` / `check_gate.py` / `check_preprocessing_leakage.py --strict`） | Colab 冒烟用 `colab-operator`（CPU）；NLP/多模态/大模型：`transformers`、`peft`、`clip`；视觉/分割：`segment-anything`、`nnunet-segmentation`；框架：`pytorch-lightning`；传统/表格：`scikit-learn`；时序/EEG：`aeon` |
| 6 训练 | 角色 B：GPT-6.2 Sol（复核审计通过记录、`training_authorized=true` 与 go/no-go）；角色 C：Claude Sonnet 5.5（按冻结命令执行日志采集与回传，严禁改超参/种子） | B: `medium` / C: `low` | `ml-training-recipes`、`tensorboard`；Colab 平台加 `colab-operator`（按 `compute.md` 运行协议） | `pytorch-lightning`、`peft` |
| 7 评估与显著性 | 角色 B：GPT-6.2 Astra（审计评估指标与统计检验逻辑）；角色 C：Claude Sonnet 5.5（编写 `analyze-stats` 统计脚本） | B: `high` / C: `low` | `model-assessment`、`analyze-stats` | `statistical-analysis`（配对检验、多模型比较）、`shap`（特征/模态归因）；Colab 平台用 `colab-operator` |
| 8 出图 | 角色 C：Claude Sonnet 5.5（`scientific-visualization` / `matplotlib` 出图脚本）；角色 A：Gemini 4 Neon（核对图中数字与 `07_results` 一致性） | C: `low` / A: `medium` | `scientific-visualization`、`matplotlib` | `markdown-mermaid-writing`（方法框架图）、`seaborn` |
| 9 写作 | 角色 A：Gemini 4 Neon（全文撰写 + `venue-style-adapt` 风格适配）；角色 B：GPT-6.2 Astra（数学公式与方法节校核） | `high` | 会议：`ml-paper-writing`；期刊：`scientific-writing`；然后 `venue-style-adapt`（目标 venue 近期论文语料风格适配） | `venue-templates`、`citation-management` |
| 10 投稿前 | 角色 A：Gemini 4 Neon（**官网复核** `venue_profile.md`、投稿清单、`verify-refs`）；角色 B：GPT-6.2 Astra（独立 `self-review` 质检） | `high` | **官网复核** `venue_profile.md` → `self-review`、`verify-refs`、由 profile 生成投稿清单 | `peer-review`（第二视角） |
| 11 返修 | 角色 A：Gemini 4 Neon（逐条回复 + 强制 `experiment-necessity-check` 拦截非必要实验）；经批准的新增实验按阶段 5–7 模型分工执行 | `high` | `revise`、`experiment-necessity-check` | `ai-research-handoff`（新版本修订）、`analyze-stats`、`model-assessment` |
| 12 报告与海报 | 角色 A：Gemini 4 Neon（结构与讲稿）；角色 C：Claude Sonnet 5.5（排版/图表代码辅助） | A: `medium` / C: `low` | `presenting-conference-talks` | `latex-posters`、`pptx-posters`、`scientific-slides` |

## 按 AI 领域挑基线与主指标（阶段 3、5、7 参考）
| AI 领域 / 任务 | 强基线起点 | 典型主要指标与统计 |
|---|---|---|
| **多模态与情感/心理计算（如抑郁症）** | 单模态最强编码器 + 经典融合基线（MulT / Cross-Attention / LoRA `transformers` + `peft`） | Macro-F1 / AUROC / MAE / RMSE，受试者级划分，Bootstrap 95% CI + 配对显著性 |
| **NLP / LLM / 推理** | 同规模开源强基线（`transformers` + `peft`）、Zero/Few-shot 与 SFT 对照 | 准确率 / EM / F1 / Pass@k / 校准度，配对 Bootstrap 或 McNemar 检验 |
| **计算机视觉 / 视觉-语言** | 预训练 ViT / ConvNeXt / CLIP / SAM（`transformers`、`clip`、`segment-anything`） | Top-1 / mAP / mIoU / 检索 Recall@K，同算力与数据预算对比 |
| **时间序列 / EEG / 生理信号** | `aeon` / `neurokit2` 强时序基线 + 轻量 Transformer/TCN | 受试者/时间截断划分下的 Macro-F1 / AUROC / MSE + 95% CI |
| **医学影像分割 / 分类** | nnU-Net（`nnunet-segmentation`）或预训练骨干（`model-scaffold`） | Dice + HD95 或 AUROC + AUPRC + DeLong 检验（患者级） |
| **表格 / EHR / 传统机器学习** | XGBoost / LightGBM / CatBoost（`scikit-learn`、`pyhealth`） | AUROC / AUPRC / Brier Score / RMSE + `shap` 可解释性 |

## 全部 53 个全开源合规子 skill 索引（MIT / Apache-2.0 / CC BY 4.0）
- 选题与交接：`ai-research-handoff`、`brainstorming-research-ideas`、`creative-thinking-for-research`、`scientific-brainstorming`、`hypothesis-generation`、`scientific-critical-thinking`
- 文献：`paper-lookup`、`literature-review`、`citation-management`、`verify-refs`、`markitdown`、`pyzotero`
- 实验与统计：`experiment-necessity-check`、`analyze-stats`、`statistical-analysis`
- 数据与领域专包：`imaging-data`（含通用防泄漏脚本）、`pydicom`、`simpleitk-image-registration`、`imaging-data-commons`、`histolab`、`pathml`、`pyhealth`、`neurokit2`
- 算力：`colab-operator`
- 模型与训练：`model-selection`、`model-scaffold`、`nnunet-segmentation`、`pytorch-lightning`、`transformers`、`segment-anything`、`clip`、`peft`、`ml-training-recipes`、`tensorboard`、`model-assessment`、`scikit-learn`、`aeon`、`shap`
- 出图：`scientific-visualization`、`markdown-mermaid-writing`、`matplotlib`、`seaborn`
- 写作与审稿：`ml-paper-writing`、`scientific-writing`、`venue-style-adapt`、`self-review`、`revise`、`peer-review`
- 模板与展示：`venue-templates`、`presenting-conference-talks`、`latex-posters`、`pptx-posters`、`scientific-slides`
