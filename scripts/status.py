#!/usr/bin/env python3
"""Show where a paper project stands: stage statuses, flags, and the current gate."""
from __future__ import annotations

import argparse

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))

from _common import evaluate_stage, load_gates, load_state, project_dir

MARK = {"passed": "✔ 已通过", "in_progress": "▶ 进行中", "pending": "· 未开始", "skipped": "↷ 已跳过"}


def main() -> None:
    ap = argparse.ArgumentParser(description="查看论文项目进度")
    ap.add_argument("--dir", required=True, help="项目文件夹")
    args = ap.parse_args()
    proj = project_dir(args.dir)
    state = load_state(proj)
    cur = state["current_stage"]

    print(f"项目：{state['project']}    当前阶段：{cur}    更新：{state.get('updated_at', '-')}")
    print()
    for s in load_gates()["stages"]:
        st = state["stages"].get(str(s["id"]), {})
        status = st.get("status", "pending")
        extra = f"（{st['note']}）" if st.get("note") else ""
        arrow = "  ←" if s["id"] == cur else ""
        print(f"  {s['id']:>2}  {s['name']:<10} {MARK.get(status, status)}{extra}{arrow}")
    print()
    print("标记：" + "，".join(f"{k}={v}" for k, v in state.get("flags", {}).items()))
    print()
    ok, results = evaluate_stage(proj, cur)
    print(f"阶段 {cur} 门槛：{'全部满足，可以请用户确认后进入下一阶段' if ok else '尚未满足'}")
    for passed, desc, detail in results:
        print(f"  [{'x' if passed else ' '}] {desc}" + (f" {detail}" if passed and detail else ("" if passed else f" —— {detail}")))
    if not results:
        print("  （本阶段没有机器检查项）")


if __name__ == "__main__":
    main()
