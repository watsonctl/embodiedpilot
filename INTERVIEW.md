# One-page interview defense card

## 30-second answer

“I work on AI product delivery and acceptance evidence. For this candidate I
did not build another robot platform. I took one concrete failure in
Uni-Robot-Agent: a primitive action executed, the reply was lost, and the
safe upstream path handed the episode to an operator. I added one bounded
read-only rule and a reproducible release-regression harness around it. In a
local Lift holdout, native automatic success under the injected fault moved
from 0/8 to 8/8; normal tasks stayed 8/8, unknown receipts still handed off,
and model cost was zero. The contribution is the problem framing, evidence
boundary, and tested rule, not replanning or native evaluation.”

## Evidence map

| Interview question | My decision or implementation | Open the evidence |
|---|---|---|
| What problem did you choose? | Focus on executed-but-lost receipt, not generic self-improvement or skill mining | [`docs/PRD.md`](docs/PRD.md), [`REPORT.md`](REPORT.md) |
| Why is this different from upstream? | Upstream already stops safely and reconciles late; the candidate moves one verified read-only check into the control loop and measures the result | [`docs/ADR.md`](docs/ADR.md), [`pilot.py`](pilot.py), [`sim.py`](sim.py) |
| How do you prevent a blind retry? | Same request identity, complete receipt, expected `before`, fresh state exactly `before + 1`; otherwise re-raise and hand off | [`pilot.py`](pilot.py), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| How do you know the action changed the world? | Only a live simulator run counts; offline replay validates diagnosis only. Native `result.json` is read after the episode | [`sim.py`](sim.py), [`evidence/p1.1/raw`](evidence/p1.1/raw) |
| Did you control the experiment? | Same task, seed, policy, tools, limits, and interleaved A/B; fresh regression and holdout seeds; failures stay in the denominator | [`experiment.json`](experiment.json), [`docs/PROTOCOL.md`](docs/PROTOCOL.md) |
| What went wrong and what did you change? | P1.0 fixed-coordinate plan failed normal tasks (3/10), so it could not isolate the rule. P1.1 used a shared observation policy and fresh seeds; P1.0 is retained as negative evidence | [`evidence/p1.0`](evidence/p1.0), [`REPORT.md`](REPORT.md) |
| What is the result? | Holdout loss 0/8→8/8, normal 8/8→8/8, blind 8/8 handoff both, 0 wrong completions and 0 simulated safety events, $0 model cost | [`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md) |
| Can a third party run it? | Offline replay/report needs no API key; live smoke uses locked dependencies and writes native evidence | [`README.md`](README.md), [`evidence/smoke`](evidence/smoke) |

## Questions I should expect

**“Isn't this just retry?”** No. A retry would send another write after the
reply was lost. The rule sends no write. It reads a fresh snapshot and the
existing receipt, and releases the original reply only when the identities
and state versions prove that the already-submitted request completed.

**“Why not claim replanning or native evaluation?”** Those are upstream
capabilities and are explicitly reused. The candidate's delta is the
evidence interface, the single read-only rule, the paired experiment, and
the decision to stop on unknown state.

**“Why did the first experiment fail?”** The fixed coordinate policy did
not adapt to object position, so both arms failed normal tasks on many
seeds. That was a control failure, not a treatment effect. I kept the
failure and changed the shared policy, then used seeds that had not been
used to design it. The P1.0 result is still in the repository.

**“What is the statistical caveat?”** The holdout has eight pairs. The
bootstrap interval is degenerate because every pair improved. The exact
sign test gives p=0.0039, but the scope is one task and one simulated fault.
The two-seed regression report originally applied an impossible eight-pair
threshold; the labelled sanity correction is disclosed in `REPORT.md` and
is not the release claim.

**“What would make you stop?”** If A already recovered, the receipt or
state version could not be trusted, a blind/unknown state auto-continued,
or normal tasks regressed. The frozen gate encodes those stop conditions.

## What I would test next

Change one assumption at a time: a stale or mismatched receipt, a second
concurrent writer, or a second task with its own observation policy. Those
are hypotheses for the next experiment, not results in this candidate.

## Demo

[`demo/embodiedpilot-p1.mp4`](demo/embodiedpilot-p1.mp4) walks from the
baseline handoff, through the raw request evidence, to the paired holdout
table and the P1.0 failure that caused the redesign.
