# 目标期刊 / 会议适配

目标 venue 影响的不只是排版：选题定位、实验量、写法、投稿清单都跟着变。适配分三层，**官网规定优先于一切**。

| 层 | 内容 | 来源 | 用在 |
|---|---|---|---|
| 1 硬性规定 | 模板、页数、匿名化、补充材料、必填声明、截止日期 | **官网作者指南 / 征稿**（每次核对并记日期） | 阶段 0、3、9、10 |
| 2 审稿偏好 | 方法 vs 应用、验证要多充分、常见拒稿原因 | 官网范围说明 + `references/venues/<venue>.md` + `ai-paper-standards.md` | 阶段 1、3 |
| 3 写作风格 | 引言怎么起、贡献怎么写、方法和结果的组织方式、用词 | **目标 venue 近期论文语料** → `journal-adapt` | 阶段 9 |

## 官网核对规则（不可省）
1. 档案库 `references/venues/` 只是起点，里面每条都带来源链接和核对日期。**档案日期超过 3 个月，或进入投稿前阶段（10），必须重新打开官网核对。**
2. 核对时打开官网原页面，逐条比对；有变化就以官网为准，更新项目的 `venue_profile.md`，并在 `logs/decisions.md` 记一笔。
3. 每条规定都写：内容、来源链接、核对日期。官网没写的写"官网未写明"，**不要凭记忆补**。
4. 官网页面之间互相矛盾时（如 JBHI 的投稿系统），两种说法都记下，标"矛盾，以投稿系统实际为准"，并提醒用户。
5. 官网拒绝自动抓取或要求人机验证时：**不要设法绕过**。请用户在浏览器里打开（或另存为 PDF / 文本放进项目），再读取。
6. 档案库没有的 venue：按 `templates/venue_profile_template.md` 的栏目，从该 venue 官网作者指南逐项填写。

## 各阶段怎么做

### 阶段 0：建立 `venue_profile.md`
1. 读 `research.yaml` 的 `target_venues`；有多个时和用户确定主投（其余为备投）。
2. 从 `templates/venue_profile_template.md` 复制到 `PROJ/venue_profile.md`。
3. 有档案的 venue：以 `references/venues/<venue>.md` 为底稿；**打开官网复核**后填写，写上核对日期。
4. 把截止日期（如 MICCAI 的投稿意向截止、MIDL 的摘要注册截止）写进 `logs/decisions.md`，并提醒用户。

### 阶段 1：定位
- 按 profile 的"范围与定位"判断 idea 是否合适（例：TMI 不收成熟方法的应用；MICCAI 区分方法类和应用类；MIDL 有不要求方法新颖性的验证赛道）。

### 阶段 3：按篇幅和规定裁剪实验
- 会议（MICCAI 8+2 页，补充材料不能放额外结果）：所有必要实验都要放得进正文 → 只保留支撑核心主张的实验，配合 `experiment-necessity-check`。
- 期刊（TMI 首投 ≤10 页含参考文献；JBHI ≤14 页且只有一轮大修）：首投就把关键验证做足。
- 在 `experiment_plan.md` 中写一节"篇幅预算"：每个实验占用的图表 / 版面。

### 阶段 9：写作 → 风格适配
1. 用 venue 官方模板起稿（路径或下载链接见 profile）；`ml-paper-writing`（会议）/ `scientific-writing`（期刊）写初稿。
2. **风格适配**用 `skills/journal-adapt`：
   - 语料：用户提供 10–20 篇目标 venue **近 2–3 年**的论文（PDF 或 Markdown），最好与本课题相近；可另加 MICCAI / TMI 高质量论文作次级语料。
   - 基础规则选 `ml_cv_nlp`（AI 方法论文）。
   - 先生成 `dynamic_writing_skill.md` 给用户审，再逐节修改；**不改数字、公式、引用**。
   - 产物放 `09_paper/style/`，并写 `09_paper/style_adaptation.md`：用了哪些语料、主要规则、用户的取舍。
   - 用户不提供语料时：在 `style_adaptation.md` 写明"未做语料适配"及原因，只按 profile 和 `ai-paper-standards.md` 调整。
3. 每写完一节，对照 profile 检查篇幅、摘要字数、关键词、必填声明。

### 阶段 10：投稿前按官网再核一次
1. **重新打开官网**核对 profile 中的每条硬性规定（这一步不能沿用阶段 0 的结果），更新核对日期。
2. 由 profile 生成 `submission_checklist.md`，逐项打勾：模板未改、页数、匿名化（双盲时）、补充材料类型、摘要字数、关键词、必填声明、AI 使用披露、作者信息 / ORCID、截止日期与时区。
3. 清单首行写：官网核对日期与链接。

## 改投（被拒后换 venue）
换 venue 时重新执行阶段 0 的 profile 步骤，再按新 profile 回到阶段 9（必要时阶段 3）调整篇幅、模板和风格；`journal-adapt` 用新 venue 的语料重新生成写作规则。
