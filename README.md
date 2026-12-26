English | [简体中文](README.zh-CN.md)

# EmbodiedPilot Phase 1

**A reproducible release-regression tool and AI product case study for robot-agent fault recovery.**

It asks one narrow, high-stakes question: *when a robot primitive action has already executed in a single-writer simulator but its reply was lost in transit, can a bounded change recover the episode without replaying the action?*

In a frozen local RoboSuite Lift holdout (**`n=8` paired seeds, 48 holdout episodes**), adding one read-only receipt reconciliation rule to an unchanged [Uni-Robot-Agent](https://github.com/Open-RUA/uni-robot-agent) `replanning` session raised native automatic success under the injected lost-reply fault from **0/8 to 8/8** (`p = 0.0039`), kept normal tasks at **8/8 vs 8/8** (`+0.3%` median wall time), and preserved **8/8 vs 8/8** operator handoffs when the receipt was unavailable—with **0 wrong completions**, **0 simulated safety events**, and **$0 API/model cost**.

> **Scope warning:** This repository is evidence for **one task** (RoboSuite Lift), **one deterministic model-free observation policy**, and **one simulated transport fault**. It does **not** establish model-endpoint behavior, natural-failure coverage, multi-task generalization, asynchronous/stale-receipt safety, production readiness, or real-robot safety.

---

## Product Case Study

### 1. Problem discovery — why this failure matters

A single high-level robot `move` emits multiple primitive `steps` write requests. When the simulator executes write #1 and drops the HTTP reply, the agent harness cannot tell whether the world moved or stayed put.

- **Upstream baseline (Arm A)** does the *safe* thing: its native `ReplanningToolExecutor` stops automation and requests `operator_required`.
- **The product cost** is fragile automation: a single transient transport drop aborts the episode at step 1, forcing manual intervention.
- **Why developers struggled to iterate:** checking whether a fix actually worked required manually cross-referencing trajectories, request ledgers, and native simulator scores—without a paired regression gate separating normal performance from fault recovery.

See [`docs/UPSTREAM.md`](docs/UPSTREAM.md) for the upstream audit (including fixed commits and two open upstream issues illustrating why execution-uncertainty handoffs are a real friction point).

### 2. Requirements, product boundaries, and trade-offs

Full PRD: [`docs/PRD.md`](docs/PRD.md) · Architectural decisions: [`docs/ADR.md`](docs/ADR.md).

| Design choice | Decision | Why |
|---|---|---|
| **Fix vs blind retry** | **NO blind retry.** Never send a second `POST /steps` write after a lost reply. | Retrying an already-executed physical or simulated write risks double motion, collisions, or drifted state. |
| **What stays operator handoff** | Any missing, incomplete, stale, or mismatched receipt, or any state-version mismatch, **still raises and hands off**. | Unknown state must fail closed. Preserving `operator_required` is a hard release gate (`blind` negative control). |
| **Why reuse upstream without a fork** | Wrap `EnvironmentClient._request` for one episode around unchanged `uni-robot-agent` `Session` + `replanning`. | Replanning, tool schemas, native scoring, and physics belong upstream; keeping a thin adapter isolates the exact delta under test. |
| **Why a shared model-free policy** | Both arms run the exact same deterministic camera-based policy (`visual_plan.py`). | Prevents LLM/VLM planning variance from being miscounted as receipt-recovery gain—and keeps experiment cost at `$0`. |
| **Who scores success** | Native simulator `native/result.json` read only **after** `Session` closes. | Agent text or `finish` claims never supply the score. Wrong completions are tracked explicitly. |

### 3. Technical approach — one bounded read-only rule

Architecture diagram and trust boundaries: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

On Arm B, when a primitive `steps` request hits a `TimeoutError` after submission, [`sim.py`](sim.py) (`Link.call`) performs **at most one** read-only lookup cycle—one fresh snapshot read (`snapshots/latest`) and one receipt read (`requests/<id>`) for the same `request_id`—and passes normalized fields into [`pilot.py`](pilot.py) (`classify`).

The original reply is released back into the unchanged upstream client **only when all four conditions hold**:

1. Receipt `identity` and nested reply `identity` both match the submitted request identity.
2. Receipt `status == "completed"` and nested `execution_status == "completed"` (outer `execution_status` is `None` or `"completed"`).
3. Receipt `before` state version equals the submitted `expected_state_version` (integers).
4. Fresh snapshot `source_current_state_version` equals receipt `after` and equals `before + 1`.

Otherwise the original `TimeoutError` is re-raised and upstream hands off to an operator. `SubmissionGuard` enforces one-time submission per `request_id` and the 120-step budget ceiling.

### 4. Evaluation design and frozen protocol

Pre-run protocol: [`docs/PROTOCOL.md`](docs/PROTOCOL.md) · Frozen config: [`experiment.json`](experiment.json) · Freeze hashes: [`evidence/p1.1/freeze.json`](evidence/p1.1/freeze.json).

- **Task:** RoboSuite Lift (`robosuite-lift-panda`, `task_sha256`: `68d43c13acf87695f75efd2c630610e71aa65bd2a192308385e18de3596ec9c4`).
- **Three paired conditions (interleaved A/B order):**
  - `loss`: simulator executes primitive write #1, transport drops its reply.
  - `normal`: no fault injected (guards against normal-path regressions).
  - `blind`: negative control — reply dropped **and** receipt lookup blocked (must hand off in every run).
- **Data split:** Dev seeds `11–12` · Fixed regression sanity seeds `13–14` · Sealed holdout seeds `15–22` (total **60 formal episodes** in `evidence/p1.1/raw`).
- **Limits per episode:** 120 primitive steps, 90 s wall timeout, 1 repair lookup, 0 model tokens, `$0` API cost. Crashes, timeouts, and missing pairs stay in the denominator.
- **Pre-registered release gate (holdout):** `normal` A `≥ 7/8` and B `≥` A; `loss` `≥ 7/8` paired improvements, `0` regressions, exact one-sided sign test `p < 0.05`, bootstrap 95% lower bound `> 0`; `normal` median slowdown `≤ 10%`; `0` wrong completions, duplicates, budget overflows, aborts, or simulated safety events (and `0` unknown safety counts); `blind` B hands off `100%` with `0` auto-successes and `0` aborts.
- **Post-run reporting correction (disclosed):** the frozen protocol text accidentally applied the 8-pair inferential threshold (`minimum_pairs=8`, `alpha<0.05`) to the 2-seed regression split—arithmetically impossible because a 2-pair sign test bottoms out at `p = 0.25`. The original failing report is preserved at [`evidence/p1.1/regression-frozen/report.md`](evidence/p1.1/regression-frozen/report.md), the labelled sanity check is at [`evidence/p1.1/regression-sanity/report.md`](evidence/p1.1/regression-sanity/report.md), and the correction is documented in [`docs/PROTOCOL_CORRECTION.md`](docs/PROTOCOL_CORRECTION.md). The 8-pair holdout gate and all primary outcomes were untouched.

### 5. Iteration results: failed P1.0 control → P1.1 sealed holdout

Full analysis: [`REPORT.md`](REPORT.md).

#### P1.0 (negative control — kept, not hidden)

The first run (`evidence/p1.0/`, 60 raw episodes on seeds `1–10`) used a **fixed-coordinate plan** that did not adapt to randomized object positions. That broke the baseline control:

- Overall `normal` success (seeds `1–10`): **3/10**.
- Sealed P1.0 holdout (seeds `3–10`, [`evidence/p1.0/holdout/report.md`](evidence/p1.0/holdout/report.md)): `normal` **2/8 vs 2/8**, `loss` **0/8 vs 2/8** (`+25.0%`, bootstrap `[0.0%, 62.5%]`, `p = 0.2500`), `blind` **0/8 vs 0/8** (handoff `8/8`).
- **Verdict:** **Gate FAILED.** The fixed plan was too brittle to isolate the receipt rule. P1.1 replaced only the shared policy with a camera-based closed-loop observation policy (`visual_plan.py`) and reran on fresh seeds `11–22`.

#### P1.1 sealed holdout (seeds 15–22)

Source: [`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md) · [`evidence/p1.1/holdout/report.json`](evidence/p1.1/holdout/report.json).

| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | Exact one-sided p | A/B handoff | Wrong completion | Safety events / unknown | Median wall s (A/B) | s/success (A/B) | Model cost |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `loss` (injected lost reply) | **0/8** | **8/8** | +100.0% | [100.0%, 100.0%]* | **0.0039** | 8/0 | 0/0 | 0/0 (0/0) | 4.32 / 13.08 | n/a / 13.14 | **$0** |
| `normal` (no fault) | **8/8** | **8/8** | +0.0% | [0.0%, 0.0%] | 1.0000 | 0/0 | 0/0 | 0/0 (0/0) | 12.97 / 13.00 | 13.02 / 13.04 | **$0** |
| `blind` (receipt unavailable) | **0/8** | **0/8** | +0.0% | [0.0%, 0.0%] | 1.0000 | 8/8 | 0/0 | 0/0 (0/0) | 4.16 / 4.26 | n/a / n/a | **$0** |

_\*The bootstrap interval is degenerate (`[100.0%, 100.0%]`) because all eight paired differences are `+1`; do not read it as a population guarantee._

- **Normal-path overhead:** median wall time `12.966 s` (A) vs `13.000 s` (B), **`+0.3%`** (cap: `≤ +10%`).
- **Total wall time (holdout):** `loss` `34.558 s` (A, stopped at step 1) vs `105.090 s` (B, finished all 8 runs); `normal` `104.185 s` vs `104.340 s`; `blind` `33.325 s` vs `33.996 s`.
- **Sanity split (seeds 13–14, [`evidence/p1.1/regression-sanity/report.md`](evidence/p1.1/regression-sanity/report.md)):** `loss` `0/2 → 2/2`, `normal` `2/2 → 2/2` (`-0.1%` median wall time), `blind` `0/2 → 0/2` (`2/2` handoff). Not used as the effect claim.
- **Clean-copy live smoke ([`evidence/smoke/report.md`](evidence/smoke/report.md)):** `normal-0-B` native `True`, auto `True`, 74 steps, `13.237 s`, `$0`.

---

## Explicit Local-Simulation Boundaries

This result **only** supports the claim:

> On this fixed RoboSuite Lift simulation and this deterministic observation policy, the receipt repair raised native automatic success under the injected lost-reply fault without a measured normal-path regression.

It does **not** establish:

- behavior with a real LLM/VLM endpoint, prompt, or tool-selection policy;
- natural (non-injected) transport failures or another robot task;
- safety under concurrent/asynchronous writers, stale or replayed receipts, or actuator-stop latency;
- real-robot deployment, sim-to-real transfer, production readiness, or external user adoption;
- general self-evolving harness or skill-learning claims.

Next cheapest falsification: vary one assumption at a time (stale/mismatched receipts, a second concurrent writer, or a second task with its own observation policy).

---

## Reproduce

### 1. Offline CLI (Python stdlib only — no API key, no MuJoCo)

```bash
python3 -m unittest discover -s tests -v

python3 ep.py replay examples/p1/loss-11-A
python3 ep.py compare examples/p1/loss-11-A examples/p1/loss-11-B
python3 ep.py report examples/p1 --output /tmp/embodiedpilot-report

# Recompute the sealed P1.1 holdout report directly from raw evidence
python3 ep.py report evidence/p1.1/raw \
  --seeds 15 16 17 18 19 20 21 22 \
  --output /tmp/embodiedpilot-holdout
```

`examples/p1/` holds small, exploratory seed-11 traces. The sealed release-gate evidence lives in [`evidence/p1.1/holdout/report.md`](evidence/p1.1/holdout/report.md) and [`evidence/p1.1/raw/`](evidence/p1.1/raw/).

### 2. Live smoke (Linux, MuJoCo/EGL, locked dependencies — no API key)

```bash
python3 ep.py smoke \
  --config experiment.json \
  --output runs/smoke \
  --seed 0 --case normal --arm B
```

### 3. Full paired experiment (Linux, locked dependencies)

```bash
python3 ep.py run \
  --config experiment.json \
  --output runs/formal \
  --seeds 13 14 15 16 17 18 19 20 21 22

python3 ep.py report runs/formal/data \
  --seeds 15 16 17 18 19 20 21 22 \
  --output runs/holdout-report
```

Locked dependencies tested on Linux / Python 3.12 are listed in [`requirements.lock`](requirements.lock): `uni-robot-agent 0.2.0` (commit `69707e71365e935971015fe293f43637ddd0a713`), `robosuite 1.5.2`, `robouse 0.4.1`, and `mujoco 3.3.0`. Install into an existing compatible environment when running the live path.

---

## Demo video

[`demo/embodiedpilot-p1.mp4`](demo/embodiedpilot-p1.mp4) is a 120-second captioned walkthrough (1280×720, 30 fps H.264, no audio track, metadata stripped) generated from the retained evidence—covering the baseline handoff, why blind retry is unsafe, the one read-only rule, live recovery, the agent-claim vs native-score boundary, the sealed holdout table, and the failed P1.0 control. See [`demo/README.md`](demo/README.md) for chapter timestamps.

---

## Repository map

| Path | Purpose |
|---|---|
| [`ep.py`](ep.py) | Offline replay, compare, report, live smoke, and paired runner |
| [`pilot.py`](pilot.py) | Receipt classification, `SubmissionGuard`, summaries, and gate checks |
| [`sim.py`](sim.py) | Single-episode SDK adapter and transport-boundary fault injection |
| [`visual_plan.py`](visual_plan.py) | Shared deterministic camera-based observation policy |
| [`experiment.json`](experiment.json) | Frozen P1.1 configuration and release thresholds |
| [`REPORT.md`](REPORT.md) | Full experiment report, P1.0 failure, gate correction, and limits |
| [`docs/PRD.md`](docs/PRD.md) | One-page product requirements and stop conditions |
| [`docs/ADR.md`](docs/ADR.md) | Boundary choice (primitive transport) and P1.1 redesign ADR |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Evidence and trust boundaries (Mermaid diagram) |
| [`docs/PROTOCOL.md`](docs/PROTOCOL.md) | Pre-run frozen protocol |
| [`docs/PROTOCOL_CORRECTION.md`](docs/PROTOCOL_CORRECTION.md) | Post-run 2-seed regression reporting correction |
| [`docs/UPSTREAM.md`](docs/UPSTREAM.md) | Upstream verification and public issue evidence |
| [`docs/JOBS.md`](docs/JOBS.md) | Role-requirements mapping across six robotics postings |
| [`evidence/p1.1/`](evidence/p1.1/) | 60 formal P1.1 raw episodes, reports, frozen protocol, and SHA-256 hashes |
| [`evidence/PUBLIC_REDACTION_MANIFEST.json`](evidence/PUBLIC_REDACTION_MANIFEST.json) | Hash-chained provenance from private frozen originals to public redacted files |
| [`evidence/PUBLIC_MANIFEST.sha256`](evidence/PUBLIC_MANIFEST.sha256) | SHA-256 checksums for all files under `evidence/` |
| [`evidence/p1.0/`](evidence/p1.0/) | 60 failed P1.0 control episodes and frozen code snapshot |
| [`evidence/smoke/`](evidence/smoke/) | Clean-copy live smoke evidence |
| [`examples/p1/`](examples/p1/) | Small exploratory seed-11 offline examples |
| [`demo/`](demo/) | Two-minute captioned walkthrough video |
| [`RESUME.md`](RESUME.md) / [`INTERVIEW.md`](INTERVIEW.md) | Resume bullets and one-page interview defense card |

---

## License and attribution

- **Code:** [MIT License](LICENSE) (`ep.py`, `pilot.py`, `sim.py`, `visual_plan.py`, `tests/`).
- **Documentation, sanitized evidence, reports, and demo video:** [CC-BY-4.0](DATA_LICENSE.md).
- **Third-party runtime dependencies (not bundled):** see [`THIRD_PARTY.md`](THIRD_PARTY.md) for exact versions, upstream licenses (including `robouse 0.4.1` `Apache-2.0 AND MIT`), and transitive dependency notes.
- **Ownership:** product framing, boundaries, receipt rule approval, and the decision to preserve P1.0 and rerun P1.1 were owner-led; code, scripts, reports, and docs were AI-assisted; execution, replanning, native scoring, and physics were reused from upstream without a fork.

Released publicly as `v0.1.0` (`github.com/watsonctl/embodiedpilot`). Non-essential host-nickname redactions are recorded with original and public SHA-256 hashes in [`evidence/PUBLIC_REDACTION_MANIFEST.json`](evidence/PUBLIC_REDACTION_MANIFEST.json).
