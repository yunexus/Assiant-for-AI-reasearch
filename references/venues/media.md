# Medical Image Analysis（MedIA）档案

- **核对状态**：⚠️ **作者指南尚未核对**（2026-11-29 尝试时 ScienceDirect 要求人机验证，自动工具无法读取）。
- **官方来源**：
  - 作者指南（Guide for Authors）：https://www.sciencedirect.com/journal/medical-image-analysis/publish/guide-for-authors
  - 期刊主页：https://shop.elsevier.com/journals/medical-image-analysis/1361-8415 （已读）

## 已从官方期刊主页确认（2026-11-29）
- MICCAI 学会的官方期刊。
- 范围：利用生物医学图像数据的算法与策略的开发和实现；模态涵盖 MR、超声、CT、核医学、X 光、光学 / 共聚焦显微、视频与距离数据；问题包括分割、配准、可视化、特征提取、影像引导手术、统计形状分析、计算解剖 / 生理。
- 定位为发表对图像处理基础科学有贡献的高质量原创论文。
- 出版方 Elsevier，本包 `skills/venue-templates/assets/journals/` 里有 Elsevier 的 `elsarticle` LaTeX 模板可用（是否为本刊推荐格式需核对作者指南）。

## 必须由你在浏览器里核对的项目
打开上面的作者指南链接（完成人机验证），逐项确认后填进项目的 `venue_profile.md`：
- [ ] 文章类型与篇幅限制（字数 / 页数 / 图表数）
- [ ] 投稿格式（是否要求 elsarticle、单栏审稿版）
- [ ] 评审方式（单盲 / 双盲）与匿名化
- [ ] 摘要字数、关键词数、Highlights（条数和字符数）、图形摘要是否必需
- [ ] 必需声明：利益冲突、CRediT 作者贡献、数据可用性、伦理、生成式 AI 使用声明
- [ ] 参考文献格式
- [ ] 预印本政策；从 MICCAI 论文扩展投稿的要求（新增内容比例等）
- [ ] 补充材料规定
- [ ] 投稿系统

也可以把作者指南页面另存为 PDF / 文本放进项目，让 Claude 读取后填写。

## 对本流程的影响（待核对后补全）
| 阶段 | 怎么调整 |
|---|---|
| 1 选题 | 偏方法与基础贡献；作为 MICCAI 官方期刊，常见路径是 MICCAI 论文的扩展版 |
| 3 实验方案 | 期刊版通常需要比会议版更充分的验证；具体要求以作者指南和近期论文为准 |
| 9 写作 | 用 `journal-adapt` 拿近期 MedIA 论文做语料，调整写法 |
