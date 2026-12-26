# G0 · 上游核查与可复现缺口

核查日为 2026-12-17。选定 **故障回放与发布回归**。单独做丢回执重试、重规划统计或版本比较都会与已有能力重合。可检验的增量是把一次具体的 RoboUse 故障固定成同条件对照，逐条说明动作是否生效、为何可以继续或必须停、版本是否修好、正常任务有无退化。主张限于本项目集成和判据，不主张算法首创。若上游在同条件下已能恢复且无退化，撤回该故障的恢复增益主张。

## 固定版本与复现入口

逐仓查询 GitHub REST 的 `releases/latest`、`tags`、`commits/main`，与本地 `git rev-parse HEAD` 比对。两处固定 checkout 和查询时 main 一致，未改动上游。下文 U、R 路径均相对相应固定提交。

|项目|发布与本地版本|开发者入口和维护边界|
|---|---|---|
|U · Uni-Robot-Agent，MIT|[最新 release v0.2.0](https://github.com/Open-RUA/uni-robot-agent/releases/tag/v0.2.0) 于 2026-11-11 发布，`f7e3a13c1031d2c74e7d2bb78dc942006af59b26`。[本地与 main](https://github.com/Open-RUA/uni-robot-agent/tree/69707e71365e935971015fe293f43637ddd0a713) 为 12-16 的 `69707e71365e935971015fe293f43637ddd0a713`。|[上手指南](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/docs/getting-started.md) 支持 `uni-robot-agent run --integration robouse --env-url …` 连接独立环境，已有结果可离线读。接管模型、调度、环境协议会增加维护成本，保持这些职责在 U。|
|R · SenseNova-RoboRSI，Apache-2.0|[latest](https://api.github.com/repos/OpenSenseNova/SenseNova-RoboRSI/releases/latest) 返回 404，[tags](https://api.github.com/repos/OpenSenseNova/SenseNova-RoboRSI/tags) 为空。采用 [12-04 的 main](https://github.com/OpenSenseNova/SenseNova-RoboRSI/tree/d703fea7d7fac320b3996197b436358608d3a931) `d703fea7d7fac320b3996197b436358608d3a931`。权重发布日期与代码 release 分开。|[上手指南](https://github.com/OpenSenseNova/SenseNova-RoboRSI/blob/d703fea7d7fac320b3996197b436358608d3a931/docs/getting-started.md) 以 `bench eval` 跑 hold agent，预期可得到原生失败。完整复现需 registry、资产与镜像或已有 HTTP 服务。其 benchmark 协议和运行证明由 R 维护，本项目不引入。|

## 能力归属

|处理|机制与证据|验证边界|
|---|---|---|
|复用|U [架构](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/docs/architecture.md) 与 [release 架构](https://github.com/Open-RUA/uni-robot-agent/blob/v0.2.0/docs/architecture.md) 均区分工具执行、Agent 完成、环境成功。U `uni_robot_agent/tools/episode.py` 的 finish 提交声明，`integrations/robouse/environment/adapter.py` 的 finish 路径读取原生 success。下列 U 包路径省略 `uni_robot_agent/`。|Phase 0 三次 Lift 原生成功只覆盖 seed 0。原生结果归评测侧，不能作为运行中决策输入。|
|复用|U [client.py L173–257](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/uni_robot_agent/services/environment/client.py#L173-L257) 通过请求身份只读对账，未知时阻止新写入。[prepared_episode.py L210–235](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/uni_robot_agent/integrations/prepared_episode.py#L210-L235) 在 finalize 对账。|源码确认，不能由收尾对账推导中途自动续跑。可证伪试验为动作中途丢响应，保留原生推荐恢复，检查下一步是否继续及原生结果。|
|复用|U [execution/replanning.py](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/uni_robot_agent/execution/replanning.py) 取消队列、要求读取失败和新观测，必要时 `operator_required`。硬件交接见 `docs/piper-x-operator-handoff.md`。|下方实测显式重规划报告与 CPU 误交接。真机流程仅阅读。上述 client、prepared_episode 和 replanning 三个文件与 v0.2.0 的 Git diff 为空。|
|适配|U [artifacts/records.py L68](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/uni_robot_agent/artifacts/records.py#L68) 与 [telemetry/replanning.py](https://github.com/Open-RUA/uni-robot-agent/blob/69707e71365e935971015fe293f43637ddd0a713/uni_robot_agent/telemetry/replanning.py) 已按 session、失败 job 关联轨迹，统计 ready、unresolved 和人工阻塞。|main 相对 v0.2.0 新增，见 U `CHANGELOG.md` Unreleased。不能把 ready 比例用作任务成功率。|
|不做|R [丢回执测试](https://github.com/OpenSenseNova/SenseNova-RoboRSI/blob/d703fea7d7fac320b3996197b436358608d3a931/tests/unit_tests/roborsi/evaluation/test_benchmark_replay.py) 和 `roborsi/evaluation/benchmark_client.py` 已覆盖截断、断连、错误状态、相同请求 ID 重试、再次失败后停止。|本地跑通假服务测试。同一请求发送两次对应一次原生动作，依赖 R 的去重语义，不能照搬成 U 新动作重发。|
|不做|R [评测入口](https://github.com/OpenSenseNova/SenseNova-RoboRSI/blob/d703fea7d7fac320b3996197b436358608d3a931/docs/evaluation.md) 包含批量恢复、轨迹报告和 `bench compare`。`roborsi/evaluation/store.py:526` 核可比性再返回分差与成功变化。|本地跑通存储与比较相关测试。未跑跨框架同条件机器人对照。|
|不做|R [README 的 RSI 段落](https://github.com/OpenSenseNova/SenseNova-RoboRSI/blob/d703fea7d7fac320b3996197b436358608d3a931/README.md#rsi-modelharness-co-evolution) 已提出固定参数改 Harness、筛轨迹训练、同条件复测。另有 `docs/icl.md` 和 `tests/unit_tests/roborsi/components/icl/test_workspace_lifecycle.py`。|方法主张及可查测试，未验证论文收益、训练与自动演化。仅借鉴离线提出小改动、人工审阅、再验证。|
|原创（项目内）|以 U 的动作身份、授权观测、预算和原生结果构造可回查的故障回归样例，将故障与正常对照连接到同一次发布判断。|G0 仅定义待验证贡献。上游能力和以下核查不计为产品增益，效果以本仓回合记录为准。|

## 证据一 · 正常任务也会有未闭合的观察要求

在带有私有 Phase 0 证据和 U 的开发工作区，使用已安装固定 U 的解释器执行。公开样例不依赖这批数据。

```python
from uni_robot_agent.artifacts.records import RunRecord
for n in (2, 3, 4):
    r = RunRecord.open(f"experiments/baseline/run-{n:03d}/harness")
    print(n, r.result["task_success"], r.replan_summary())
```

|运行|Harness task_success|ready|unresolved|operator_required|
|---|---|---:|---:|---:|
|002|true|1|1|0|
|003|true|2|0|0|
|004|true|1|1|0|

三次 unmatched_ready 与 unlinked_reports 均为 0。run-004 的 `harness/trajectory.jsonl` 第 57 行 move 报 `max_steps`，部分执行且确认停下。第 72 行 capture_scene 以相同 `failed_job_id=160aa70aed73` 报 ready。第 149 行另一个 move 报 `native_end` 并要求观察，此后没有配对 ready。该回合 `native/result.json` 仍为成功。可确认实际有重规划事件，无法由缺失的顶层 execution_mode 或现有事件断言是哪次恢复导致了成功。把所有 unresolved 直接当失败会误判 002 和 004。

## 证据二 · 已有公开问题与模拟复现

[U #63](https://github.com/Open-RUA/uni-robot-agent/issues/63)（2026-12-15，核查时 open）报告 Hybrid 首次观测失败、未发动作却被要求人工介入。U `tools/hybrid/runner.py:59` 在预测前抓图，`tools/hybrid/provider.py:97` 将未执行标记放入 execution 子对象，`execution/replanning.py:39` 的通用回退只看 typed action 或顶层标记。下例在固定 main 上实测，使用真实 HybridTools、ActorRunner 和 ReplanTracker，替换设备及 actor，不运行完整调度或模型。输出为 `no_execution=True`、`execution_uncertain=False`、`operator_required`。这是可复现的判定冲突，不能把所有零计数都当成未执行。

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
from unittest.mock import Mock
from uni_robot_agent.tools.hybrid.provider import HybridTools
from uni_robot_agent.execution.replanning import action_outcome, ReplanTracker

with TemporaryDirectory() as d:
    env = NS(uncertain=False, capture=Mock(side_effect=TimeoutError("first capture")))
    ep = NS(env=env, output=Path(d), require_active=lambda: None, storage_errors={},
            latest_snapshot=None, remaining_steps=10,
            state=NS(model_dump=lambda **kw: {"arms": {}, "metadata": {}}))
    cap = NS(max_actions=1, default_actions=1, default_max_chunks=1)
    binding = NS(action_horizon=1, capabilities=cap, validate_scope=lambda *_: None)
    actor = Mock()
    tool = HybridTools(ep, actor=actor, binding=binding, reviewer=None)
    out = tool.actor_act(instruction="lift", active_groups=["arm"])
    env.capture.assert_called_once()
    actor.predict.assert_not_called()
    assert out.extra["execution"]["no_execution"] and "TimeoutError" in out.error
    tracker = ReplanTracker(["capture_scene"])
    tracker.begin("episode", "j", out, action_outcome(out), [], result_read=True)
    print(out.extra["execution"], out.extra["replan"]["phase"])
```

[U #65](https://github.com/Open-RUA/uni-robot-agent/issues/65)（2026-12-16，核查时 open）报告保护停机后无法线上恢复，后续静止观测也不能补足当时缺失的证据。报告者改过 Piper-X 部署，明确未在未修改的 main 复现。两条 issue 说明异常判定和交接确有困惑，均不能充当 Lift 丢回执的自然失败、需求访谈或本产品用户验证。

## 证据三 · R 的传输和比较测试

在 R 固定源码根目录，以已有 Python 3.12.12、pytest 执行。使用本地测试服务，不调用模型。

```sh
PYTHONPATH=. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B -m pytest -p no:cacheprovider -q \
  tests/unit_tests/roborsi/evaluation/test_benchmark_replay.py \
  tests/unit_tests/roborsi/evaluation/test_store.py
```

实测 19 passed，4.44 s。有 1 条 pytest 配置警告，禁用插件自动加载后未识别 timeout 配置，不能据此证明测试超时保护有效。未安装新依赖，未运行 R 的模型、镜像或原生机器人任务。
