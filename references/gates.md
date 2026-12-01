# 门槛说明（全 AI 领域通用版）

机器门槛定义在 `templates/gates.json`，由 `scripts/check_gate.py` 检查。**机器只检查文件是否存在、关键词是否齐全，不能证明内容正确。**下表"人工确认"一列需要在汇报中逐项说明，由用户确认后再 `--advance`。

| 阶段 | 机器检查 | 人工确认（汇报时必须说明） |
|---|---|---|
| 0 启动 | `research.yaml` 关键字段已填（允许 unknown；`compute.platform` 允许 undecided）；`venue_profile.md` 有官网链接、核对日期、无占位符 | 数据获取状态真实；独立分析单元清晰；profile 各条来自官网 |
| 1 选题 | `selected_idea.md` 含假设、可证伪条件、最接近工作 | 新颖性检索范围；算力与数据是否够做完 |
| 2 相关工作 | `refs.bib` 非空；`reference_audit.md` 存在 | 每条均已核实；arXiv 预印本已标明；最新竞争工作已覆盖 |
| 3 实验方案 | `experiment_plan.md` 含基线 / 消融 / 指标 / go-no-go；`necessity_check.md` 存在 | 基线够强够新；无未绑定 Claim 的冗余实验；交接包 `03_plan/handoff/<run_id>/` 已封存 |
| 4 数据审查 | `data_audit.md` 提到独立分析单元（患者/受试者/说话人/视频/站点/时间）、划分、泄漏；`splits/` 有文件 | 确实按独立分析单元划分；`check_preprocessing_leakage.py --strict` 退出码为 0；测试集隔离 |
| 5 基线与方法 | `05_code` 有内容；`BASELINES.md` 记录种子 | 固定种子 2-Epoch 冒烟通过（含 `assert` 校验）；GPT 逐行 `git diff` 审计零暗改；预训练数据无测试集污染 |
| 6 训练 | `training_authorized=true`；`run_log.md` 与运行日志存在；Colab / 混合平台时 run_log 写明 GPU、计算单元、已关机 | 按冻结计划训练；go/no-go 结果；Colab 无残留会话、未超预算 |
| 7 评估 | `metrics.csv`、`stats.md` 含置信区间与显著性 | 数字来自真实运行；测试集只用一次 |
| 8 出图 | 有图文件；`figure_check.md` 存在 | 图中数字与结果表一致 |
| 9 写作 | 有稿件；无占位符；`style_adaptation.md` 存在 | 数字、引用都可追溯；局限写清；篇幅与必填声明符合 profile |
| 10 投稿前 | `self_review.md`、`reference_audit.md`、`submission_checklist.md`（含官网链接与核对日期） | 投稿前**重新**核对了官网；大修问题已处理 |
| 11 返修 | `response_to_reviewers.md`；无占位符 | 每条意见都有回应；新增实验过了必要性检查 |
| 12 报告 | 无 | — |

## 跳过与切换
- 用户已有某阶段成果：说明跳过的门槛和风险，用户同意后用 `--skip --reason`。
- 用户要求先做后面的阶段：用 `--goto N --reason`，中间阶段保持未通过，相关内容标为待补。
- 所有跳过和切换都记入 `state.json` 的 history 和 `logs/decisions.md`。

## 标记（state.json → flags）
| 标记 | 含义 | 何时设置 |
|---|---|---|
| `training_authorized` | 允许正式训练 | 通过阶段 5 双审计且用户在对话中明确同意后 |
| `data_download_authorized` | 允许下载数据 | 用户明确同意，且确认有访问权限后 |
| `test_set_used_for_revision` | 测试集结果影响了方案修改 | 一旦发生就设为 true，论文中如实说明 |
