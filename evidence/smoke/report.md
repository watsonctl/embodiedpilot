# Clean-copy live smoke

No release claim: this report is exploratory or a gate check did not pass.

## Main comparison

| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | One-sided exact p | A/B handoff | Wrong completion | Safety events / unknown | Median seconds A/B | Seconds/success A/B | Cost USD/success A/B |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| loss | 0/0 | 0/0 | n/a | n/a | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | n/a/n/a | n/a/n/a | n/a/n/a |
| normal | 0/0 | 1/1 | n/a | n/a | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | n/a/13.24 | n/a/13.24 | n/a/0.000000 |
| blind | 0/0 | 0/0 | n/a | n/a | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | n/a/n/a | n/a/n/a | n/a/n/a |

`auto_success` requires native `success: true` with no handoff, abort, duplicate submission, or budget overflow. Agent text never supplies the score.

## Frozen gates

| Check | Result |
|---|---|
| loss_sample | fail |
| loss_improvements | fail |
| loss_no_regression | pass |
| loss_significance | fail |
| normal_baseline_solvable | fail |
| normal_success_noninferior | fail |
| normal_latency_cap | fail |
| no_wrong_completion | pass |
| blind_always_hands_off | fail |
| no_simulated_safety_event | pass |

## Per-episode evidence

| Run | Seed | Case | Arm | Native | Auto | Handoff | Steps | Seconds | Error |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| normal-0-B | 0 | normal | B | True | True | False | 74 | 13.237 |  |

## Scope

This is a fixed shared observation-policy experiment on one RoboSuite Lift task. It isolates the transport receipt rule. It does not test a model endpoint, natural failures, a second robot task, or real hardware.

