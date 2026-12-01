# 论文项目多模型协同入口（唯一来源：AGENTS.md；CLAUDE.md / GEMINI.md 为入口存根）

本项目由全 AI 领域通用工具箱 `AI-journal-pipeline` 创建。所有平台的 Agent（Gemini 4 Neon / GPT-6.2 Astra & Sol / Claude Sonnet 5.5）打开本项目时，**必须先读取并严格遵循以下规则文件**。

> **路径约定**：下文 `<PIPELINE>` = 工具箱 `AI-journal-pipeline` 的本机位置，写在本项目根目录的 `.pipeline_root` 文件里（先读它；也可用环境变量 `AI_PAPER_PIPELINE` 覆盖）。若文件失效（换了机器/挪了位置），运行 `python <工具箱>/scripts/init_project.py --dir . --relink`。

1. **主流程与不可越过底线**：`<PIPELINE>/SKILL.md`
2. **三平台 \$20 订阅多模型调度与防暗改宪章**：`<PIPELINE>/AGENTS.md`（`CLAUDE.md`、`GEMINI.md` 仅为指向本文件的入口存根，不再要求三份一致）
3. **阶段路由、工作流与门禁**：
   - `<PIPELINE>/references/stage-router.md`
   - `<PIPELINE>/references/workflow.md`
   - `<PIPELINE>/references/gates.md`
   - `<PIPELINE>/references/compute.md`

## 角色自检速查
- **角色 A（Gemini 4 Neon）**：阶段 0–3、8（复核）、9–12；编码前强制运行 `experiment-necessity-check`，冻结后调用 `skills/ai-research-handoff/scripts/export_handoff.py` 封存交接包至 `03_plan/handoff/<run_id>/`。
- **角色 B（GPT-6.2 Astra / Sol）**：阶段 4 独立单元划分与防泄漏检查（`check_preprocessing_leakage.py --strict`）、阶段 5 核心公式/自定义损失/核心融合与训练主循环（Astra `high`）；**上 GPU 前强制完成固定种子 2-Epoch 冒烟验收 + 逐行 `git diff` 审计 + `check_compute.py` / `check_gate.py` / `check_preprocessing_leakage.py --strict` 三脚本联动**。
- **角色 C（Claude Sonnet 5.5 低思考 `low`）**：仅读取去敏感化的 `coding_agent_prompt.md` 与 `method_spec.md`，实现 DataLoader、日志/辅助脚本与统计出图脚本；**绝对禁止修改 `experiment_plan.yaml`、学习率、损失权重、随机种子、划分名单与评估指标逻辑**。

> 若本机使用 Colab Pro 且配置了代理包装脚本（例如同级目录 `colab-runner/colab.cmd` 或 `colab.sh`），请优先通过包装脚本调用 Colab CLI，长训练加 `--timeout 0`，跑完必须回传并 `stop` 关机且用 `sessions` 确认零残留。


## 机器防暗改（必做）
- 阶段 3 封存交接包后：`python <PIPELINE>/scripts/freeze_check.py --dir . --seal`。
- 角色 C 每次施工后、角色 B 审计前、上 GPU 前：`python <PIPELINE>/scripts/freeze_check.py --dir . --verify`，退出码非 0 即视为暗改，立即停止并上报。
- 合法修改冻结内容须由用户同意后 `--reseal --reason "..."`，并记入 `logs/decisions.md`。
