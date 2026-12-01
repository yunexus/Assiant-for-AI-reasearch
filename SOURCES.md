# 来源与开源许可证清单（100% 开源合规版）

本仓库（`AI-journal-pipeline`）已完全移除原版中未附许可证的 3 个子 skill（`medical-imaging-auto-research`、`scibox-figure`、`journal-adapt`），所有保留与新增组件均具备清晰、可分发、可二次打包的开源许可证（MIT / Apache-2.0 / CC BY 4.0）。许可证全文位于 `LICENSES/`。

## 本包原创部分（MIT License）
- 顶层与框架文件：`SKILL.md`、`README.md`、`README.zh-CN.md`、`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`references/`、`templates/`、`scripts/`
- 原创通用子 skill：
  - `skills/ai-research-handoff/`（通用 AI 选题深化、按领域可配文献策略、三平台去敏交接包导出与封存脚本）
  - `skills/venue-style-adapt/`（目标会议/期刊文风适配规范）
  - `skills/experiment-necessity-check/`（反冗余实验必要性检查规则）

## 上游开源子 skill（50 个，全部保留原始许可与署名）

| 上游来源 | 许可证 | 包含子 skill |
|---|---|---|
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | MIT | `scientific-brainstorming`、`hypothesis-generation`、`scientific-critical-thinking`、`paper-lookup`、`literature-review`、`citation-management`、`markitdown`、`pyzotero`、`statistical-analysis`、`pydicom`、`imaging-data-commons`、`histolab`、`pathml`、`pyhealth`、`neurokit2`、`pytorch-lightning`、`transformers`、`scikit-learn`、`aeon`、`shap`、`scientific-visualization`、`markdown-mermaid-writing`、`matplotlib`、`seaborn`、`scientific-writing`、`peer-review`、`venue-templates`、`latex-posters`、`pptx-posters`、`scientific-slides` |
| [Aperivue/medsci-skills](https://github.com/Aperivue/medsci-skills) @ `60b50c3` | MIT | `verify-refs`、`analyze-stats`、`imaging-data`、`model-scaffold`、`model-selection`、`model-assessment`、`revise`、`self-review` |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) @ `773a529` | MIT | `ml-paper-writing`、`brainstorming-research-ideas`、`creative-thinking-for-research`、`segment-anything`、`clip`、`peft`、`ml-training-recipes`、`tensorboard`、`presenting-conference-talks` |
| [jaechang-hits/scicraft](https://github.com/jaechang-hits/scicraft) @ `65d6ceb` | CC BY 4.0 | `nnunet-segmentation`、`simpleitk-image-registration` |
| [googlecolab/google-colab-cli](https://github.com/googlecolab/google-colab-cli) 0.8.0 | Apache-2.0 | `colab-operator` |

## 署名声明（CC BY 4.0）
- `nnunet-segmentation` 与 `simpleitk-image-registration` 作者为 `jaechang-hits`，来源 `https://github.com/jaechang-hits/scicraft`，采用 CC BY 4.0（`https://creativecommons.org/licenses/by/4.0/`），保留原样未作修改。
- `references/venues/` 仅作摘要参考，投稿前务必打开目标会议/期刊官网核对最新规定。
