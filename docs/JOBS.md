# 从六条官方招聘要求反推作品证据

2026-12-17 逐条核对企业招聘页正文。国内页面未标明职位发布日期，仅确认核对日仍有完整职责。海外岗位的首发和更新日期取自企业 Greenhouse 招聘接口，按源站时区记录。样本按职责选取，不估算市场规模或增长率。

最值得演示的是一次版本验收。让面试官挑一个失败回合，指出谁报告了完成、环境怎样判分、改动影响了哪些任务，以及证据是否足以支持发布。这个过程同时检验产品取舍、实现能力和对实验边界的把握。

| 岗位及来源 | 招聘方要求 | 在 EmbodiedPilot 中的决定 | 可检查的证据 |
|---|---|---|---|
| 星海图 · [解决方案高级经理](https://www.galaxea-ai.com/zh/jobs.html#:~:text=解决方案高级经理) · 厦门，职位 25 | 从场景需求和软硬件选型推进到验收交付，控制质量与成本 | 把工程现场的验收经验用于定义仿真交付条件，事先说明什么算成功、什么必须停下、何时不应发布 | [一页需求](PRD.md)和[实验协议](PROTOCOL.md)中能否找到拒收条件 |
| 星海图 · [测试开发高级工程师](https://www.galaxea-ai.com/zh/jobs.html#:~:text=测试开发高级工程师) · 苏州，职位 23 | 将重复场景自动化，处理重试、停止和异常，关联版本、日志、判定和报告 | 用可重复运行的命令保留失败证据，让开发者能复查两版差异 | 从[运行入口](../README.md)复算[比较报告](../REPORT.md)，核对异常是否仍在分母内 |
| 宇树 · [具身智能算法工程师](https://www.unitree.com/cn/careers#:~:text=Harness%20Engineering) · 杭州，职位 2128063347680083968 | Agent 执行循环、工具调度、异常恢复、监控与评估 | 复用上游运行时，限定新增逻辑能看到哪些观测，明确何时禁止重发 | 对照[架构取舍](ADR.md)和[决策代码](../pilot.py)，检查状态未知分支 |
| Apptronik · [Senior Product Manager - Simulation](https://job-boards.greenhouse.io/apptronik/jobs/6007496004) · [首发 05-27，更新 12-10](https://boards-api.greenhouse.io/v1/boards/apptronik/jobs/6007496004) | 按客户价值与可行性安排场景，方便开发者创建、修改和分析测试 | 先验证单类故障的开发者操作流程，将离线诊断与现场仿真分开 | 按[使用说明](../README.md)运行两条路径，说明各自能证明什么 |
| Maven Robotics · [Evaluation Engineer](https://job-boards.greenhouse.io/mavenrobotics/jobs/5456483008) · [首发 10-19，更新 10-29](https://boards-api.greenhouse.io/v1/boards/mavenrobotics/jobs/5456483008) | 定义任务成功、失败分类和基准协议，自动比较版本、回放故障、识别退化 | 分开记录 Agent 自报和原生结果，配对比较正常与受扰回合 | 逐项核对[预设口径](PROTOCOL.md)与[实际结果](../REPORT.md)，解释样本能排除多大的退化 |
| Waymo · [2027 Summer Intern, PhD, Research, VLM Harnesses for AV Planning](https://careers.withwaymo.com/jobs?gh_jid=8301854) · [首发 10-19，更新 12-07](https://boards-api.greenhouse.io/v1/boards/waymo/jobs/8301854) | 在闭环仿真中评估并迭代 VLM Harness，要求有使用编程 Agent 辅助研究的经验 | 把产品假设、停止规则与 AI 辅助实现分开审查，借用闭环评估方法 | 从[仿真适配代码](../sim.py)追到[报告](../REPORT.md)，演示如何检查 AI 辅助编写的决策逻辑是否能读取评测真值 |

星海图两岗在同一页，若浏览器未定位，可按岗位名查找。Maven 的接口中自定义字段 `metadata` 存在与岗位标题不一致的描述，本表采用申请页和 `content` 一致的评测职责。海外日期均为 2026 年。Waymo 是自动驾驶博士实习岗，仅对照研究方法与 AI Coding 要求。

**对 2027 年的判断**　若团队继续把机器人演示推进到重复交付，能解释一次失败、用相同条件复验修复并给出停止依据，可能比只展示成功视频更有说服力。六条岗位无法证明招聘偏好已发生变化，也无法证明客户会购买某种故障工具。作品能展示仿真验收方法，真机交付、模型训练、自动驾驶研究和独立用户验证均需另举证。
