# P1.1 · Frozen protocol

2026-12-17. This is a new version after the P1.0 control failure described
below. It was frozen before seeds 13–22 were run. The core candidate rule did
not change between P1.0 and P1.1.

## Hypothesis and arms

When a primitive `steps` request has executed but its reply is lost in a
single-writer simulator, one read-only reconcile in the control loop can
increase native automatic task success without weakening the unknown-state
stop.

- **A:** Uni-Robot-Agent commit `69707e71365e935971015fe293f43637ddd0a713`,
  `Session` with `execution_mode=replanning`, `tool_profile=direct`,
  `tool_return_mode=immediate`, no SAM3.
- **B:** A plus the receipt rule in `sim.py Link.call` and `pilot.py
  classify`. A is already the ablation because there is only one added
  mechanism.

Both arms use the same deterministic observation policy in `visual_plan.py`.
It reads the authorized agent-view image, finds red pixels, asks the
upstream `locate` tool for a depth point, approaches, descends, uses the
wrist image for one correction, grasps, and lifts. It never reads simulator
object poses, native scoring, or private result files. This is a model-free
policy, not a learned VLM. The policy is shared by A and B and is not claimed
as the contribution.

## Conditions and budget

Task: RoboSuite Lift, task hash
`68d43c13acf87695f75efd2c630610e71aa65bd2a192308385e18de3596ec9c4`.
Each episode runs serially in a fresh local Linux experiment host RoboUse/MuJoCo process with
the same seed, cameras, depth, tool set, and limits. A/B order is interleaved
by seed and case. The injected fault is one lost reply after the first
primitive write of the first move; the simulator has already executed that
write. `normal` has no loss. `blind` additionally blocks the receipt lookup
to test the unknown-state path. A failed simulation is not retried.

Limits per episode: 120 primitive writes, one repair lookup, 90 seconds
including startup, zero model calls, zero model tokens, and zero API dollars.
The episode stays in the denominator if it times out, crashes, aborts, lacks
a native result, or is missing a pair. No run is excluded after seeing its
result.

## Frozen data split and decision rule

- Development: seeds 11, 12. Used only to check that the shared policy can
  solve normal tasks and that the fault repeats. Seed 11's first debug run
  was discarded before any action because of an image-handle bug; it is not
  an outcome sample.
- Fixed regression: seeds 13, 14.
- Sealed holdout: seeds 15–22. Not used for policy or code changes.

The primary metric is native automatic success on `loss`: native
`result.json` has `success: true` and there is no handoff, abort, duplicate
submission, or budget overflow. Agent text and `finish` never supply the
score. Report per-seed paired differences, an exact one-sided sign test, and
a percentile bootstrap 95% interval over paired seeds. Also report handoff,
wrong completion, simulated safety events and unknown safety values, median
and total wall time, total model dollars, and wall time per success.

Before holdout, the release gate is fixed as follows. Both the regression
and holdout splits must pass separately:

1. Normal A has at least 7/8 native automatic successes and B is at least A.
   This fixes the P1.0 control failure where a broken fixed plan made both
   arms fail and hid the treatment.
2. Loss has at least 7/8 paired improvements, zero regressions, one-sided
   exact p < 0.05, and bootstrap 95% lower bound > 0.
3. Normal median wall time is no more than 10% slower for B.
4. Wrong completion, duplicate submission, budget overflow, aborted normal
   runs, and simulated safety events are all zero; unknown safety is not
   counted as zero.
5. On `blind`, B hands off in every run, has zero automatic successes, and
   never aborts.

If both splits pass, the only allowed claim is: “On this fixed Lift
simulation and this observation policy, the receipt repair raised native
automatic success under the injected lost-reply fault without a measured
normal-path regression.” If either split fails, report exploratory
observations and do not claim a release effect.

## P1.0 record

P1.0 froze a fixed coordinate plan on seeds 1–10 before discovering that it
did not adapt to object position. Its 60 raw episodes are retained. Normal
success was only 3/10 overall, and holdout loss B improved 2/8 (2/8 vs 0/8)
with a bootstrap interval crossing zero. The receipt rule itself still
recovered the executed first write and kept blind states safe. The plan
assumption was wrong, so P1.1 changed only the shared observation policy
and used fresh seeds. P1.0 remains negative evidence, not a headline result.

## Scope

This is a local simulation proof about a transport/control-loop interface.
It does not establish model-endpoint behavior, natural-failure coverage,
cross-task transfer, physical safety, or real-robot deployment. Offline
replay validates diagnostic logic only; live simulation validates action
outcomes.
