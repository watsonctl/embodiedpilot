# Two-minute demo

[`embodiedpilot-p1.mp4`](embodiedpilot-p1.mp4) is a 120-second, captioned
walkthrough built from the retained public evidence (1.2 MB, 1280×720, 30 fps
H.264, `yuv420p`, `+faststart`, no audio track, metadata stripped with
`-map_metadata -1`).

1. 0:00–0:12: problem and headline.
2. 0:12–0:30: baseline failure and why a blind retry is unsafe.
3. 0:30–0:46: the one bounded read-only rule.
4. 0:46–1:02: live B recovery and the native-result boundary.
5. 1:02–1:16: agent claim vs tool receipt vs native score.
6. 1:16–1:34: frozen holdout result (`loss 0/8 → 8/8`, `normal 8/8 vs 8/8`, `blind 8/8` handoff).
7. 1:34–1:46: the failed P1.0 control (`normal 3/10` overall).
8. 1:46–2:00: commands, scope, dual license, and repository URL.

> **Public-release frame note:** For `v0.1.0`, Slide 8's closing footer was
> re-rendered to display the dual license and repository URL
> (`Code: MIT | Docs/Data/Demo: CC-BY-4.0 | github.com/watsonctl/embodiedpilot`)
> instead of the pre-release status note. Slides 1–7 are unchanged. The
> provenance hash change is recorded in
> [`../evidence/PUBLIC_REDACTION_MANIFEST.json`](../evidence/PUBLIC_REDACTION_MANIFEST.json).
