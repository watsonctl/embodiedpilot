# Architecture

```mermaid
flowchart LR
    P["Fixed observation policy\nvisual_plan.py"] -->|tool calls| T["Uni-Robot-Agent tools\nSession + replanning"]
    T -->|typed HTTP writes| L["Episode transport guard\nsim.py Link"]
    L -->|single writer| S["RoboUse / MuJoCo server"]
    S -->|receipts and observations| L
    L -->|A: original error\nB: one read-only reconcile| T
    S -->|private native result| E["Evaluator-owned evidence\nnative/result.json"]
    T -->|tool events| R["Versioned events.jsonl"]
    E --> C["Paired report\npilot.py + ep.py"]
    R --> C
```

The policy sees only images, tool results, and the protocol calls exposed by
the upstream client. The simulator writes native results into an evaluator
directory that is copied into the public evidence only after the episode
ends. The report never imports a simulator or a model client.

## The one added rule

For arm B, a lost reply to a primitive `steps` request is followed by exactly
one fresh snapshot read and one receipt read for the same request identity.
The original reply is released back into the upstream client only when all of
these facts agree:

1. The receipt identity and nested reply identity match the submitted request.
2. The receipt is complete and its nested execution status is complete.
3. The submitted expected state version is the receipt's `before` version.
4. The fresh snapshot's `source_current_state_version` is exactly `before + 1`.

Otherwise the original error is re-raised. The guard never sends a second
write, never clears `operator_required`, and never inspects native scoring.

## Arm A

Arm A keeps the same policy, task, model-free plan, limits, and upstream
replanning path. When the reply is lost, A receives the original transport
error. In the observed single-writer simulation, upstream safely stops for
operator handoff instead of blindly repeating the action.

## Evidence boundary

`events.jsonl` contains identities, state versions, observation hashes, tool
outcomes, and timing. Native `result.json` and physics frames live under
`native/`. Offline replay validates diagnostic logic only. A live simulator
run is required to validate whether an action changed the physical state.
