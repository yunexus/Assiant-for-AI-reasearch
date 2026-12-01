# AI-journal-pipeline：全 AI 领域方法论文一体化流程

[English](README.md) · 12 个阶段逐阶段门禁 · 53 个开源合规子 skill · 三平台协同（Gemini 总控 / GPT 算法与审计 / Claude 施工）· 机器防暗改

面向 CV、NLP/LLM、多模态与情感计算、语音、时序/生理信号、医疗 AI 等方向的方法论文。交付的是项目文件、可复现代码、真实实验结果和稿件，**不编造任何数字**。

## 5 步快速开始

```bash
git clone https://github.com/yunexus/AI-journal-pipeline.git
cd AI-journal-pipeline
python -m pip install -r requirements.txt            # 只需要 PyYAML，Python 3.9+
python scripts/init_project.py --dir ../my-paper --name my-paper
python scripts/status.py --dir ../my-paper           # 看当前阶段与欠缺的门槛
```

然后用任意一个平台的 CLI 打开 `../my-paper`，它会自动读到 `AGENTS.md`（Claude Code 读 `CLAUDE.md`、Gemini CLI 读 `GEMINI.md`，两者都只是指向 `AGENTS.md` 的一行存根）。

> Windows、macOS、Linux 命令相同。路径里有空格时请加引号。

### 路径是怎么处理的
工具箱的位置只写在项目里的 `.pipeline_root`（已被 git 忽略），不会进入任何会提交的文件。换电脑或挪了位置：

```bash
python scripts/init_project.py --dir ../my-paper --relink
```

## 三平台怎么分工

| 角色 | 平台 | 做什么 |
|---|---|---|
| A 总控 | Gemini 4 Neon | 选题、文献、实验方案与必要性审查、写作、投稿前复核 |
| B 算法与审计 | GPT-6.2 Astra / Sol | 核心公式与损失、训练主循环、独立审计（逐行 `git diff`、泄漏检查、冒烟验收） |
| C 施工 | Claude Sonnet 5.5（low） | 只读去敏感化的交接包，写 DataLoader、日志、出图脚本 |

规则全文只维护在 [AGENTS.md](AGENTS.md)。平台之间**只通过文件交接**（`03_plan/handoff/<run_id>/` 与 `logs/dispatch/`）。

## 机器防暗改

阶段 3 冻结后封存，之后任何人（尤其是角色 C）改动冻结文件都会被抓到：

```bash
python scripts/freeze_check.py --dir ../my-paper --seal                      # 封存哈希
python scripts/freeze_check.py --dir ../my-paper --verify                    # 退出码 0 通过 / 1 被改动
python scripts/freeze_check.py --dir ../my-paper --verify --strict           # 上 GPU 前：还检查入口 lr/seed assert
python scripts/freeze_check.py --dir ../my-paper --reseal --reason "用户同意…"  # 合法修改，须留理由
```

覆盖：`experiment_plan.*`、`necessity_check.md`、`04_data_audit/splits/`、`preprocessing_manifest.json`、交接包。可用 `--extra "glob"` 追加。

## 自动调度（可选）

`scripts/dispatch.py` 按阶段把任务依次交给 A、B、C。**阶段内自动，阶段间等你确认**；它不会推进阶段，也不会设置 `training_authorized`。

```bash
cp roles.example.yaml roles.yaml                      # 按你装的 CLI 调整命令
python scripts/dispatch.py --dir ../my-paper --doctor # 检查三个 CLI 是否装好
python scripts/dispatch.py --dir ../my-paper          # dry-run：只看计划
python scripts/dispatch.py --dir ../my-paper --run    # 执行，输出实时显示
python scripts/dispatch.py --dir ../my-paper --run --mode manual   # 只生成任务文件，你自己粘贴
```

每步的指令在 `logs/dispatch/*.task.md`，回复在 `*.out.txt`，汇总在 `logs/dispatch/timeline.md`。角色 C 每步结束后自动做冻结校验，失败即中止。

也可以让 Gemini CLI 当总控：让它执行上面的 `dispatch.py --run` 命令即可。授权训练、下载数据、开付费 GPU、推进阶段永远由你本人确认。

### 订阅与条款（请务必自己核对）
- **`--mode manual` 不涉及任何脚本化调用**，最稳妥，也是没把握时的默认选择。
- `--mode cli` 是无人值守地调用各平台命令行。截至 2026-11-30 我们查到的公开信息：官方文档都提供了无界面模式（Claude Code `-p`、Codex `exec`、Gemini CLI `-p`），但**订阅额度能否用于脚本化调用，各平台说法不一且在变**（例如 Gemini CLI 部分账户已被 Antigravity CLI 取代，Claude 的无界面调用计费方式有变动的说法，均未能在官方条款里确认）。
- 最稳妥的无人值守方式是使用各平台的 **API key 计费**。
- 参数以各平台官方文档与 `--help` 为准，`roles.example.yaml` 里的命令可以随版本自行修改。
- 本项目**没有**在你的机器上用真实账号测试过这三个 CLI；CI 只用假 CLI 验证调度、实时输出、冻结校验逻辑。

## 目录
```
AGENTS.md  CLAUDE.md  GEMINI.md   规则（唯一来源 + 两个存根）
SKILL.md                          可作为 Claude Code skill 使用
scripts/                          init / status / check_gate / check_compute / freeze_check / dispatch
skills/                           53 个子 skill
references/  templates/           阶段路由、门槛、项目骨架
tests/smoke_test.py               端到端冒烟测试（CI 在 Linux 与 Windows 上运行）
```

## 许可与来源
原创部分 MIT；上游子 skill 保留各自许可证（MIT / Apache-2.0 / CC BY 4.0），详见 [SOURCES.md](SOURCES.md) 与 `LICENSES/`。`references/venues/` 仅作参考，投稿前务必核对官网。
