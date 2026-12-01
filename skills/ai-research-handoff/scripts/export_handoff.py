#!/usr/bin/env python3
"""Initialize, validate, and seal a general-purpose 3-platform handoff bundle (MIT).

Usage:
  python export_handoff.py --project PROJ --run-id run-001 --init
  python export_handoff.py --project PROJ --run-id run-001 --seal
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure") and not _stream.isatty():
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

try:
    import yaml  # type: ignore
except ImportError:
    raise SystemExit("需要 PyYAML：python -m pip install PyYAML")

REQUIRED_FILES = [
    "README.md",
    "research_proposal.md",
    "method_spec.md",
    "data_protocol.md",
    "experiment_plan.yaml",
    "ablation_matrix.csv",
    "implementation_tasks.md",
    "coding_agent_prompt.md",
    "results_template.csv",
]

CODING_PROMPT_TEMPLATE = """# Coding Agent Prompt（去敏感化纯 PyTorch 工程规格书）

> run_id: `{run_id}` | 角色：角色 C（Claude Sonnet 5.5 低思考工程施工队）
> 状态：`design_only_not_executable`（本文件为工程接口规格，不构成训练授权）

## 1. 读取范围与角色边界
- 仅读取本文件与同目录 `method_spec.md`（以及明确引用的 `data_protocol.md` 接口定义）。
- **允许实现**：PyTorch `Dataset` / `DataLoader`、CLI 参数解析、TensorBoard/日志记录、checkpoint 存取辅助模块、统计与 `matplotlib` 出图脚本。
- **只读外部接口**：核心数学公式、自定义损失函数、核心聚合模块与训练/评估主循环由角色 B（GPT-6.2 Astra `high`）实现，严禁改写其逻辑。

## 2. 防暗改绝对禁区
1. 绝对禁止修改 `experiment_plan.yaml` 中的任何字段；
2. 绝对禁止修改学习率（`lr`）、优化器调度、损失权重或随机种子（`seed`）；
3. 绝对禁止修改 `04_data_audit/splits/` 中的独立单元划分名单，或在 `val`/`test` 启用训练增强；
4. 绝对禁止修改评估指标计算与聚合口径；
5. 遇维度不匹配或报错立即停下上报，严禁私自调参绕过。

## 3. 纯 PyTorch 张量输入输出规格（请按 method_spec.md 填写具体 shape/dtype）
- Input tensors: `[B, ...]` (`float32`), mask/metadata tensors as specified in `method_spec.md`.
- Output tensors: logits/predictions `[B, ...]` (`float32`), loss scalar (`float32`, finite).
- 独立划分单元：按 `data_protocol.md` 声明的独立分析单元加载，严禁切片/片段跨划分。

## 4. 训练入口强制启动 `assert` 校验与 2-Epoch 冒烟模式
训练入口（如 `train.py`）必须在启动最前端加载冻结配置并执行以下校验，并支持 `--smoke-2epoch` 固定种子 2-Epoch 冒烟模式：

```python
import math, random, numpy as np, torch

def assert_frozen_startup(cfg: dict, frozen_exp: dict) -> None:
    assert cfg["experiment_id"] == frozen_exp["experiment_id"], "experiment_id mismatch"
    assert math.isclose(
        float(cfg["lr"]), float(frozen_exp["config"]["lr"]), rel_tol=0.0, abs_tol=1e-12
    ), f"Learning rate tampered: {{cfg['lr']}} != {{frozen_exp['config']['lr']}}"
    assert int(cfg["seed"]) in [int(s) for s in frozen_exp["seeds"]], (
        f"Seed {{cfg['seed']}} not in frozen seeds {{frozen_exp['seeds']}}"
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

## 5. 状态纪律
- 拟运行命令均标注 `command_template`；代码生成未运行标 `generated_not_executed`；
- 固定种子 2-Epoch 冒烟通过后标 `smoke_passed`（绝不作科学结论）；
- 真实实验结果保持 `not_run`，直至通过角色 B `git diff` + 三脚本审计且用户明确授权。
"""

DEFAULT_PLAN = {
    "schema_version": "1.0.0",
    "run_id": "",
    "execution_authorized_by_export": False,
    "necessity_check_file": "03_plan/necessity_check.md",
    "independent_unit": "subject",
    "experiments": [
        {
            "experiment_id": "E1-baseline",
            "purpose": "Strong fair baseline on frozen split",
            "claim_ids": ["C1"],
            "partition": "val",
            "seeds": [42, 43, 44],
            "config": {"lr": 1e-4, "loss_weights": {"main": 1.0}},
            "primary_endpoint": {"name": "primary_metric", "unit": "score", "direction": "higher_is_better"},
            "go_no_go": "Must beat naive baseline on dev split before full sweep",
            "status": "not_run",
        }
    ],
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results_csv(plan: dict) -> str:
    fields = [
        "experiment_id", "seed", "partition", "status", "metric",
        "value", "ci_low", "ci_high", "n_independent", "unit",
        "config_sha256", "code_commit", "split_hash",
    ]
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fields)
    writer.writeheader()
    for exp in plan.get("experiments", []):
        ep = exp.get("primary_endpoint") or {}
        for seed in exp.get("seeds") or []:
            writer.writerow({
                "experiment_id": exp["experiment_id"],
                "seed": seed,
                "partition": exp.get("partition", "val"),
                "status": "not_run",
                "metric": ep.get("name", ""),
                "value": "",
                "ci_low": "",
                "ci_high": "",
                "n_independent": "",
                "unit": ep.get("unit", ""),
                "config_sha256": "",
                "code_commit": "",
                "split_hash": "",
            })
    return buf.getvalue()


def init_bundle(proj: Path, run_id: str) -> Path:
    out = proj / "03_plan" / "handoff" / run_id
    if (out / "manifest.json").exists():
        raise SystemExit(f"交接包已封存：{out}。如需修改请创建新 run_id，禁止覆盖已封存版本。")
    out.mkdir(parents=True, exist_ok=True)

    plan = dict(DEFAULT_PLAN)
    plan["run_id"] = run_id

    files = {
        "README.md": (
            f"# Implementation Handoff ({run_id})\n\n"
            f"- 导出时间：{dt.datetime.now().isoformat(timespec='seconds')}\n"
            f"- 执行授权：`execution_authorized_by_export = false`（仅经角色 B 审计且用户显式授权后方可上 GPU 训练）\n"
            f"- 角色 A（Gemini 4 Neon）导出；角色 B（GPT-6.2 Astra/Sol）负责核心算法与审计；角色 C（Claude Sonnet 5.5 低思考）仅读去敏 `coding_agent_prompt.md` 与 `method_spec.md`。\n"
        ),
        "research_proposal.md": f"# Research Proposal ({run_id})\n\n## 核心主张（1–3 条）\n- C1: \n\n## 可证伪假设与失败条件\n- \n\n## 最接近已有工作与差异\n- \n",
        "method_spec.md": f"# Method Specification ({run_id})\n\n## 数学公式与符号表（角色 B 实现核心区）\n- \n\n## 模块张量接口（shape / dtype / device）\n- \n\n## 自定义损失函数与梯度流\n- \n\n## 单元测试验收项\n- \n",
        "data_protocol.md": f"# Data Protocol ({run_id})\n\n## 数据集与真实获取状态\n- \n\n## 独立分析单元与划分方案\n- 独立单元（如 subject/patient/speaker/video/site/timestamp）：\n\n## 预处理 fit 范围与防泄漏清单\n- 所有数据拟合类预处理严格仅在 `train` 集 fit，并通过 `check_preprocessing_leakage.py --strict`。\n",
        "experiment_plan.yaml": yaml.safe_dump(plan, allow_unicode=True, sort_keys=False),
        "ablation_matrix.csv": "experiment_id,variant,control,claim_id,expected_if_true,falsification,compute_budget\nE1-baseline,baseline,none,C1,Establish fair benchmark,Fails sanity check,TBD\n",
        "implementation_tasks.md": f"# Implementation Tasks ({run_id})\n\n## 角色 B（GPT-6.2 Astra `high`）\n- [ ] 实现核心数学公式、自定义损失函数与训练/评估主循环\n- [ ] 锁定冻结配置 `assert` 校验接口\n\n## 角色 C（Claude Sonnet 5.5 `low`）\n- [ ] 仅依据去敏 `coding_agent_prompt.md` 与 `method_spec.md` 实现 DataLoader、日志与 CLI 辅助模块\n\n## 上 GPU 前硬门禁（角色 B）\n- [ ] 固定种子 2-Epoch 冒烟测试通过（`smoke_passed`）\n- [ ] 逐行 `git diff` 审计零暗改 + 三脚本联动全绿\n",
        "coding_agent_prompt.md": CODING_PROMPT_TEMPLATE.format(run_id=run_id),
        "results_template.csv": build_results_csv(plan),
    }

    created = []
    for name, content in files.items():
        p = out / name
        if not p.exists():
            p.write_text(content, encoding="utf-8")
            created.append(name)
    print(f"已初始化交接包：{out}（新建 {len(created)} 个文件）")
    print("请填完规格并通过 experiment-necessity-check 后运行 --seal 封存。")
    return out


def seal_bundle(proj: Path, run_id: str) -> Path:
    out = proj / "03_plan" / "handoff" / run_id
    if not out.is_dir():
        raise SystemExit(f"交接包目录不存在：{out}（请先运行 --init）")

    nec = proj / "03_plan" / "necessity_check.md"
    if not nec.is_file() or nec.stat().st_size == 0:
        raise SystemExit("拒绝封存：缺少 03_plan/necessity_check.md。进入编码前必须先通过 experiment-necessity-check！")

    missing = [f for f in REQUIRED_FILES if not (out / f).is_file() or (out / f).stat().st_size == 0]
    if missing:
        raise SystemExit(f"拒绝封存：交接包缺少或为空的文件：{', '.join(missing)}")

    plan = yaml.safe_load((out / "experiment_plan.yaml").read_text(encoding="utf-8")) or {}
    if plan.get("execution_authorized_by_export") is not False:
        raise SystemExit("拒绝封存：experiment_plan.yaml 中 execution_authorized_by_export 必须为 false。")
    exps = plan.get("experiments") or []
    if not exps:
        raise SystemExit("拒绝封存：experiment_plan.yaml 中 experiments 不能为空。")

    for exp in exps:
        eid = exp.get("experiment_id", "(unknown)")
        if not exp.get("claim_ids"):
            raise SystemExit(f"拒绝封存：实验 {eid} 未绑定任何 claim_ids（反冗余门禁拦截）。")
        cfg = exp.get("config") or {}
        if "lr" not in cfg:
            raise SystemExit(f"拒绝封存：实验 {eid} 缺少 config.lr（无法执行入口 assert 校验）。")
        if not exp.get("seeds"):
            raise SystemExit(f"拒绝封存：实验 {eid} 缺少 seeds。")

    # Refresh results_template.csv from frozen plan so every experiment/seed starts as not_run
    (out / "results_template.csv").write_text(build_results_csv(plan), encoding="utf-8")

    manifest = {
        "schema_version": "1.0.0",
        "run_id": run_id,
        "sealed_at": dt.datetime.now().isoformat(timespec="seconds"),
        "necessity_check_sha256": sha256_file(nec),
        "files": {name: sha256_file(out / name) for name in sorted(REQUIRED_FILES)},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"交接包已校验并封存：{out / 'manifest.json'}（共 {len(exps)} 组实验，全部绑定 Claim）")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="通用 AI 科研交接包初始化与封存工具（MIT）")
    ap.add_argument("--project", required=True, help="论文项目文件夹（PROJ）")
    ap.add_argument("--run-id", required=True, help="交接包版本 ID，如 run-001")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--init", action="store_true", help="初始化交接包骨架文件")
    mode.add_argument("--seal", action="store_true", help="校验 necessity_check、Claim 绑定并封存 SHA-256 清单")
    args = ap.parse_args()

    proj = Path(args.project).expanduser().resolve()
    if args.init:
        init_bundle(proj, args.run_id)
    else:
        seal_bundle(proj, args.run_id)


if __name__ == "__main__":
    main()
