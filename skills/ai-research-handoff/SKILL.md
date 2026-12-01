---
name: ai-research-handoff
description: General-purpose AI research ideation synthesis, domain-configurable venue screening, falsifiable experiment packaging, and standardized 3-platform handoff exporter (MIT). Works across CV, NLP/LLM, Multimodal/Affective/Speech, Time-Series/EEG, Medical AI, Tabular/Graph, and RL.
license: MIT
---

# AI Research Handoff（全 AI 领域通用选题深化与三平台交接引擎）

> 本 skill 为 MIT 开源原创模块，替代仅限医学影像的狭义流程，适用于**任意 AI 研究方向**（视觉、大模型/NLP、多模态与情感计算、语音、时序/脑电、医疗 AI、图与表格、强化学习等），并与 `experiment-necessity-check` 及三平台防暗改调度规则深度绑定。

## 适用阶段
- **阶段 1（选题深化与多视角审查）**：配合 `brainstorming-research-ideas`、`hypothesis-generation`、`scientific-critical-thinking`，对 3–8 个候选点子执行**可证伪性、机制差异、数据可行性、算力可行性**四维硬门槛筛选与相对排序。
- **阶段 3（冻结方案与导出交接包）**：在 `experiment-necessity-check` 砍掉无用实验之后，运行 `scripts/export_handoff.py` 生成并封存标准化交接包 `03_plan/handoff/<run_id>/`。
- **阶段 11（基于真实结果修订假设）**：保留原假设与阴性结果，创建新版本（`v2`），绝不覆盖或篡改已封存的旧版 `handoff/<run_id>/`。

## 按领域可自由配置的文献范围（替代死板白名单）
不再写死狭义医学影像期刊白名单，而是按项目 `research.yaml` 中的 `domain` 与 `target_venues` 组合启用以下主流学术范围（所有引用仍必须经 `citation-management` / `verify-refs` 核实真实存在）：
- `general_ml`：NeurIPS、ICML、ICLR、AAAI、IJCAI、JMLR、TPAMI
- `nlp_llm`：ACL、EMNLP、NAACL、COLING、TACL、CL
- `cv_multimodal`：CVPR、ICCV、ECCV、ACM MM、TPAMI、IJCV、TIP、TMM
- `speech_affective`：Interspeech、ICASSP、ACM MM、IEEE TAFFC、IEEE TASLP、JBHI（含多模态抑郁症、情感计算等）
- `medical_ai`：MICCAI、MIDL、IEEE TMI、MedIA、IEEE JBHI、TBME、Nature Medicine / npj Digital Medicine
- `time_series_bio`：NeurIPS/ICLR/KDD 时序方向、IEEE TBME、IEEE TNSRE、JBHI（EEG/ECG/工业与生理信号）
- `preprints`（arXiv）：允许用于阶段 2 覆盖最新竞争工作与防撞车，必须在 `reference_audit.md` 中明确标注为 `preprint`（不冒充已 peer-reviewed 正式论文）。

## 不可越过的硬门槛
1. **Claim 绑定**：每个保留实验必须绑定至少 1 个明确的 `claim_id`，且在 `03_plan/necessity_check.md` 中裁决为 `Run`。
2. **独立分析单元防泄漏**：必须显式声明独立划分单元（如 `subject` / `patient` / `speaker` / `video` / `site` / `timestamp`），禁止同一单元跨 `train/val/test`。
3. **不编造、不偷跑**：导出交接包绝不代表已授权训练；所有未运行实验在 `results_template.csv` 中一律保持 `not_run` 且数值留空。
4. **去敏感化与防暗改**：导出的 `coding_agent_prompt.md` 必须符合 [handoff-templates.md](assets/handoff-templates.md)，转化为纯粹的 PyTorch 张量输入输出规格书，并内嵌学习率/随机种子/损失权重 `assert` 启动校验。

## 导出脚本用法
```powershell
# 1. 初始化一个新交接包骨架并写入标准模板 + manifest.json
python PIPELINE/skills/ai-research-handoff/scripts/export_handoff.py --project PROJ --run-id run-001 --init

# 2. 填完实验与方法规格后，校验 Claim 绑定 + 必要性审查并封存 SHA-256 校验和
python PIPELINE/skills/ai-research-handoff/scripts/export_handoff.py --project PROJ --run-id run-001 --seal
```
