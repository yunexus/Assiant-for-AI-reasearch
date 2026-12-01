# 计算资源：本机 / Colab / 服务器

用户在阶段 0 选择在哪里跑实验，之后各阶段按选择执行。Colab 的具体命令以 `skills/colab-operator/SKILL.md`（Google 官方 Colab CLI 自带说明）为准。

## 阶段 0：先检测，再问

1. 运行只读检测（不开会话、不花计算单元）：
   ```
   python PIPELINE/scripts/check_compute.py --dir PROJ
   ```
   它会查：本机 NVIDIA 显卡（`nvidia-smi`）、`colab` 命令是否安装、是否已登录（`colab sessions`）、剩余计算单元（`colab usage`）、账号可用 GPU（读 Colab CLI 本地日志）。结果存 `PROJ/logs/compute_check.json`。
2. 把检测结果代入下面的问题问用户：

   > 训练准备在哪里跑？
   > **A. 本机 GPU**（检测到：……／未检测到）
   > **B. Colab**（已登录；剩余约 … 计算单元；可用 GPU：…）／（未安装或未登录）
   > **C. 实验室服务器 / 其他云**（请提供连接方式，不要提供密码）
   > **D. 混合**：小测试在本机或 Colab CPU 上跑，正式训练用 Colab GPU
   > **E. 还没定**（到阶段 6 训练前再问）

3. 选 B / D 时追问：**默认 GPU**（从可用列表里选）、**这篇论文最多花多少计算单元**、数据怎么传（上传 / 挂载 Drive）。
4. 写进 `research.yaml` 的 `compute` 段；检测摘要和用户的选择记进 `logs/decisions.md`。
5. 选 B / D 但 Colab 未安装或未登录：告诉用户怎么装（`uv tool install google-colab-cli`）或登录（见 colab-operator 的 Authentication 一节），**不要替用户登录或输入凭据**；在用户处理好之前按 E（未定）继续。

## 各阶段怎么跟着变

| 阶段 | 本机（local） | Colab（colab / mixed） | 服务器（server） |
|---|---|---|---|
| 3 实验方案 | 按显存（如 12GB）和可用时长估算实验量 | 按**计算单元预算**估算每组实验花费，写进"篇幅与算力预算"；超预算就删减实验 | 按用户给的配额估算 |
| 5 基线与方法 | 本机跑冒烟测试 | 冒烟测试用本机或 **Colab CPU**（`colab run script.py`，不加 `--gpu`，不扣 GPU 额度） | 服务器上冒烟测试 |
| 6 训练 | 本机训练 | 按下面的 **Colab 运行协议** | 用户授权后在服务器训练 |
| 7 评估 | 本机 | 本机或 Colab（同样走运行协议） | 服务器 |

`undecided`：阶段 3 先按"本机或最小 Colab GPU"两种情况各估一版；阶段 6 开始前必须让用户选定。

## Colab 运行协议（每次开 GPU 都要走）

### 1. 开机前向用户报告并等待同意
```
即将在 Colab 运行：实验 E2（主对比，3 个随机种子）
- GPU：A100（备选 T4）
- 预计时长：约 2.5 小时
- 预计花费：约 X 计算单元（依据：……）
- 本论文已花 / 预算：12.3 / 40 计算单元；当前余额 79.95
- 结果回传：日志和指标下载到 06_runs/E2/，checkpoint 下载到 06_runs/E2/ckpt/
是否开始？
```
- 预计花费按此前实际运行的花费推算；还没有记录时说明"首次运行，花费未知"，建议先用小规模试跑测速。
- **同意只对这一次运行有效**。用户说"之后都按这样跑"时，记进 `decisions.md`，并写明范围（哪些实验、单次最多花多少计算单元）。

### 2. 运行
- 记录开机前余额：`colab usage`。
- 短任务（预计不到 1 小时）：`colab run --gpu <GPU> train.py [参数]`，跑完自动释放机器。
- 长任务：`colab new -s <项目名-实验ID> --gpu <GPU>` → `colab install -s … -r requirements.txt` → `colab exec -s … -f train.py`；训练脚本要**定期保存 checkpoint 到 /content**，并定期用 `colab download` 取回本地，防止会话中断丢失进度。
- 数据：`upload` 方式时把数据打包后 `colab upload`；`drive` 方式需要用户本人在终端执行 `colab drivemount`（Claude 不能代做，只能提示）。
- 申请 GPU 报 400（没有配额）：改用 `fallback_gpu` 或 CPU，**先告诉用户再重试**。

### 3. 收尾（不可省）
- `colab download` 取回日志、指标、checkpoint 到 `06_runs/<实验ID>/`。
- `colab stop -s …` 关机（`colab run` 不加 `--keep` 时会自动关）。
- `colab sessions` 确认**没有残留会话**；记录关机后余额：`colab usage`。
- 实际花费 = 开机前余额 − 关机后余额，写进 run_log。
- 累计花费超过预算的 80%：停下来告诉用户，问是否追加预算或删减实验。

## run_log.md 格式（Colab 运行必须包含 GPU、计算单元、已关机）
```
| 日期 | 实验 ID | 平台 | GPU | 时长 | 计算单元（前→后 = 花费） | 用户同意 | 状态 | 结果路径 | 关机 |
|---|---|---|---|---|---|---|---|---|---|
| 2027-01-05 | E1-smoke | Colab | CPU | 6 min | 79.95→79.90 = 0.05 | 是（对话） | done | 06_runs/E1/ | 已关机 |
| 2027-01-06 | E2 | Colab | A100 | 2.4 h | 79.90→… | 是（对话） | done | 06_runs/E2/ | 已关机 |
```
本机运行：GPU 写显卡型号，计算单元一栏写"—"。

## 中途切换
用户说"改用 Colab""改回本机"等：更新 `research.yaml` 的 `compute`，记进 `decisions.md`；已有结果保留；从下一次运行开始按新平台执行。切换前后的结果混用时，在 `07_results/stats.md` 注明各结果的运行平台。

## 安全规则
- 不要在任何文件里写入密码、令牌或凭据；服务器只记录连接方式。
- Agent 不要交互式运行 `colab repl`、不带命令的 `colab ssh`、`colab auth`、`colab drivemount`（会挂起或误开计费机器），见 colab-operator 的说明。
- 并行跑多个任务时，用 `colab --config <临时状态文件>` 隔离会话状态。
- 每次结束都确认没有残留会话；闲置的 Colab 机器会持续扣计算单元。
