#!/usr/bin/env python3
"""Check a stage gate, and (only after the user confirms) advance, skip, or set a flag.

Examples:
  python check_gate.py --dir PROJ --stage 3                 # check only
  python check_gate.py --dir PROJ --stage 3 --advance       # mark passed, move to stage 4 (user confirmed)
  python check_gate.py --dir PROJ --stage 5 --skip --reason "用户已有基线代码，直接进入训练"
  python check_gate.py --dir PROJ --goto 9 --reason "用户要求先写引言"
  python check_gate.py --dir PROJ --set-flag training_authorized=true --reason "用户在对话中明确同意训练"
"""
from __future__ import annotations

import argparse

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))

from _common import evaluate_stage, get_stage, load_state, now, project_dir, save_state, stage_ids


def parse_bool(text: str) -> bool:
    t = text.strip().lower()
    if t in ("true", "1", "yes"):
        return True
    if t in ("false", "0", "no"):
        return False
    raise SystemExit(f"无法识别的布尔值：{text}")


def main() -> None:
    ap = argparse.ArgumentParser(description="检查阶段门槛 / 推进阶段")
    ap.add_argument("--dir", required=True, help="项目文件夹")
    ap.add_argument("--stage", type=int, help="要检查的阶段号")
    ap.add_argument("--advance", action="store_true", help="门槛满足时标记通过并进入下一阶段（需用户已确认）")
    ap.add_argument("--skip", action="store_true", help="跳过该阶段（需用户同意并给出理由）")
    ap.add_argument("--goto", type=int, help="把当前阶段切到指定阶段（需理由）；不会把中间阶段标记为通过")
    ap.add_argument("--set-flag", help="设置标记，如 training_authorized=true（需理由）")
    ap.add_argument("--reason", default="", help="跳过 / 切换 / 设置标记的理由，会写入历史")
    args = ap.parse_args()

    proj = project_dir(args.dir)
    state = load_state(proj)

    if args.set_flag:
        if not args.reason:
            raise SystemExit("设置标记必须用 --reason 说明用户如何同意的")
        key, _, val = args.set_flag.partition("=")
        if key not in state["flags"]:
            raise SystemExit(f"未知标记 {key}（可用：{list(state['flags'])}）")
        state["flags"][key] = parse_bool(val)
        state["history"].append({"at": now(), "event": "set_flag", "flag": key, "value": state["flags"][key], "reason": args.reason})
        save_state(proj, state)
        print(f"已设置 {key} = {state['flags'][key]}")
        return

    if args.goto is not None:
        if not args.reason:
            raise SystemExit("切换阶段必须用 --reason 说明")
        get_stage(args.goto)
        prev = state["current_stage"]
        if state["stages"][str(prev)]["status"] == "in_progress":
            state["stages"][str(prev)]["status"] = "pending"
        state["current_stage"] = args.goto
        state["stages"][str(args.goto)]["status"] = "in_progress"
        state["history"].append({"at": now(), "event": "goto", "from": prev, "to": args.goto, "reason": args.reason})
        save_state(proj, state)
        print(f"当前阶段：{prev} → {args.goto}。注意：前置阶段的门槛并未通过，相关结论需另行确认。")
        return

    if args.stage is None:
        raise SystemExit("需要 --stage（或 --goto / --set-flag）")
    stage = get_stage(args.stage)

    if args.skip:
        if not args.reason:
            raise SystemExit("跳过阶段必须用 --reason 说明用户为什么同意跳过")
        state["stages"][str(args.stage)] = {"status": "skipped", "note": args.reason, "at": now()}
        nxt = _next(args.stage)
        if state["current_stage"] == args.stage and nxt is not None:
            state["current_stage"] = nxt
            state["stages"][str(nxt)]["status"] = "in_progress"
        state["history"].append({"at": now(), "event": "skip", "stage": args.stage, "reason": args.reason})
        save_state(proj, state)
        print(f"阶段 {args.stage}（{stage['name']}）已跳过；当前阶段 {state['current_stage']}")
        return

    ok, results = evaluate_stage(proj, args.stage)
    print(f"阶段 {args.stage}（{stage['name']}）门槛：{'通过' if ok else '未通过'}")
    for passed, desc, detail in results:
        print(f"  [{'x' if passed else ' '}] {desc}" + (f" {detail}" if passed and detail else ("" if passed else f" —— {detail}")))
    if not results:
        print("  （本阶段没有机器检查项）")
    print("说明：机器检查只看文件与关键词是否齐全，不证明内容正确；内容需人工确认。")

    if args.advance:
        if not ok:
            raise SystemExit("门槛未通过，不能推进。补齐后再试，或在用户同意下使用 --skip / --goto。")
        state["stages"][str(args.stage)] = {"status": "passed", "at": now()}
        nxt = _next(args.stage)
        if nxt is not None:
            state["current_stage"] = nxt
            if state["stages"][str(nxt)]["status"] != "passed":
                state["stages"][str(nxt)]["status"] = "in_progress"
        state["history"].append({"at": now(), "event": "advance", "stage": args.stage})
        save_state(proj, state)
        print(f"已标记通过，当前阶段 → {state['current_stage']}")


def _next(stage_id: int):
    ids = stage_ids()
    i = ids.index(stage_id)
    return ids[i + 1] if i + 1 < len(ids) else None


if __name__ == "__main__":
    main()
