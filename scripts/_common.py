"""Shared helpers for AI-journal-pipeline scripts. Python 3.9+, PyYAML."""
from __future__ import annotations

import datetime as _dt
import fnmatch
import json
import re
import sys
from pathlib import Path

PIPELINE_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = PIPELINE_ROOT / "templates"
GATES_PATH = TEMPLATES / "gates.json"
STATE_FILE = "state.json"
CONFIG_FILE = "research.yaml"

for _stream in (sys.stdout, sys.stderr):
    # Real consoles render Unicode natively; only force UTF-8 when output is redirected/captured.
    if hasattr(_stream, "reconfigure") and not _stream.isatty():
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


def now() -> str:
    return _dt.datetime.now().isoformat(timespec="seconds")


def load_yaml(path: Path):
    try:
        import yaml  # type: ignore
    except ImportError:
        raise SystemExit("需要 PyYAML：python -m pip install PyYAML")
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_gates() -> dict:
    return json.loads(GATES_PATH.read_text(encoding="utf-8"))


def stage_ids() -> list[int]:
    return [s["id"] for s in load_gates()["stages"]]


def get_stage(stage_id: int) -> dict:
    for s in load_gates()["stages"]:
        if s["id"] == stage_id:
            return s
    raise SystemExit(f"没有阶段 {stage_id}（可用：{stage_ids()}）")


def project_dir(arg: str) -> Path:
    p = Path(arg).expanduser().resolve()
    if not (p / STATE_FILE).exists():
        raise SystemExit(f"{p} 不是 pipeline 项目（缺 {STATE_FILE}）。先运行 init_project.py。")
    return p


def load_state(proj: Path) -> dict:
    return json.loads((proj / STATE_FILE).read_text(encoding="utf-8"))


def save_state(proj: Path, state: dict) -> None:
    state["updated_at"] = now()
    tmp = proj / (STATE_FILE + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(proj / STATE_FILE)


def _files_in(dir_path: Path, patterns=None, exclude=()) -> list[Path]:
    if not dir_path.is_dir():
        return []
    out = []
    for f in dir_path.rglob("*"):
        if not f.is_file() or f.name in exclude or f.name == "README.md" or f.name.endswith(".tmp"):
            continue
        if patterns and not any(fnmatch.fnmatch(f.name, pat) for pat in patterns):
            continue
        out.append(f)
    return out


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _get_field(cfg: dict, dotted: str):
    cur = cfg
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _filled(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def _condition_met(proj: Path, when: dict) -> bool:
    cfg_path = proj / CONFIG_FILE
    if not cfg_path.is_file():
        return False
    value = _get_field(load_yaml(cfg_path), when["field"])
    return value in when.get("in", [])


def run_check(proj: Path, check: dict, state: dict, placeholders: list[str]) -> tuple[bool, str]:
    """Return (passed, detail). Checks with a 'when' condition pass as not-applicable if it is not met."""
    if "when" in check and not _condition_met(proj, check["when"]):
        return True, "（不适用）"
    kind = check["type"]
    path = proj / check.get("path", "")
    if kind == "file":
        ok = path.is_file() and path.stat().st_size > 0
        return ok, "" if ok else f"缺少或为空：{check['path']}"
    if kind == "dir_nonempty":
        files = _files_in(path, exclude=tuple(check.get("exclude", [])))
        return bool(files), "" if files else f"{check['path']} 里还没有文件"
    if kind == "glob_any":
        files = _files_in(path, check.get("patterns"), tuple(check.get("exclude", [])))
        return bool(files), "" if files else f"{check['path']} 里没有 {check.get('patterns')}"
    if kind == "contains":
        if not path.is_file():
            return False, f"缺少：{check['path']}"
        text = _read(path).lower()
        missing = [grp for grp in check["any_of"] if not any(k.lower() in text for k in grp)]
        return not missing, "" if not missing else "缺少关键内容：" + "；".join("/".join(g) for g in missing)
    if kind == "config_fields":
        if not path.is_file():
            return False, f"缺少：{check['path']}"
        cfg = load_yaml(path)
        empty = [f for f in check["fields"] if not _filled(_get_field(cfg, f))]
        return not empty, "" if not empty else "未填写：" + ", ".join(empty)
    if kind == "state_flag":
        val = state.get("flags", {}).get(check["flag"])
        ok = val == check["value"]
        return ok, "" if ok else f"state.flags.{check['flag']} = {val}（需要 {check['value']}，须用户明确同意后设置）"
    if kind == "no_placeholders":
        if path.is_file():
            files = [path]
        else:
            files = _files_in(path, check.get("patterns"), tuple(check.get("exclude", [])))
        rx = re.compile("|".join(placeholders), re.IGNORECASE)
        hits = []
        for f in files:
            for i, line in enumerate(_read(f).splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{f.relative_to(proj).as_posix()}:{i}")
        if not files:
            return False, f"{check['path']} 里没有可检查的文件"
        return not hits, "" if not hits else "发现占位符：" + ", ".join(hits[:8]) + (" …" if len(hits) > 8 else "")
    return False, f"未知检查类型 {kind}"


def evaluate_stage(proj: Path, stage_id: int) -> tuple[bool, list[tuple[bool, str, str]]]:
    gates = load_gates()
    stage = get_stage(stage_id)
    state = load_state(proj)
    results = []
    for chk in stage["checks"]:
        ok, detail = run_check(proj, chk, state, gates["placeholder_patterns"])
        results.append((ok, chk["desc"], detail))
    return all(r[0] for r in results), results
