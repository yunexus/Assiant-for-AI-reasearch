# AI-journal-pipeline

[中文](README.zh-CN.md)

A 12-stage, gate-checked workflow for AI method papers (CV, NLP/LLM, multimodal & affective computing, speech, time series / physiological signals, medical AI). It bundles 53 open-source sub-skills and a three-platform division of labour with machine-checked tamper protection. Nothing is fabricated: unrun results stay `not_run`.

The governance rules (`AGENTS.md`) are written in Chinese and name specific models (Gemini / GPT / Claude). Scripts, CLI output and gates are bilingual-friendly; the rules file is the part you would translate if needed.

## Quick start
```bash
git clone https://github.com/yunexus/AI-journal-pipeline.git && cd AI-journal-pipeline
python -m pip install -r requirements.txt        # PyYAML only, Python 3.9+
python scripts/init_project.py --dir ../my-paper --name my-paper
python scripts/status.py --dir ../my-paper
```
Open `../my-paper` with any of the three CLIs. `CLAUDE.md` and `GEMINI.md` are one-line stubs that import `AGENTS.md`, the single source of rules.

**Paths:** the toolbox location is stored only in the project's git-ignored `.pipeline_root`. After moving machines: `python scripts/init_project.py --dir ../my-paper --relink`.

## Roles
| Role | Platform | Job |
|---|---|---|
| A | Gemini | ideas, literature, plan + necessity check, writing, pre-submission checks |
| B | GPT (Astra/Sol) | core math/loss/training loop, independent audit |
| C | Claude Sonnet (low effort) | DataLoader, logging, plotting from a de-sensitised handoff bundle |

Platforms hand off **only through files**.

## Tamper protection
```bash
python scripts/freeze_check.py --dir ../my-paper --seal
python scripts/freeze_check.py --dir ../my-paper --verify          # exit 0 ok / 1 tampered
python scripts/freeze_check.py --dir ../my-paper --reseal --reason "approved by user"
```

## Orchestration (optional)
`scripts/dispatch.py` runs the stage's role sequence. It advances nothing and never sets `training_authorized`; a human confirms every stage and every compute/data authorization.
```bash
cp roles.example.yaml roles.yaml
python scripts/dispatch.py --dir ../my-paper --doctor
python scripts/dispatch.py --dir ../my-paper --run                 # headless CLIs, live output
python scripts/dispatch.py --dir ../my-paper --run --mode manual   # prepare task files, you paste them
```
Logs: `logs/dispatch/*.task.md`, `*.out.txt`, `timeline.md`.

**Terms note:** `--mode manual` involves no scripted access. Whether a consumer subscription may be used for unattended `claude -p` / `codex exec` / `gemini -p` runs is stated inconsistently across public sources and changes over time; we could not confirm it from official terms as of 2026-11-30. API-key billing is the safe route. This repo was not tested against real accounts; CI uses fake CLIs.

## License
Original parts: MIT. Bundled upstream skills keep their licenses (MIT / Apache-2.0 / CC BY 4.0): see `SOURCES.md` and `LICENSES/`.
