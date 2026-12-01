#!/usr/bin/env python3
"""Create a new paper project from the pipeline template. Never overwrites existing files.

Path handling (portable): no absolute path is written into any committed file.
The machine-local location of the toolbox is stored in `PROJ/.pipeline_root`
(git-ignored). After moving the project or cloning it on another machine, run
  python scripts/init_project.py --dir PROJ --relink
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent))

from _common import CONFIG_FILE, PIPELINE_ROOT, STATE_FILE, TEMPLATES, now, save_state, stage_ids

PIPELINE_MARK = ".pipeline_root"
PLACEHOLDER = "{{PIPELINE_ROOT}}/"
RENDERED = "<PIPELINE>/"


def write_pipeline_root(proj: Path) -> None:
    (proj / PIPELINE_MARK).write_text(PIPELINE_ROOT.as_posix() + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="新建 AI-journal-pipeline 论文项目")
    ap.add_argument("--dir", required=True, help="项目文件夹（不存在会创建）")
    ap.add_argument("--name", help="项目名，例如 multimodal-depression-2027（新建时必填）")
    ap.add_argument("--relink", action="store_true",
                    help="已有项目换机器/换位置后，重新绑定本机工具箱路径（只改 .pipeline_root）")
    args = ap.parse_args()

    proj = Path(args.dir).expanduser().resolve()

    if args.relink:
        if not (proj / STATE_FILE).exists():
            raise SystemExit(f"{proj} 不是 pipeline 项目（缺 {STATE_FILE}），无法 --relink。")
        write_pipeline_root(proj)
        print(f"已绑定：{proj / PIPELINE_MARK} -> {PIPELINE_ROOT.as_posix()}")
        return

    if not args.name:
        raise SystemExit("新建项目需要 --name。")
    if (proj / STATE_FILE).exists():
        raise SystemExit(f"{proj} 已经是 pipeline 项目。用 status.py 查看进度，不会重复初始化。")
    proj.mkdir(parents=True, exist_ok=True)

    created, kept = [], []
    skeleton = TEMPLATES / "project-skeleton"
    for src in skeleton.rglob("*"):
        rel = src.relative_to(skeleton)
        dst = proj / rel
        if src.is_dir():
            dst.mkdir(parents=True, exist_ok=True)
        elif dst.exists():
            kept.append(rel.as_posix())
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.name == "AGENTS.md":
                # 不写入绝对路径：用 <PIPELINE>/ 占位，真实位置在 .pipeline_root（本机私有）
                text = src.read_text(encoding="utf-8").replace(PLACEHOLDER, RENDERED)
                dst.write_text(text, encoding="utf-8")
            else:
                shutil.copy2(src, dst)
            created.append(rel.as_posix())

    mark = proj / PIPELINE_MARK
    if not mark.exists():
        write_pipeline_root(proj)
        created.append(PIPELINE_MARK)

    cfg = proj / CONFIG_FILE
    if cfg.exists():
        kept.append(CONFIG_FILE)
    else:
        text = (TEMPLATES / "research.yaml").read_text(encoding="utf-8")
        text = text.replace("project_name: null", f"project_name: {args.name}", 1)
        cfg.write_text(text, encoding="utf-8")
        created.append(CONFIG_FILE)

    state = {
        "schema_version": "1.0.0",
        "project": args.name,
        "created_at": now(),
        "current_stage": 0,
        "stages": {str(i): {"status": "in_progress" if i == 0 else "pending"} for i in stage_ids()},
        "flags": {"training_authorized": False, "data_download_authorized": False,
                  "test_set_used_for_revision": False},
        "history": [{"at": now(), "event": "init"}],
    }
    save_state(proj, state)
    created.append(STATE_FILE)

    print(f"项目已创建：{proj}")
    print(f"新建 {len(created)} 个文件；保留已有 {len(kept)} 个文件")
    print(f"工具箱路径已记入 {PIPELINE_MARK}（本机私有，已加入 .gitignore，换机器用 --relink）")
    print("下一步：填写 research.yaml（不知道的写 unknown），然后运行")
    print(f"  python {PIPELINE_ROOT.as_posix()}/scripts/check_gate.py --dir \"{proj}\" --stage 0")


if __name__ == "__main__":
    main()
