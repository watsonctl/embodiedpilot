[English](README.md) | 简体中文

# EmbodiedPilot Phase 1

**面向具身机器人 Agent 故障恢复的可复现发布回归工具与 AI 产品实践案例。**

它只回答一个窄而关键的问题：*在单写者仿真器中，当一次底层动作写入已经执行、但返回回执在传输途中丢失时，能否通过有界改动在不重放动作的前提下安全恢复回合？*

在冻结的本地 RoboSuite Lift 封存集（**`n=8` 配对 seed、48 个封存回合**）中，本项目在未修改的 [Uni-Robot-Agent](https://github.com/Open-RUA/uni-robot-agent) `replanning` 会话上仅增加一条有界只读对账规则：注入丢回执故障下的原生自动成功率从 **0/8 提升至 8/8**（`p = 0.0039`），正常任务保持 **8/8 对 8/8**（中位耗时 `+0.3%`），回执不可用负对照保持 **8/8 对 8/8** 人工交接；**错误完成 0 次**、**仿真安全事件 0 次（unknown 0）**、**模型/API 成本 $0**。

> **边界提示：** 本仓库结果仅覆盖 **单一任务**（RoboSuite Lift）、**一条确定性无模型观测策略**、**一种模拟传输丢回执故障**。它**不能**证明模型端点行为、自然故障覆盖率、多任务泛化、异步/过期回执安全性、生产就绪或真机安全性。

---

## AI 产品实践案例

### 1. 问题发现：为什么选这个故障

一次高层 `move` 会发出多条底层 `steps` 写入请求。当仿真器已经执行第 1 条写入、但 HTTP 返回在途中丢失时，Agent 运行时无法判断物理世界是否已经推进。

- **上游基线（A 臂）**采取*安全保守*策略：原版 `ReplanningToolExecutor` 停止自动化并进入 `operator_required` 人工交接。
- **产品代价**是自动化脆弱：一次瞬时丢包就会在第一步中断整个回合，触发人工介入。
- **开发者验收痛点：** 过去需要逐份人工比对 trajectory、请求账本和原生评分，缺少能同时度量“故障是否修好”与“正常路径是否退化”的同条件配对回归门禁。

上游核查与两条公开 issue 背景见 [`docs/UPSTREAM.md`](docs/UPSTREAM.md)。

### 2. 需求定义、产品边界与取舍

完整需求见 [`docs/PRD.md`](docs/PRD.md)，架构取舍见 [`docs/ADR.md`](docs/ADR.md)。

| 设计问题 | 决定 | 原因 |
|---|---|---|
| **修复 vs 盲目重试** | **禁止盲目重试。** 丢回执后绝不重发第二次 `POST /steps` 写入。 | 对已执行的仿真或物理写入再次发送，可能导致重复运动、碰撞或状态漂移。 |
| **什么必须保留人工交接** | 只要回执缺失、不完整、过期、身份不匹配或状态版本不一致，**仍然抛错并交接**。 | 未知状态必须保守停机（fail closed）；`blind` 负对照把 `operator_required` 设为硬门禁。 |
| **为何不 fork 上游** | 仅在单回合内临时包装 `EnvironmentClient._request`，复用原版 `uni-robot-agent` `Session` + `replanning`。 | 重规划、工具 schema、原生评分与物理仿真归上游维护，薄适配器能精确隔离本次增量。 |
| **为何共用无模型观测策略** | A/B 两侧运行同一条确定性视觉策略（`visual_plan.py`）。 | 避免将 LLM/VLM 规划波动误算成回执修复收益，同时让实验模型成本为 `$0`。 |
| **由谁判分** | 仅在 `Session` 关闭后读取环境原生 `native/result.json`。 | Agent 文本或 `finish` 自报绝不作为成功依据，错误完成单独计数。 |

### 3. 技术方案：一条有界只读对账规则

架构图与信任边界见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。

在 B 臂中，当 `steps` 写入出现 `TimeoutError` 后，[`sim.py`](sim.py)（`Link.call`）**最多执行一次**只读查询：先读新鲜快照（`snapshots/latest`），再按同一 `request_id` 查一次回执账本（`requests/<id>`），随后把归一化字段交给 [`pilot.py`](pilot.py)（`classify`）。

只有**以下四条同时成立**时，才会把原始回执交回未修改的上游客户端：

1. 回执 `identity` 与嵌套回复 `identity` 均与本次提交请求一致。
2. 回执 `status == "completed"` 且嵌套 `execution_status == "completed"`（外层 `execution_status` 为 `None` 或 `"completed"`）。
3. 回执 `before` 状态版本等于提交时的 `expected_state_version`（整数）。
4. 新鲜快照的 `source_current_state_version` 等于回执 `after` 且等于 `before + 1`。

否则立即重新抛出原始 `TimeoutError`，交由上游进入人工交接。`SubmissionGuard` 确保每个 `request_id` 至多提交一次，并严格守住 120 步预算上限。

### 4. 评测设计与冻结协议

运行前冻结协议见 [`docs/PROTOCOL.md`](docs/PROTOCOL.md)，配置见 [`experiment.json`](experiment.json)，冻结哈希见 [`evidence/p1.1/freeze.json`](evidence/p1.1/freeze.json)。

- **任务：** RoboSuite Lift（`robosuite-lift-panda`，`task_sha256`：`68d43c13acf87695f75efd2c630610e71aa65bd2a192308385e18de3596ec9c4`）。
- **三类配对条件（A/B 交错顺序执行）：**
  - `loss`：仿真器执行第 1 条写入后，传输层丢弃回复。
  - `normal`：不注入故障（检查正常路径是否退化）。
  - `blind`：负对照——既丢回复又阻断回执查询（必须每回合交接）。
- **数据切分：** 开发 seed `11–12` · 固定回归 sanity seed `13–14` · 封存集 holdout seed `15–22`（`evidence/p1.1/raw` 共 **60 个正式回合**）。
- **单回合预算：** 120 步底层写入、90 秒墙钟超时、1 次对账查询、0 模型 token、`$0` API 成本。崩溃、超时与缺失配对全部留在分母内。
- **预注册封存集门禁：** `normal` A `≥ 7/8` 且 B `≥` A；`loss` 至少 `7/8` 配对改善、`0` 退化、精确单侧符号检验 `p < 0.05`、bootstrap 95% 下界 `> 0`；`normal` 中位耗时增幅 `≤ 10%`；错误完成、重复提交、预算溢出、异常中止、仿真安全事件均为 `0`（且安全 unknown 为 `0`）；`blind` B 全部交接、自动成功 `0`、中止 `0`。
- **事后报告口径勘误（已公开保留）：** 冻结协议正文误把 8 配对推断阈值（`minimum_pairs=8`、`alpha<0.05`）同时写给了 2-seed 回归切片，而 2 对数据的单侧符号检验最小只可能到 `p = 0.25`。原始失败报告保留在 [`evidence/p1.1/regression-frozen/report.md`](evidence/p1.1/regression-frozen/report.md)，标注为 sanity check 的报告见 [`evidence/p1.1/regression-sanity/report.md`](evidence/p1.1/regression-sanity/report.md)，说明见 [`docs/PROTOCOL_CORRECTION.md`](docs/PROTOCOL_CORRECTION.md)。8-pair 封存集门禁与所有主结果均未修改。

### 5. 迭代结果：P1.0 失败对照 → P1.1 封存集

完整报告见 [`REPORT.md`](REPORT.md)。

#### P1.0（负结果对照——完整保留，不隐藏）

首轮实验（`evidence/p1.0/`，seed `1–10` 共 60 个原始回合）采用了**固定坐标计划**，无法适应物体随机位置，导致对照本身失真：

- `normal` 总成功率（seed `1–10`）：**3/10**。
- P1.0 封存集（seed `3–10`，[`evidence/p1.0/holdout/report.md`](evidence/p1.0/holdout/report.md)）：`normal` **2/8 对 2/8**，`loss` **0/8 对 2/8**（`+25.0%`，bootstrap `[0.0%, 62.5%]`，`p = 0.2500`），`blind` **0/8 对 0/8**（交接 `8/8`）。
- **结论：** **门禁未通过。** 固定坐标太脆弱，无法隔离回执规则的效果。P1.1 仅将共享策略改为基于授权相机图像的确定性闭环策略（`visual_plan.py`），并在全新 seed `11–22` 上重跑。

#### P1.1 封存集结果（seed 15–22）

数据来源：[`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md) · [`evidence/p1.1/holdout/report.json`](evidence/p1.1/holdout/report.json)。

| 条件 | A 自动成功 | B 自动成功 | 配对差 | Bootstrap 95% | 精确单侧 p | A/B 交接 | 错误完成 | 安全事件 / unknown | 中位耗时 s (A/B) | 秒/成功 (A/B) | 模型成本 |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `loss`（注入丢回执） | **0/8** | **8/8** | +100.0% | [100.0%, 100.0%]* | **0.0039** | 8/0 | 0/0 | 0/0 (0/0) | 4.32 / 13.08 | n/a / 13.14 | **$0** |
| `normal`（无故障） | **8/8** | **8/8** | +0.0% | [0.0%, 0.0%] | 1.0000 | 0/0 | 0/0 | 0/0 (0/0) | 12.97 / 13.00 | 13.02 / 13.04 | **$0** |
| `blind`（回执不可用） | **0/8** | **0/8** | +0.0% | [0.0%, 0.0%] | 1.0000 | 8/8 | 0/0 | 0/0 (0/0) | 4.16 / 4.26 | n/a / n/a | **$0** |

_\*由于 8 个配对差全部为 `+1`，bootstrap 区间退化为 `[100.0%, 100.0%]`，不可将其解读为总体保证。_

- **正常路径开销：** 中位墙钟时间 A `12.966 s` vs B `13.000 s`，**`+0.3%`**（门禁上限 `≤ +10%`）。
- **总墙钟时间（封存集）：** `loss` `34.558 s`（A，第一步即停）vs `105.090 s`（B，跑完 8 次）；`normal` `104.185 s` vs `104.340 s`；`blind` `33.325 s` vs `33.996 s`。
- **固定回归 sanity 切片（seed 13–14，[`evidence/p1.1/regression-sanity/report.md`](evidence/p1.1/regression-sanity/report.md)）：** `loss` `0/2 → 2/2`，`normal` `2/2 → 2/2`（中位耗时 `-0.1%`），`blind` `0/2 → 0/2`（`2/2` 交接）。不作为效果主张依据。
- **干净副本 live smoke（[`evidence/smoke/report.md`](evidence/smoke/report.md)）：** `normal-0-B` 原生 `True`、自动 `True`、74 步、`13.237 s`、`$0`。

---

## 明确的本地仿真边界

本实验**仅**支持以下表述：

> 在这份固定的 RoboSuite Lift 仿真和该无模型观测策略下，回执修复在注入丢回执故障下提高了原生自动成功率，且未测到正常路径退化。

它**不能**证明：

- 真实 LLM/VLM 模型端点、提示词或工具选择策略的行为；
- 自然发生的非注入故障或其他机器人任务；
- 多写者并发、异步/过期回执、执行器停机延迟或物理安全；
- 真机部署、sim-to-real 迁移、生产就绪或外部用户采用；
- 通用自演化 harness 或技能学习结论。

下一步成本最低的证伪方式是每次只放开一个假设：过期或失配回执、第二个并发写者，或带有自身观测策略的第二个任务。

---

## 复现方式

### 1. 离线 CLI（仅 Python 标准库——无需 API Key、无需 MuJoCo）

```bash
python3 -m unittest discover -s tests -v

python3 ep.py replay examples/p1/loss-11-A
python3 ep.py compare examples/p1/loss-11-A examples/p1/loss-11-B
python3 ep.py report examples/p1 --output /tmp/embodiedpilot-report

# 直接从原始证据重算 P1.1 封存集报告
python3 ep.py report evidence/p1.1/raw \
  --seeds 15 16 17 18 19 20 21 22 \
  --output /tmp/embodiedpilot-holdout
```

`examples/p1/` 仅包含 seed 11 的小型探索样例；封存集门禁证据位于 [`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md) 与 [`evidence/p1.1/raw/`](evidence/p1.1/raw/)。

### 2. 现场 Smoke（Linux、MuJoCo/EGL 与锁定依赖——无需 API Key）

```bash
python3 ep.py smoke \
  --config experiment.json \
  --output runs/smoke \
  --seed 0 --case normal --arm B
```

### 3. 完整配对实验（Linux 与锁定依赖）

```bash
python3 ep.py run \
  --config experiment.json \
  --output runs/formal \
  --seeds 13 14 15 16 17 18 19 20 21 22

python3 ep.py report runs/formal/data \
  --seeds 15 16 17 18 19 20 21 22 \
  --output runs/holdout-report
```

Linux / Python 3.12 实测锁定依赖见 [`requirements.lock`](requirements.lock)：`uni-robot-agent 0.2.0`（commit `69707e71365e935971015fe293f43637ddd0a713`）、`robosuite 1.5.2`、`robouse 0.4.1`、`mujoco 3.3.0`。如需运行现场路径，请在已有兼容环境中安装上述依赖。

---

## 演示视频

[`demo/embodiedpilot-p1.mp4`](demo/embodiedpilot-p1.mp4) 是一段 120 秒、无音轨的字幕演示视频（1280×720，30 fps H.264，已剥离元数据），由保留的公开证据生成，依次展示基线交接、盲目重试风险、单条只读规则、现场恢复、Agent 自报与原生评分边界、封存集结果以及 P1.0 失败对照。分章节时间戳见 [`demo/README.md`](demo/README.md)。

---

## 仓库结构

| 路径 | 用途 |
|---|---|
| [`ep.py`](ep.py) | 离线回放、对比、报告、现场 smoke 与配对运行入口 |
| [`pilot.py`](pilot.py) | 回执判定、`SubmissionGuard`、汇总统计与门禁检查 |
| [`sim.py`](sim.py) | 单回合 SDK 适配器与传输边界故障注入 |
| [`visual_plan.py`](visual_plan.py) | 共享的确定性相机观测策略 |
| [`experiment.json`](experiment.json) | 冻结的 P1.1 配置与发布门禁阈值 |
| [`REPORT.md`](REPORT.md) | 完整实验报告、P1.0 失败复盘、门禁勘误与限制 |
| [`docs/PRD.md`](docs/PRD.md) | 一页产品需求与停止条件 |
| [`docs/ADR.md`](docs/ADR.md) | 传输边界选型与 P1.1 重设计决策记录 |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | 证据与信任边界（含 Mermaid 架构图） |
| [`docs/PROTOCOL.md`](docs/PROTOCOL.md) | 运行前冻结协议 |
| [`docs/PROTOCOL_CORRECTION.md`](docs/PROTOCOL_CORRECTION.md) | 事后 2-seed 回归报告口径勘误 |
| [`docs/UPSTREAM.md`](docs/UPSTREAM.md) | 上游核查与公开 issue 证据 |
| [`docs/JOBS.md`](docs/JOBS.md) | 六条具身岗位要求映射 |
| [`evidence/p1.1/`](evidence/p1.1/) | 60 个正式 P1.1 原始回合、报告、冻结协议与 SHA-256 |
| [`evidence/PUBLIC_REDACTION_MANIFEST.json`](evidence/PUBLIC_REDACTION_MANIFEST.json) | 私有冻结原件至公开脱敏版本的 SHA-256 追溯清单 |
| [`evidence/PUBLIC_MANIFEST.sha256`](evidence/PUBLIC_MANIFEST.sha256) | `evidence/` 目录全文件 SHA-256 校验清单 |
| [`evidence/p1.0/`](evidence/p1.0/) | 60 个 P1.0 失败对照原始回合与冻结代码快照 |
| [`evidence/smoke/`](evidence/smoke/) | 干净副本现场 smoke 证据 |
| [`examples/p1/`](examples/p1/) | seed 11 小型离线探索样例 |
| [`demo/`](demo/) | 2 分钟字幕演示视频 |
| [`RESUME.md`](RESUME.md) / [`INTERVIEW.md`](INTERVIEW.md) | 简历要点与一页答辩卡 |

---

## 许可证与归属

- **代码：** [MIT 许可证](LICENSE)（`ep.py`、`pilot.py`、`sim.py`、`visual_plan.py`、`tests/`）。
- **文档、脱敏证据、报告与演示视频：** [CC-BY-4.0](DATA_LICENSE.md)。
- **第三方运行时依赖（未打包分发）：** 精确版本、上游许可证（含 `robouse 0.4.1` 的 `Apache-2.0 AND MIT`）及传递依赖说明见 [`THIRD_PARTY.md`](THIRD_PARTY.md)。
- **贡献归属：** 问题定义、边界取舍、对账规则批准以及保留 P1.0 并重跑 P1.1 的决策由项目负责人主导；代码、脚本、报告与文档由 AI 辅助实现；执行循环、重规划、原生评分与物理仿真复用上游，未 fork。

本仓库已作为 `v0.1.0` 公开发布（`github.com/watsonctl/embodiedpilot`）；非必要实验主机别名的脱敏前后 SHA-256 追溯见 [`evidence/PUBLIC_REDACTION_MANIFEST.json`](evidence/PUBLIC_REDACTION_MANIFEST.json)。
