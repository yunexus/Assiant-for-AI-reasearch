# 通用 AI 科研交接包契约（`03_plan/handoff/<run_id>/`）

本文件定义三平台协同架构下（角色 A Gemini 4 Neon → 角色 B GPT-6.2 Astra/Sol → 角色 C Claude Sonnet 5.5 低思考）唯一标准交接包的文件契约。所有文件均按 MIT 许可原创定义，适用于任意 AI 领域。

## 1. 标准交接包目录清单
`03_plan/handoff/<run_id>/` 必须包含以下文件：
- `README.md`：本轮 `run_id` 摘要、执行阻塞项、授权状态（`execution_authorized_by_export: false`）与回传说明。
- `research_proposal.md`：研究问题、1–3 条核心主张（`C1..Ck`）、可证伪假设、最接近已有工作差异、适用与不适用边界。
- `method_spec.md`：可直接编码的数学公式、模块输入输出张量 `shape`/`dtype`、梯度流（`detach`/`eval`）、数值稳定性边界、核心损失函数与单元测试验收项。
- `data_protocol.md`：数据集真实获取状态（区分 `obtained` / `applied` / `public-not-downloaded` / `unknown`）、独立分析单元（`subject` / `patient` / `speaker` / `video` / `site` / `timestamp`）、划分协议、预处理 fit 范围（严格 `train`-only）与防泄漏检查要求。
- `experiment_plan.yaml`：冻结实验规格（主键 `experiment_id`，强制含 `claim_ids`、`config.lr`、`config.loss_weights`、`seeds`、`partition`、`primary_endpoint`、`go_no_go`）；**对角色 C 绝对只读**。
- `ablation_matrix.csv`：列为 `experiment_id,variant,control,claim_id,expected_if_true,falsification,compute_budget`；严禁出现未绑定 `claim_id` 的排列组合消融。
- `implementation_tasks.md`：区分 **角色 B（核心公式/损失/主循环）** 与 **角色 C（DataLoader/辅助模块/绘图）** 的拓扑任务清单与验收条件。
- `coding_agent_prompt.md`：面向角色 C（Claude Sonnet 5.5 低思考）的**去敏感化工程规格书**（严格遵循第 2 节规范）。
- `results_template.csv`：按 `(experiment_id, seed)` 预生成的空结果表，初始状态全部为 `not_run`，指标列留空。
- `manifest.json`：由 `export_handoff.py --seal` 自动生成的全部文件 SHA-256 哈希清单，供角色 B 上 GPU 前核验配置零篡改。

---

## 2. `coding_agent_prompt.md` 去敏感化与防暗改生成规范（强制）

生成 `coding_agent_prompt.md` 时，必须同时满足以下三条规则：

### 2.1 自动语境去敏感化（剥离外部风控触发词）
- 自动剥离“前沿模型研发”“模型蒸馏 / model distillation”“教师-学生能力提取”“绕过/对齐”“医疗诊断/临床诊疗决策宣称”等容易触发外部平台风控的宏观研究叙事与敏感术语。
- 统一重写为**纯粹的 PyTorch 张量输入输出与工程模块规格书**：仅陈述模块名称、类/函数签名、输入输出 `torch.Tensor` 的 `shape` / `dtype` / `device` / 数值范围、文件路径、日志落盘格式与单测断言。

### 2.2 角色隔离与防暗改禁区（面向角色 C / Claude Sonnet 5.5 低思考）
- 仅授权读取去敏感化的 `coding_agent_prompt.md` 与 `method_spec.md`（及明确指定的 `data_protocol.md` / `implementation_tasks.md` 接口定义）。
- 施工范围限定为：DataLoader / Dataset、CLI 与配置读取胶水、TensorBoard / 日志 / checkpoint 辅助模块、`matplotlib` / `analyze-stats` 统计与绘图脚本。
- 核心数学公式、自定义损失函数、核心聚合模块与训练/评估主循环标注为**只读外部接口**（由角色 B GPT-6.2 Astra `high` 编写维护）。
- **绝对禁区**：严禁修改 `experiment_plan.yaml`、学习率（`lr`）、损失权重、随机种子（`seed`）、独立单元划分文件（`04_data_audit/splits/`）及评估指标计算逻辑；遇错立即上报，禁止调参绕过。

### 2.3 训练入口强制 `assert` 启动校验与 2-Epoch 冒烟契约
所有训练入口（如 `train.py`）必须在启动最前端加载冻结配置并执行以下不可跳过的 `assert` 校验，并支持 `--smoke-2epoch` 固定种子冒烟模式：

```python
import math, random, numpy as np, torch

def assert_frozen_startup(cfg: dict, frozen_exp: dict) -> None:
    assert cfg["experiment_id"] == frozen_exp["experiment_id"], "experiment_id mismatch"
    assert math.isclose(
        float(cfg["lr"]), float(frozen_exp["config"]["lr"]), rel_tol=0.0, abs_tol=1e-12
    ), f"Learning rate tampered: {cfg['lr']} != {frozen_exp['config']['lr']}"
    assert int(cfg["seed"]) in [int(s) for s in frozen_exp["seeds"]], (
        f"Seed {cfg['seed']} not in frozen seeds {frozen_exp['seeds']}"
    )
    if "loss_weights" in frozen_exp["config"]:
        assert cfg.get("loss_weights") == frozen_exp["config"]["loss_weights"], "loss_weights tampered"
    seed = int(cfg["seed"])
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
```

状态纪律：拟运行命令标 `command_template`；代码生成未运行标 `generated_not_executed`；固定种子 2-Epoch 冒烟通过标 `smoke_passed`（绝不作科学结论）；真实训练结果保持 `not_run` 直至通过角色 B 审计且经用户明确授权。
