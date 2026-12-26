# Post-run reporting correction

The exact frozen protocol is preserved at
[`evidence/p1.1/frozen/PROTOCOL.md`](../evidence/p1.1/frozen/PROTOCOL.md)
and matches the SHA-256 in
[`evidence/p1.1/freeze.json`](../evidence/p1.1/freeze.json).

That frozen text accidentally required the eight-pair inferential thresholds
(`minimum_pairs=8`, `minimum_improvements=7`, `alpha<0.05`) for both the
two-seed regression split and the eight-seed holdout split. A two-pair split
can never meet them: its best one-sided sign-test p is 0.25. This is a
protocol-writing error, not an outcome or code change.

The correction is limited to reporting the two-seed regression split as a
labelled sanity check (`minimum_pairs=2`, `minimum_improvements=2`,
`minimum_normal_successes=2`, `alpha=0.26`). The original failing report is
retained at
[`evidence/p1.1/regression-frozen/report.md`](../evidence/p1.1/regression-frozen/report.md).
The eight-seed holdout gate, its thresholds, code, seeds, raw episodes, and
all primary outcomes were unchanged. The holdout report at
[`evidence/p1.1/holdout/report.md`](../evidence/p1.1/holdout/report.md) is
the basis of the effect claim.
