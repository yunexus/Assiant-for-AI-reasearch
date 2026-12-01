#!/usr/bin/env python3
"""Machine-enforced anti-tamper check for frozen experiment assets (MIT, new in release).

Seals SHA-256 hashes of the frozen files (experiment plan, necessity check, split lists,
preprocessing manifest, sealed handoff bundles) and later verifies nothing changed.
Also checks that training entry scripts contain startup `assert` guards.

  python scripts/freeze_check.py --dir PROJ --seal
  python scripts/freeze_check.py --dir PROJ --verify          # exit 0 ok / 1 tampered / 2 not sealed
  python scripts/freeze_check.py --dir PROJ --reseal --reason "用户同意把 lr 改为 1e-4"
  python scripts/freeze_check.py --dir PROJ --seal --extra "05_code/core/**/*.py"

Does not modify any core pipeline script; it only reads project files and writes
03_plan/freeze.json plus log lines under logs/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure") and not _s.isatty():
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

FREEZE_FILE = "03_plan/freeze.json"
DEFAULT_PATTERNS = [
    "03_plan/experiment_plan.md",
    "03_plan/experiment_plan.yaml",
    "03_plan/necessity_check.md",
    "03_plan/handoff/**/*",
    "04_data_audit/splits/**/*",
    "04_data_audit/preprocessing_manifest.json",
]
ENTRY_GLOBS = ["05_code/**/train*.py", "05_code/**/main*.py", "05_code/**/run*.py"]
GUARD_WORDS = ["lr", "seed"]  # each must appear on a line containing `assert`


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def expand(proj: Path, patterns: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for pat in patterns:
        for f in proj.glob(pat):
            if f.is_file():
                out[f.relative_to(proj).as_posix()] = sha256(f)
    return out


def git_head(proj: Path) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(proj), "rev-parse", "HEAD"],
                           capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None if r.returncode == 0 else None
    except Exception:
        return None


def check_entry_guards(proj: Path) -> list[str]:
    problems = []
    seen = set()
    for g in ENTRY_GLOBS:
        for f in proj.glob(g):
            if f in seen or not f.is_file():
                continue
            seen.add(f)
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
            asserts = [ln.lower() for ln in lines if re.search(r"\bassert\b", ln)]
            for w in GUARD_WORDS:
                if not any(w in ln for ln in asserts):
                    problems.append(f"{f.relative_to(proj).as_posix()}: 缺少针对 {w} 的启动 assert")
    return problems


def log(proj: Path, msg: str) -> None:
    d = proj / "logs"
    d.mkdir(exist_ok=True)
    from datetime import datetime
    with (d / "freeze.log").open("a", encoding="utf-8") as fh:
        fh.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")


def seal(proj: Path, extra: list[str], reason: str | None, reseal: bool) -> int:
    fp = proj / FREEZE_FILE
    old = json.loads(fp.read_text(encoding="utf-8")) if fp.exists() else {}
    patterns = sorted(set(DEFAULT_PATTERNS + old.get("extra_patterns", []) + extra))
    files = expand(proj, patterns)
    plan = [k for k in files if k.startswith("03_plan/experiment_plan.")]
    if not plan:
        print("✘ 找不到 03_plan/experiment_plan.md 或 .yaml，无法封存（先完成阶段 3）。")
        return 1
    from datetime import datetime
    data = {"sealed_at": datetime.now().isoformat(timespec="seconds"),
            "reason": reason, "git_head": git_head(proj),
            "extra_patterns": sorted(set(old.get("extra_patterns", []) + extra)),
            "files": files}
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    log(proj, f"{'RESEAL' if reseal else 'SEAL'} files={len(files)} reason={reason}")
    if reseal:
        dec = proj / "logs" / "decisions.md"
        with dec.open("a", encoding="utf-8") as fh:
            fh.write(f"\n- {data['sealed_at']} [freeze_check --reseal] {reason}\n")
    print(f"✔ 已封存 {len(files)} 个冻结文件 -> {FREEZE_FILE}")
    return 0


def verify(proj: Path, strict: bool) -> int:
    fp = proj / FREEZE_FILE
    if not fp.exists():
        print(f"✘ 尚未封存（缺 {FREEZE_FILE}）。阶段 3 封存交接包后先运行 --seal。")
        return 2
    data = json.loads(fp.read_text(encoding="utf-8"))
    sealed = data["files"]
    patterns = sorted(set(DEFAULT_PATTERNS + data.get("extra_patterns", [])))
    now = expand(proj, patterns)
    modified = [k for k in sealed if k in now and now[k] != sealed[k]]
    missing = [k for k in sealed if k not in now]
    added = [k for k in now if k not in sealed]
    guard = check_entry_guards(proj)
    bad = bool(modified or missing or added)
    for k in modified:
        print(f"✘ 被改动：{k}")
    for k in missing:
        print(f"✘ 被删除：{k}")
    for k in added:
        print(f"✘ 封存后新增（划分/交接包不得新增文件）：{k}")
    for g in guard:
        print(("✘ " if strict else "! ") + g)
    if strict and guard:
        bad = True
    if not bad:
        print(f"✔ 冻结文件 {len(sealed)} 个全部与封存哈希一致（封存于 {data['sealed_at']}）"
              + ("" if not guard else f"；入口防呆警告 {len(guard)} 条"))
    log(proj, f"VERIFY ok={not bad} modified={len(modified)} missing={len(missing)} added={len(added)}")
    return 1 if bad else 0


def main() -> None:
    ap = argparse.ArgumentParser(description="冻结资产机器防暗改校验")
    ap.add_argument("--dir", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--seal", action="store_true")
    g.add_argument("--reseal", action="store_true", help="用户同意修改冻结内容后重新封存（须 --reason）")
    g.add_argument("--verify", action="store_true")
    ap.add_argument("--reason")
    ap.add_argument("--extra", action="append", default=[], help="额外冻结的 glob，如 05_code/core/**/*.py")
    ap.add_argument("--strict", action="store_true", help="入口脚本缺 lr/seed assert 也判失败（上 GPU 前用）")
    a = ap.parse_args()
    proj = Path(a.dir).expanduser().resolve()
    if not (proj / "state.json").exists():
        raise SystemExit(f"{proj} 不是 pipeline 项目。")
    if a.reseal and not a.reason:
        raise SystemExit("--reseal 必须带 --reason（并确认已获用户同意）。")
    if a.seal and (proj / FREEZE_FILE).exists():
        raise SystemExit("已封存。需要修改请用 --reseal --reason ...（防止静默覆盖）。")
    if a.verify:
        sys.exit(verify(proj, a.strict))
    sys.exit(seal(proj, a.extra, a.reason, a.reseal))


if __name__ == "__main__":
    main()
