#!/usr/bin/env python3
"""End-to-end smoke test: init -> relink -> freeze seal/verify/tamper -> dispatch with fake CLIs."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
fails = []
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def run(*args, cwd=None):
    return subprocess.run([PY, *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", cwd=cwd)


def check(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {info}" if not cond else ""))
    if not cond:
        fails.append(name)


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    proj = td / "proj"
    r = run(ROOT / "scripts/init_project.py", "--dir", proj, "--name", "smoke")
    check("init", r.returncode == 0, r.stderr)
    check(".pipeline_root written", (proj / ".pipeline_root").read_text(encoding="utf-8").strip() == ROOT.as_posix())
    agents = (proj / "AGENTS.md").read_text(encoding="utf-8")
    check("no absolute path in AGENTS.md", ROOT.as_posix() not in agents and "{{" not in agents)
    check("stubs import AGENTS.md", all("@AGENTS.md" in (proj / f).read_text(encoding="utf-8")
                                         for f in ("CLAUDE.md", "GEMINI.md")))
    (proj / ".pipeline_root").unlink()
    check("relink", run(ROOT / "scripts/init_project.py", "--dir", proj, "--relink").returncode == 0
          and (proj / ".pipeline_root").exists())
    check("status", run(ROOT / "scripts/status.py", "--dir", proj).returncode == 0)

    fc = ROOT / "scripts/freeze_check.py"
    check("seal refuses without plan", run(fc, "--dir", proj, "--seal").returncode == 1)
    (proj / "03_plan").mkdir(exist_ok=True)
    (proj / "04_data_audit/splits").mkdir(parents=True, exist_ok=True)
    (proj / "03_plan/experiment_plan.yaml").write_text("lr: 1e-4\n", encoding="utf-8")
    (proj / "04_data_audit/splits/train.txt").write_text("s1\n", encoding="utf-8")
    check("seal", run(fc, "--dir", proj, "--seal").returncode == 0)
    check("verify clean", run(fc, "--dir", proj, "--verify").returncode == 0)
    (proj / "03_plan/experiment_plan.yaml").write_text("lr: 9\n", encoding="utf-8")
    check("verify catches tamper", run(fc, "--dir", proj, "--verify").returncode == 1)
    check("reseal needs reason", run(fc, "--dir", proj, "--reseal").returncode != 0)
    check("reseal ok", run(fc, "--dir", proj, "--reseal", "--reason", "test").returncode == 0)
    check("verify after reseal", run(fc, "--dir", proj, "--verify").returncode == 0)

    ok = td / "fake_ok.py"
    ok.write_text("import sys\nprint('got', sys.argv[-1][:20])\n", encoding="utf-8")
    bad = td / "fake_tamper.py"
    bad.write_text("open('03_plan/experiment_plan.yaml','w').write('lr: 5\\n')\n", encoding="utf-8")
    roles = {"roles": {"A": {"label": "A", "cmd": [PY, str(ok)]},
                       "B": {"label": "B", "cmd": [PY, str(ok)]},
                       "C": {"label": "C", "cmd": [PY, str(bad)], "verify_freeze_after": True}},
             "stage_roles": {0: ["A"], 4: ["B", "C"]}}
    (proj / "roles.yaml").write_text(yaml.safe_dump(roles), encoding="utf-8")
    dp = ROOT / "scripts/dispatch.py"
    check("doctor", run(dp, "--dir", proj, "--doctor").returncode == 0)
    check("dry-run writes nothing", run(dp, "--dir", proj).returncode == 0
          and not (proj / "logs/dispatch").exists())
    r = run(dp, "--dir", proj, "--run")
    check("run stage 0", r.returncode == 0, (r.stdout + r.stderr)[-2000:])
    check("timeline written", (proj / "logs/dispatch/timeline.md").exists())
    check("stage mismatch refused", run(dp, "--dir", proj, "--stage", "4", "--run").returncode != 0)
    check("role C tamper aborts", run(dp, "--dir", proj, "--stage", "4", "--force", "--run").returncode == 1)
    st = json.loads((proj / "state.json").read_text(encoding="utf-8"))
    check("dispatch never advanced stage", st["current_stage"] == 0)

print("\nALL PASSED" if not fails else f"\nFAILED: {fails}")
sys.exit(1 if fails else 0)
