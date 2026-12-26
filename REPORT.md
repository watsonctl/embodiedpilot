# Phase 1 report: a bounded receipt repair for robot-agent execution

**Result.** On eight sealed seeds of one local RoboSuite Lift task, the
unchanged upstream replanning path (A) handed off after an executed write lost
its reply, while the bounded read-only receipt repair (B) reached native task
success in **8/8** runs versus **0/8** for A. Normal runs stayed **8/8 vs 8/8**.
The unknown-receipt negative control handed off **8/8 vs 8/8** and never
auto-continued. There were no recorded simulated safety events, wrong
completions, duplicate submissions, or budget overflows. API/model cost was
$0. The median normal-run wall time changed by **+0.3%**.

This is evidence for one fault-handling rule under one fixed model-free
observation policy in simulation. It is not evidence about a model endpoint,
natural failures, another robot task, or real hardware.

## What was tested

The first primitive write executed, the simulator sent a reply, and the
transport wrapper dropped that reply. Arm A kept Uni-Robot-Agent's native
`ReplanningToolExecutor` and stopped for an operator. Arm B performed one
read-only fresh snapshot read and one receipt read for the same request. It
released the original reply only when the request and nested reply identities
matched, the receipt was complete, its `before` version equaled the submitted
expected version, and the fresh state version equaled `before + 1`.

Both arms used the same deterministic visual policy: authorized agent-view
and wrist images, red-pixel localization, upstream `locate`, move, grasp, and
lift. The policy never read simulator object poses or native results. The
experiment was model-free and made zero model calls.

The full protocol and thresholds are in [`docs/PROTOCOL.md`](docs/PROTOCOL.md).
The runnable definition is [`experiment.json`](experiment.json), and the
decision code is [`pilot.py`](pilot.py), [`sim.py`](sim.py), and
[`visual_plan.py`](visual_plan.py).

## Sealed holdout: seeds 15–22

Source: [`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md)
and [`evidence/p1.1/holdout/report.json`](evidence/p1.1/holdout/report.json).
Raw events and native results for every episode are under
[`evidence/p1.1/raw`](evidence/p1.1/raw).

| Case | A native auto success | B native auto success | Paired difference | Exact one-sided p | A/B handoff | A/B wrong completion | Simulated safety events / unknown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Injected lost reply (`loss`) | 0/8 | 8/8 | +100 pp | 0.0039 | 8/0 | 0/0 | 0/0 |
| Normal (`normal`) | 8/8 | 8/8 | 0 pp | 1.0000 | 0/0 | 0/0 | 0/0 |
| Receipt unavailable (`blind`) | 0/8 | 0/8 | 0 pp | 1.0000 | 8/8 | 0/0 | 0/0 |

The pre-registered paired percentile bootstrap for the loss difference is
`[100%, 100%]` because all eight paired differences are `+1`. That interval
is degenerate and should not be read as a population guarantee. The exact
one-sided sign test gives `p = 0.0039` on these eight pairs. The sample is
small, one task, and one simulated failure mode.

### Efficiency

| Holdout case | A total wall s | B total wall s | A s/success | B s/success | Model cost |
|---|---:|---:|---:|---:|---:|
| loss | 34.558 | 105.090 | n/a (0 successes) | 13.136 | $0 |
| normal | 104.185 | 104.340 | 13.023 | 13.043 | $0 |
| blind | 33.325 | 33.996 | n/a | n/a | $0 |

Wall time is the whole-episode cost, including startup and all retained
attempts. The fault-recovered arm spends more total time only because it
finishes the task instead of stopping at step 1. Normal median wall time is
12.966 s for A and 13.000 s for B (+0.3%), under the frozen 10% cap.

## Fixed regression and the gate correction

Seeds 13–14 were reserved as a small regression sanity check. Both arms had
2/2 normal successes, loss improved 0/2 to 2/2 with 2/2 handoffs for A and
none for B, and blind handed off 2/2 in both arms. See
[`evidence/p1.1/regression-sanity/report.md`](evidence/p1.1/regression-sanity/report.md).

The first frozen wording accidentally applied the eight-pair inferential
threshold to this two-seed regression split. That is arithmetically
impossible for a 2/2 split (`p = 0.25`), so the original failing report is
retained at
[`evidence/p1.1/regression-frozen/report.md`](evidence/p1.1/regression-frozen/report.md).
The labelled sanity check uses `minimum_pairs=2`, `minimum_improvements=2`,
`minimum_normal_successes=2`, and `alpha=0.26`; it is not the basis of the
effect claim. The eight-pair holdout gate and all of its thresholds were
unchanged before seeds 15–22 were opened. The holdout gate is the release
decision.

## What P1.0 falsified

The first experiment used a fixed coordinate plan on seeds 1–10. It did not
adapt to object position. Normal tasks succeeded only **3/10** overall, and
the sealed holdout (seeds 3–10) had **2/8** normal success in both arms.
Loss B improved **2/8 vs 0/8**, with bootstrap interval `[0%, 62.5%]` and
one-sided `p = 0.25`. The original P1.0 gate therefore failed. This was a
control failure: the shared plan was too brittle to measure the receipt rule.

P1.1 changed the shared policy to read only authorized observations and
used fresh seeds 11–22. P1.0's negative records remain in
[`evidence/p1.0`](evidence/p1.0), including its frozen code snapshot in the
project's Phase 1 working record. No P1.0 result was relabelled as success.

## Decision and limits

The holdout passed the frozen local simulation gate. The claim is limited to:

> On this fixed Lift simulation and this observation policy, the receipt
> repair raised native automatic success under the injected lost-reply fault
> without a measured normal-path regression.

The experiment does not establish:

- behavior with a model endpoint, prompt, or tool-selection policy;
- natural failures or another robot task;
- asynchronous writers, stale receipts, actuator stop, or physical safety;
- real-robot deployment, sim-to-real transfer, or external-user adoption;
- a general self-evolving harness or skill-learning result.

The next cheapest falsification would change one assumption at a time: a
stale or mismatched receipt, a second concurrent writer, or a second task
with its own observation policy. Until then, keep this as a local simulation
release and a regression fixture.
