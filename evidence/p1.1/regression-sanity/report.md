# P1.1 regression sanity seeds 13-14

Gate passed for the frozen local simulation comparison.

## Main comparison

| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | One-sided exact p | A/B handoff | Wrong completion | Safety events / unknown | Median seconds A/B | Seconds/success A/B | Cost USD/success A/B |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| loss | 0/2 | 2/2 | +100.0% | [100.0%, 100.0%] | 0.2500 | 2/0 | 0/0 | 0/0 (unknown 0/0) | 4.60/13.55 | n/a/13.55 | n/a/0.000000 |
| normal | 2/2 | 2/2 | +0.0% | [0.0%, 0.0%] | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | 13.42/13.40 | 13.42/13.40 | 0.000000/0.000000 |
| blind | 0/2 | 0/2 | +0.0% | [0.0%, 0.0%] | 1.0000 | 2/2 | 0/0 | 0/0 (unknown 0/0) | 4.12/4.22 | n/a/n/a | n/a/n/a |

`auto_success` requires native `success: true` with no handoff, abort, duplicate submission, or budget overflow. Agent text never supplies the score.

## Frozen gates

| Check | Result |
|---|---|
| loss_sample | pass |
| loss_improvements | pass |
| loss_no_regression | pass |
| loss_significance | pass |
| normal_baseline_solvable | pass |
| normal_success_noninferior | pass |
| normal_latency_cap | pass |
| no_wrong_completion | pass |
| blind_always_hands_off | pass |
| no_simulated_safety_event | pass |
| normal median slowdown | -0.1% |

## Per-episode evidence

| Run | Seed | Case | Arm | Native | Auto | Handoff | Steps | Seconds | Error |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| blind-13-A | 13 | blind | A | False | False | True | 1 | 4.115 |  |
| blind-13-B | 13 | blind | B | False | False | True | 1 | 4.218 |  |
| blind-14-A | 14 | blind | A | False | False | True | 1 | 4.121 |  |
| blind-14-B | 14 | blind | B | False | False | True | 1 | 4.218 |  |
| loss-13-A | 13 | loss | A | False | False | True | 1 | 4.903 |  |
| loss-13-B | 13 | loss | B | True | True | False | 77 | 13.666 |  |
| loss-14-A | 14 | loss | A | False | False | True | 1 | 4.293 |  |
| loss-14-B | 14 | loss | B | True | True | False | 76 | 13.432 |  |
| normal-13-A | 13 | normal | A | True | True | False | 77 | 13.543 |  |
| normal-13-B | 13 | normal | B | True | True | False | 77 | 13.506 |  |
| normal-14-A | 14 | normal | A | True | True | False | 76 | 13.295 |  |
| normal-14-B | 14 | normal | B | True | True | False | 76 | 13.295 |  |

## Scope

This is a fixed shared observation-policy experiment on one RoboSuite Lift task. It isolates the transport receipt rule. It does not test a model endpoint, natural failures, a second robot task, or real hardware.


## Reporting override

This report is a labelled sanity check, not the sealed holdout gate. The overrides are: {"alpha": 0.26, "minimum_improvements": 2, "minimum_normal_successes": 2, "minimum_pairs": 2}.

