# Two resume bullets

Use these only for the local-simulation scope they describe. Do not turn the
simulated safety count or the small holdout into a real-robot or production
claim.

## English

- **Led product definition and release-regression design for an embodied-agent fault-recovery candidate.** Isolated an executed-but-lost primitive action receipt, kept the upstream replanning/operator-handoff path intact, and added a bounded read-only reconciliation rule that verifies request identity, receipt completeness, and state-version progression before resuming. In a frozen local RoboSuite Lift holdout (8 paired seeds), native automatic success under the injected fault rose from **0/8 to 8/8** while normal tasks remained **8/8 vs 8/8** and unknown receipts handed off **8/8 vs 8/8**; model/API cost was **$0**.
- **Built an offline evidence CLI and a locked live simulator adapter.** The tool replays raw episode events, separates agent claims from tool receipts and native scores, rejects duplicate submissions and unknown-state continuation, and recomputes paired reports from retained records. It ran offline without API keys and passed a clean live smoke. The runtime was reused from Uni-Robot-Agent without a fork; the failed P1.0 fixed-plan control and the resulting fresh-seed redesign are retained as evidence.

## 中文

- **主导具身 Agent 故障恢复候选的产品定义与发布回归设计。** 在 primitive 动作边界复现“动作已执行但回执丢失”，保留上游 replanning 与人工交接路径，只增加一条有界只读对账规则：请求身份、回执完整性、状态版本前进都一致才恢复原调用。冻结的本地 RoboSuite Lift 封存集（8 个配对 seed）中，注入故障下的原生自动成功率由 **0/8 提升到 8/8**，正常任务保持 **8/8 对 8/8**，未知回执两侧均 **8/8 交接**；模型与 API 成本为 **$0**。
- **实现离线证据 CLI 与锁定的现场仿真适配器。** 工具可从原始回合事件重放，区分 Agent 自报、工具回执和环境原生评分，拒绝重复提交与未知状态继续执行，并从保留记录重算配对报告；无 API Key 可离线运行，干净副本通过现场 smoke。运行时复用 Uni-Robot-Agent，未 fork；P1.0 固定坐标对照失败及随后换新 seed 的修订均保留为证据。

## Attribution

- **Owner-led judgment:** choose the narrow product question, require native
  scoring and explicit unknown-state stop, keep upstream as a thin
  dependency, approve the receipt rule, and require a fresh experiment after
  the P1.0 control failure.
- **AI-assisted implementation:** code, experiment scripts, report
  generation, documentation, and the demo.
- **Upstream reuse:** Uni-Robot-Agent execution/replanning/tools, RoboUse,
  robosuite, and MuJoCo. No claim of original replanning, native evaluation,
  or simulator engineering.
