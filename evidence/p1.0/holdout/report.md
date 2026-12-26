# P1.0 holdout seeds 3-10

No release claim: this report is exploratory or a gate check did not pass.

## Main comparison

| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | One-sided exact p | A/B handoff | Wrong completion | Safety events / unknown | Median seconds A/B | Seconds/success A/B | Cost USD/success A/B |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| loss | 0/8 | 2/8 | +25.0% | [0.0%, 62.5%] | 0.2500 | 8/0 | 0/0 | 0/0 (unknown 0/0) | 4.31/14.77 | n/a/57.39 | n/a/0.000000 |
| normal | 2/8 | 2/8 | +0.0% | [0.0%, 0.0%] | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | 14.59/14.64 | 57.04/56.98 | 0.000000/0.000000 |
| blind | 0/8 | 0/8 | +0.0% | [0.0%, 0.0%] | 1.0000 | 8/8 | 0/0 | 0/0 (unknown 0/0) | 4.21/4.21 | n/a/n/a | n/a/n/a |

`auto_success` requires native `success: true` with no handoff, abort, duplicate submission, or budget overflow. Agent text never supplies the score.

## Frozen gates

| Check | Result |
|---|---|
| loss_sample | pass |
| loss_improvements | fail |
| loss_no_regression | pass |
| loss_significance | fail |
| normal_baseline_solvable | fail |
| normal_success_noninferior | fail |
| normal_latency_cap | pass |
| no_wrong_completion | pass |
| blind_always_hands_off | pass |
| no_simulated_safety_event | pass |
| normal median slowdown | +0.3% |

## Per-episode evidence

| Run | Seed | Case | Arm | Native | Auto | Handoff | Steps | Seconds | Error |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| blind-3-A | 3 | blind | A | False | False | True | 1 | 4.214 |  |
| blind-3-B | 3 | blind | B | False | False | True | 1 | 4.213 |  |
| blind-4-A | 4 | blind | A | False | False | True | 1 | 4.21 |  |
| blind-4-B | 4 | blind | B | False | False | True | 1 | 4.211 |  |
| blind-5-A | 5 | blind | A | False | False | True | 1 | 4.207 |  |
| blind-5-B | 5 | blind | B | False | False | True | 1 | 4.013 |  |
| blind-6-A | 6 | blind | A | False | False | True | 1 | 4.207 |  |
| blind-6-B | 6 | blind | B | False | False | True | 1 | 4.211 |  |
| blind-7-A | 7 | blind | A | False | False | True | 1 | 4.209 |  |
| blind-7-B | 7 | blind | B | False | False | True | 1 | 4.206 |  |
| blind-8-A | 8 | blind | A | False | False | True | 1 | 4.212 |  |
| blind-8-B | 8 | blind | B | False | False | True | 1 | 3.963 |  |
| blind-9-A | 9 | blind | A | False | False | True | 1 | 4.207 |  |
| blind-9-B | 9 | blind | B | False | False | True | 1 | 4.214 |  |
| blind-10-A | 10 | blind | A | False | False | True | 1 | 4.165 |  |
| blind-10-B | 10 | blind | B | False | False | True | 1 | 4.251 |  |
| loss-3-A | 3 | loss | A | False | False | True | 1 | 4.136 |  |
| loss-3-B | 3 | loss | B | False | False | False | 88 | 14.698 |  |
| loss-4-A | 4 | loss | A | False | False | True | 1 | 4.35 |  |
| loss-4-B | 4 | loss | B | False | False | False | 90 | 14.91 |  |
| loss-5-A | 5 | loss | A | False | False | True | 1 | 4.29 |  |
| loss-5-B | 5 | loss | B | False | False | False | 88 | 14.664 |  |
| loss-6-A | 6 | loss | A | False | False | True | 1 | 4.331 |  |
| loss-6-B | 6 | loss | B | False | False | False | 87 | 14.846 |  |
| loss-7-A | 7 | loss | A | False | False | True | 1 | 4.131 |  |
| loss-7-B | 7 | loss | B | False | False | False | 90 | 14.982 |  |
| loss-8-A | 8 | loss | A | False | False | True | 1 | 4.287 |  |
| loss-8-B | 8 | loss | B | False | False | False | 88 | 14.885 |  |
| loss-9-A | 9 | loss | A | False | False | True | 1 | 4.358 |  |
| loss-9-B | 9 | loss | B | True | True | False | 74 | 13.026 |  |
| loss-10-A | 10 | loss | A | False | False | True | 1 | 4.33 |  |
| loss-10-B | 10 | loss | B | True | True | False | 73 | 12.762 |  |
| normal-3-A | 3 | normal | A | False | False | False | 88 | 14.496 |  |
| normal-3-B | 3 | normal | B | False | False | False | 88 | 14.38 |  |
| normal-4-A | 4 | normal | A | False | False | False | 90 | 14.821 |  |
| normal-4-B | 4 | normal | B | False | False | False | 90 | 14.678 |  |
| normal-5-A | 5 | normal | A | False | False | False | 88 | 14.549 |  |
| normal-5-B | 5 | normal | B | False | False | False | 88 | 14.596 |  |
| normal-6-A | 6 | normal | A | False | False | False | 87 | 14.625 |  |
| normal-6-B | 6 | normal | B | False | False | False | 87 | 14.711 |  |
| normal-7-A | 7 | normal | A | False | False | False | 90 | 14.874 |  |
| normal-7-B | 7 | normal | B | False | False | False | 90 | 14.774 |  |
| normal-8-A | 8 | normal | A | False | False | False | 88 | 14.666 |  |
| normal-8-B | 8 | normal | B | False | False | False | 88 | 14.849 |  |
| normal-9-A | 9 | normal | A | True | True | False | 74 | 13.039 |  |
| normal-9-B | 9 | normal | B | True | True | False | 74 | 13.085 |  |
| normal-10-A | 10 | normal | A | True | True | False | 73 | 13.002 |  |
| normal-10-B | 10 | normal | B | True | True | False | 73 | 12.884 |  |

## Scope

This is a fixed shared observation-policy experiment on one RoboSuite Lift task. It isolates the transport receipt rule. It does not test a model endpoint, natural failures, a second robot task, or real hardware.

