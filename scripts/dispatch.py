#!/usr/bin/env python3
"""Cross-CLI dispatcher: run the stage's role sequence through each platform's CLI (MIT).

Handoff is file-based. For every step this script writes a task file under
PROJ/logs/dispatch/, then either
  * --mode cli     (default) calls the role's CLI headlessly and streams its output live, or
  * --mode manual  only prints a one-line prompt for you to paste into that platform's own
                   interactive session (no scripted access at all -> no terms-of-service question).
Deterministic code, not an LLM, does the routing, so any orchestrator (a human, or Gemini
through its shell tool) gets identical behaviour.

Hard limits (by design):
  * default is DRY-RUN; pass --run to act
  * never advances a stage and never sets training_authorized (the user does that)
  * refuses stage >= 6 unless state.flags.training_authorized is true
  * role C steps are followed by `freeze_check.py --verify`; a failure aborts the sequence
  * every step is appended to logs/dispatch/timeline.md

  python scripts/dispatch.py --dir PROJ --doctor              # are the three CLIs installed?
  python scripts/dispatch.py --dir PROJ                       # dry-run plan for current stage
  python scripts/dispatch.py --dir PROJ --run                 # run all steps of the stage
  python scripts/dispatch.py --dir PROJ --run --mode manual   # just prepare task files + paste lines
  python scripts/dispatch.py --dir PROJ --role B --task "审计 git diff" --run --show-prompt
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PIPELINE_ROOT, load_state, load_yaml, project_dir  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def find_roles_file(proj: Path) -> Path:
    for c in (proj / "roles.yaml", PIPELINE_ROOT / "roles.yaml", PIPELINE_ROOT / "roles.example.yaml"):
        if c.is_file():
            return c
    raise SystemExit("找不到 roles.yaml / roles.example.yaml")


def build_prompt(stage: int, role: str, extra: str | None) -> str:
    base = (
        f"你是本论文项目的角色 {role}。工作目录就是项目根目录。\n"
        f"1. 先读 AGENTS.md（项目规则唯一来源），按其中的路径约定找到 <PIPELINE>（见 .pipeline_root）。\n"
        f"2. 读 <PIPELINE>/references/stage-router.md 中阶段 {stage} 一行，只执行属于角色 {role} 的部分。\n"
        f"3. 产出写入该阶段目录；把关键决定追加到 logs/decisions.md。\n"
        f"4. 严禁：推进阶段、设置 training_authorized、修改已封存冻结文件"
        f"（03_plan/experiment_plan.*、necessity_check.md、04_data_audit/splits/、handoff 包）、"
        f"编造数字。需要这些改动时停下并在输出里说明，交给用户。\n"
        f"5. 完成后输出：做了什么 / 产出文件 / 需要用户确认的事项。然后停止。"
    )
    if role == "C":
        base += "\n角色 C 额外限制：只读取 03_plan/handoff/<run_id>/ 下的 coding_agent_prompt.md 与 method_spec.md。"
    if extra:
        base += f"\n\n本次具体任务：{extra}"
    return base


def timeline(proj: Path, line: str) -> None:
    d = proj / "logs" / "dispatch"
    d.mkdir(parents=True, exist_ok=True)
    tl = d / "timeline.md"
    if not tl.exists():
        tl.write_text("| 时间 | 阶段 | 步骤 | 角色 | 模式 | 结果 | 任务文件 |\n|---|---|---|---|---|---|---|\n",
                      encoding="utf-8")
    with tl.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def doctor(cfg: dict) -> int:
    bad = 0
    print("CLI 自检（只查是否安装与版本，不登录、不消耗额度）：")
    for role, rc in cfg["roles"].items():
        exe = shutil.which(rc["cmd"][0])
        if not exe:
            print(f"  ✘ {role} {rc.get('label', '')}: 找不到命令 {rc['cmd'][0]!r}")
            bad += 1
            continue
        try:
            v = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30)
            ver = (v.stdout or v.stderr).strip().splitlines()[:1]
            print(f"  ✔ {role} {rc.get('label', '')}: {exe}  {ver[0] if ver else ''}")
        except Exception as e:  # noqa: BLE001
            print(f"  ! {role}: 找到 {exe} 但 --version 失败：{e}")
            bad += 1
    if bad:
        print("未装/异常的角色可以用 --mode manual（手动粘贴一行提示词）代替。")
    return 1 if bad else 0


def run_cli(proj: Path, rc: dict, prompt: str, short: str, out: Path) -> int:
    exe = shutil.which(rc["cmd"][0])
    if not exe:
        print(f"    ✘ 找不到命令 {rc['cmd'][0]!r}（未安装或不在 PATH）。可改用 --mode manual。")
        return 127
    use_stdin = rc.get("prompt_mode", "arg") == "stdin"
    argv = [exe] + list(rc["cmd"][1:]) + ([] if use_stdin else [short])
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"  # we decode the pipe as UTF-8; non-UTF-8 code pages would crash Python CLIs
    env.update({k: str(v) for k, v in (rc.get("env") or {}).items()})
    p = subprocess.Popen(argv, stdin=subprocess.PIPE if use_stdin else subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", cwd=proj, env=env)
    if use_stdin:
        p.stdin.write(prompt)
        p.stdin.close()
    with out.open("w", encoding="utf-8") as fh:
        for line in p.stdout:  # type: ignore[union-attr]
            fh.write(line)
            fh.flush()
            print("    │ " + line.rstrip("\n"))
    return p.wait()


def run_step(proj: Path, stage: int, idx: int, role: str, cfg: dict, args) -> int:
    rc = cfg["roles"][role]
    prompt = build_prompt(stage, role, args.task)
    d = proj / "logs" / "dispatch"
    stem = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-s{stage}-step{idx}-{role}"
    task, out = d / f"{stem}.task.md", d / f"{stem}.out.txt"
    short = f"请先阅读并严格执行任务文件：{task.as_posix()}"
    print(f"[{idx}] {rc.get('label', role)}")
    print(f"    任务文件: {task}")
    if args.show_prompt:
        print("    ┌── 提示词 ──\n" + "\n".join("    │ " + ln for ln in prompt.splitlines()) + "\n    └──")
    if not args.run:
        print(f"    命令(dry-run): {' '.join(rc['cmd'])} \"{short[:30]}…\"")
        return 0
    d.mkdir(parents=True, exist_ok=True)
    task.write_text(prompt, encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if args.mode == "manual":
        print(f"    请在「{rc.get('label', role)}」的会话里（工作目录=项目根）粘贴这一句：\n      {short}")
        timeline(proj, f"| {now} | {stage} | {idx} | {role} | manual | 待你手动执行 | {task.name} |")
        input("    做完后按回车继续下一步（Ctrl+C 中止）… ") if sys.stdin.isatty() else None
        return 0
    code = run_cli(proj, rc, prompt, short, out)
    print(f"    退出码 {code}；完整输出 -> {out}")
    verdict = "ok" if code == 0 else f"失败({code})"
    if code == 0 and rc.get("verify_freeze_after"):
        v = subprocess.run([sys.executable, str(PIPELINE_ROOT / "scripts" / "freeze_check.py"),
                            "--dir", str(proj), "--verify"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        print("    " + (v.stdout.strip() or v.stderr.strip()).replace("\n", "\n    "))
        if v.returncode == 1:
            verdict = "冻结文件被改动(中止)"
            code = 1
            print("    ✘ 检测到冻结文件被改动，已中止。请角色 B/用户检查并回滚。")
    timeline(proj, f"| {now} | {stage} | {idx} | {role} | cli | {verdict} | {task.name} |")
    return code


def main() -> None:
    ap = argparse.ArgumentParser(description="跨 CLI 角色调度器（文件交接，不自动推进阶段）")
    ap.add_argument("--dir", required=True)
    ap.add_argument("--stage", type=int, help="默认取 state.json 的当前阶段")
    ap.add_argument("--step", type=int, help="只跑该序号（从 1 开始）")
    ap.add_argument("--role", choices=["A", "B", "C"], help="临时单角色运行（配合 --task）")
    ap.add_argument("--task", help="补充的具体任务描述")
    ap.add_argument("--run", action="store_true", help="真的执行；缺省为 dry-run")
    ap.add_argument("--mode", choices=["cli", "manual"], default="cli")
    ap.add_argument("--show-prompt", action="store_true", help="在终端打印完整提示词")
    ap.add_argument("--doctor", action="store_true", help="只检查三个 CLI 是否安装")
    ap.add_argument("--force", action="store_true", help="允许 --stage 与当前阶段不一致")
    a = ap.parse_args()

    proj = project_dir(a.dir)
    cfg = load_yaml(find_roles_file(proj))
    if a.doctor:
        sys.exit(doctor(cfg))
    state = load_state(proj)
    stage = a.stage if a.stage is not None else state["current_stage"]
    if stage != state["current_stage"] and not a.force:
        raise SystemExit(f"当前阶段是 {state['current_stage']}，不是 {stage}（加 --force 才允许）。")
    if stage >= 6 and a.run and not state.get("flags", {}).get("training_authorized"):
        raise SystemExit("阶段 ≥6 需要用户先授权：check_gate.py --set-flag training_authorized=true --reason ...")

    roles = [a.role] if a.role else cfg["stage_roles"].get(stage, [])
    steps = [s for s in enumerate(roles, 1) if not a.step or s[0] == a.step]
    print(f"阶段 {stage} 调度计划（{'执行/' + a.mode if a.run else 'dry-run，加 --run 才会真的执行'}）：")
    for idx, role in steps:
        code = run_step(proj, stage, idx, role, cfg, a)
        if code != 0:
            sys.exit(code)
    if a.run:
        print(f"\n本阶段角色序列已跑完。请看 logs/dispatch/timeline.md 与 check_gate.py --stage {stage} 结果，"
              "向用户汇报；由用户确认后再 --advance。")


if __name__ == "__main__":
    main()
