#!/usr/bin/env python3
"""Read-only check of available compute: local NVIDIA GPU and the Colab CLI.

Never creates sessions or spends compute units. Commands used:
  nvidia-smi --query-gpu=...      (local GPU)
  colab sessions                  (login check + any running sessions)
  colab usage                     (compute-unit balance)
Eligible Colab GPUs are read from the CLI's own local log if present.

Usage:
  python check_compute.py                 # print summary
  python check_compute.py --dir PROJ      # also save PROJ/logs/compute_check.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parent))

from _common import now  # noqa: E402


def _run(cmd: list[str], timeout: int = 90) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except FileNotFoundError:
        return 127, ""
    except subprocess.TimeoutExpired:
        return 124, "timeout"
    out = (p.stdout or b"") + b"\n" + (p.stderr or b"")
    return p.returncode, out.decode("utf-8", errors="replace").strip()


def check_local() -> dict:
    exe = shutil.which("nvidia-smi")
    if not exe:
        return {"available": False, "gpus": [], "note": "未找到 nvidia-smi（没有 NVIDIA 显卡或未装驱动）"}
    code, out = _run([exe, "--query-gpu=name,memory.total", "--format=csv,noheader"], 30)
    gpus = [line.strip() for line in out.splitlines() if line.strip() and "," in line] if code == 0 else []
    return {"available": bool(gpus), "gpus": gpus, "note": "" if gpus else out[:200]}


def _eligible_from_log() -> dict:
    log = _Path.home() / ".config" / "colab-cli" / "colab.log"
    if not log.is_file():
        return {}
    last = None
    for line in log.read_text(encoding="utf-8", errors="ignore").splitlines():
        if '"eligibleGpus"' in line and line.lstrip().startswith("{"):
            last = line
    if not last:
        return {}
    try:
        d = json.loads(last)
    except json.JSONDecodeError:
        return {}
    return {k: d.get(k) for k in ("eligibleGpus", "ineligibleGpus", "eligibleTpus")}


def check_colab() -> dict:
    exe = shutil.which("colab")
    if not exe:
        return {"installed": False, "note": "未找到 colab 命令（可用 `uv tool install google-colab-cli` 安装）"}
    res: dict = {"installed": True, "path": exe}
    code, out = _run([exe, "sessions"])
    res["logged_in"] = code == 0
    res["active_sessions"] = None if code != 0 else (0 if "No active sessions" in out else out[:500])
    if code != 0:
        res["note"] = "colab sessions 失败（可能未登录或网络问题）：" + out[:300]
        return res
    code, out = _run([exe, "usage"])
    m = re.search(r"balance:\s*([\d.]+)", out)
    res["balance_units"] = float(m.group(1)) if m else None
    m = re.search(r"rate:\s*([\d.]+)", out)
    res["usage_rate_per_hour"] = float(m.group(1)) if m else None
    elig = _eligible_from_log()
    if elig:
        res["eligibility_from_local_log"] = elig
        res["eligibility_note"] = "来自 colab CLI 本地日志的最近一次记录，实际以 colab new 申请结果为准"
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description="只读检查本机 GPU 与 Colab 算力")
    ap.add_argument("--dir", help="项目文件夹；给出时把结果写入 logs/compute_check.json")
    args = ap.parse_args()

    result = {"checked_at": now(), "local": check_local(), "colab": check_colab()}

    loc, col = result["local"], result["colab"]
    print("本机 GPU：" + ("、".join(loc["gpus"]) if loc["available"] else loc["note"]))
    if not col.get("installed"):
        print("Colab：" + col["note"])
    elif not col.get("logged_in"):
        print("Colab：已安装，但 " + col.get("note", "无法登录"))
    else:
        bal = col.get("balance_units")
        print(f"Colab：已登录；剩余计算单元 {bal if bal is not None else '未知'}；"
              f"运行中会话 {col.get('active_sessions')}")
        elig = col.get("eligibility_from_local_log")
        if elig:
            print(f"  可用 GPU（本地日志）：{elig.get('eligibleGpus')}；不可用：{elig.get('ineligibleGpus')}")

    if args.dir:
        proj = _Path(args.dir).expanduser().resolve()
        out = proj / "logs" / "compute_check.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已保存：{out}")


if __name__ == "__main__":
    main()
