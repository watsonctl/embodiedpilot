# P1.1 all formal seeds 13-22

Gate passed for the frozen local simulation comparison.

## Main comparison

| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | One-sided exact p | A/B handoff | Wrong completion | Safety events / unknown | Median seconds A/B | Seconds/success A/B | Cost USD/success A/B |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| loss | 0/10 | 10/10 | +100.0% | [100.0%, 100.0%] | 0.0010 | 10/0 | 0/0 | 0/0 (unknown 0/0) | 4.32/13.23 | n/a/13.22 | n/a/0.000000 |
| normal | 10/10 | 10/10 | +0.0% | [0.0%, 0.0%] | 1.0000 | 0/0 | 0/0 | 0/0 (unknown 0/0) | 13.12/13.13 | 13.10/13.11 | 0.000000/0.000000 |
| blind | 0/10 | 0/10 | +0.0% | [0.0%, 0.0%] | 1.0000 | 10/10 | 0/0 | 0/0 (unknown 0/0) | 4.16/4.26 | n/a/n/a | n/a/n/a |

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
| normal median slowdown | +0.0% |

## Per-episode evidence

| Run | Seed | Case | Arm | Native | Auto | Handoff | Steps | Seconds | Error |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| blind-13-A | 13 | blind | A | False | False | True | 1 | 4.115 |  |
| blind-13-B | 13 | blind | B | False | False | True | 1 | 4.218 |  |
| blind-14-A | 14 | blind | A | False | False | True | 1 | 4.121 |  |
| blind-14-B | 14 | blind | B | False | False | True | 1 | 4.218 |  |
| blind-15-A | 15 | blind | A | False | False | True | 1 | 4.22 |  |
| blind-15-B | 15 | blind | B | False | False | True | 1 | 4.256 |  |
| blind-16-A | 16 | blind | A | False | False | True | 1 | 4.163 |  |
| blind-16-B | 16 | blind | B | False | False | True | 1 | 4.221 |  |
| blind-17-A | 17 | blind | A | False | False | True | 1 | 4.166 |  |
| blind-17-B | 17 | blind | B | False | False | True | 1 | 4.271 |  |
| blind-18-A | 18 | blind | A | False | False | True | 1 | 4.163 |  |
| blind-18-B | 18 | blind | B | False | False | True | 1 | 4.257 |  |
| blind-19-A | 19 | blind | A | False | False | True | 1 | 4.151 |  |
| blind-19-B | 19 | blind | B | False | False | True | 1 | 4.263 |  |
| blind-20-A | 20 | blind | A | False | False | True | 1 | 4.162 |  |
| blind-20-B | 20 | blind | B | False | False | True | 1 | 4.277 |  |
| blind-21-A | 21 | blind | A | False | False | True | 1 | 4.139 |  |
| blind-21-B | 21 | blind | B | False | False | True | 1 | 4.291 |  |
| blind-22-A | 22 | blind | A | False | False | True | 1 | 4.161 |  |
| blind-22-B | 22 | blind | B | False | False | True | 1 | 4.16 |  |
| loss-13-A | 13 | loss | A | False | False | True | 1 | 4.903 |  |
| loss-13-B | 13 | loss | B | True | True | False | 77 | 13.666 |  |
| loss-14-A | 14 | loss | A | False | False | True | 1 | 4.293 |  |
| loss-14-B | 14 | loss | B | True | True | False | 76 | 13.432 |  |
| loss-15-A | 15 | loss | A | False | False | True | 1 | 4.297 |  |
| loss-15-B | 15 | loss | B | True | True | False | 76 | 13.479 |  |
| loss-16-A | 16 | loss | A | False | False | True | 1 | 4.339 |  |
| loss-16-B | 16 | loss | B | True | True | False | 73 | 13.05 |  |
| loss-17-A | 17 | loss | A | False | False | True | 1 | 4.295 |  |
| loss-17-B | 17 | loss | B | True | True | False | 76 | 13.476 |  |
| loss-18-A | 18 | loss | A | False | False | True | 1 | 4.341 |  |
| loss-18-B | 18 | loss | B | True | True | False | 72 | 12.887 |  |
| loss-19-A | 19 | loss | A | False | False | True | 1 | 4.303 |  |
| loss-19-B | 19 | loss | B | True | True | False | 73 | 13.119 |  |
| loss-20-A | 20 | loss | A | False | False | True | 1 | 4.315 |  |
| loss-20-B | 20 | loss | B | True | True | False | 71 | 12.798 |  |
| loss-21-A | 21 | loss | A | False | False | True | 1 | 4.329 |  |
| loss-21-B | 21 | loss | B | True | True | False | 71 | 12.943 |  |
| loss-22-A | 22 | loss | A | False | False | True | 1 | 4.339 |  |
| loss-22-B | 22 | loss | B | True | True | False | 75 | 13.338 |  |
| normal-13-A | 13 | normal | A | True | True | False | 77 | 13.543 |  |
| normal-13-B | 13 | normal | B | True | True | False | 77 | 13.506 |  |
| normal-14-A | 14 | normal | A | True | True | False | 76 | 13.295 |  |
| normal-14-B | 14 | normal | B | True | True | False | 76 | 13.295 |  |
| normal-15-A | 15 | normal | A | True | True | False | 76 | 13.222 |  |
| normal-15-B | 15 | normal | B | True | True | False | 76 | 13.271 |  |
| normal-16-A | 16 | normal | A | True | True | False | 73 | 12.915 |  |
| normal-16-B | 16 | normal | B | True | True | False | 73 | 12.996 |  |
| normal-17-A | 17 | normal | A | True | True | False | 76 | 13.304 |  |
| normal-17-B | 17 | normal | B | True | True | False | 76 | 13.338 |  |
| normal-18-A | 18 | normal | A | True | True | False | 72 | 12.873 |  |
| normal-18-B | 18 | normal | B | True | True | False | 72 | 12.857 |  |
| normal-19-A | 19 | normal | A | True | True | False | 73 | 13.017 |  |
| normal-19-B | 19 | normal | B | True | True | False | 73 | 13.004 |  |
| normal-20-A | 20 | normal | A | True | True | False | 71 | 12.685 |  |
| normal-20-B | 20 | normal | B | True | True | False | 71 | 12.654 |  |
| normal-21-A | 21 | normal | A | True | True | False | 71 | 12.859 |  |
| normal-21-B | 21 | normal | B | True | True | False | 71 | 12.973 |  |
| normal-22-A | 22 | normal | A | True | True | False | 75 | 13.31 |  |
| normal-22-B | 22 | normal | B | True | True | False | 75 | 13.247 |  |

## Scope

This is a fixed shared observation-policy experiment on one RoboSuite Lift task. It isolates the transport receipt rule. It does not test a model endpoint, natural failures, a second robot task, or real hardware.

