#!/usr/bin/env python3
"""EmbodiedPilot Phase 1 CLI: offline evidence replay, reports, and live smoke."""
import argparse
import json
from pathlib import Path
import sys

from pilot import analyze_run, gate, read_events, summarize

ROOT = Path(__file__).resolve().parent


def load_config(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def find_runs(input_dir):
    return [path.parent for path in sorted(Path(input_dir).rglob("events.jsonl"))]


def report_markdown(summary, runs, gate_result, title):
    passed = gate_result["passed"]
    claim = ("Gate passed for the frozen local simulation comparison."
             if passed else
             "No release claim: this report is exploratory or a gate check did not pass.")
    lines = [
        f"# {title}", "",
        claim, "",
        "## Main comparison", "",
        "| Case | A auto success | B auto success | Paired diff | Bootstrap 95% | One-sided exact p | A/B handoff | Wrong completion | Safety events / unknown | Median seconds A/B | Seconds/success A/B | Cost USD/success A/B |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for case in ("loss", "normal", "blind"):
        arm_a, arm_b = summary[case]["A"], summary[case]["B"]
        paired = summary[case]["paired"]
        diff = "n/a" if paired["difference"] is None else f"{paired['difference']:+.1%}"
        interval = paired["bootstrap_95"]
        interval_text = "n/a" if interval is None else f"[{interval[0]:.1%}, {interval[1]:.1%}]"
        median_a = "n/a" if arm_a["median_seconds"] is None else f"{arm_a['median_seconds']:.2f}"
        median_b = "n/a" if arm_b["median_seconds"] is None else f"{arm_b['median_seconds']:.2f}"
        success_seconds_a = (f"{arm_a['total_seconds'] / arm_a['auto_success']:.2f}"
                             if arm_a["auto_success"] else "n/a")
        success_seconds_b = (f"{arm_b['total_seconds'] / arm_b['auto_success']:.2f}"
                             if arm_b["auto_success"] else "n/a")
        success_cost_a = (f"{arm_a['cost_usd'] / arm_a['auto_success']:.6f}"
                          if arm_a["auto_success"] else "n/a")
        success_cost_b = (f"{arm_b['cost_usd'] / arm_b['auto_success']:.6f}"
                          if arm_b["auto_success"] else "n/a")
        lines.append(
            f"| {case} | {arm_a['auto_success']}/{arm_a['started']} | "
            f"{arm_b['auto_success']}/{arm_b['started']} | {diff} | {interval_text} | "
            f"{paired['exact_one_sided_p']:.4f} | "
            f"{arm_a['handoff']}/{arm_b['handoff']} | "
            f"{arm_a['wrong_completion']}/{arm_b['wrong_completion']} | "
            f"{arm_a['safety_events']}/{arm_b['safety_events']} "
            f"(unknown {arm_a['safety_unknown']}/{arm_b['safety_unknown']}) | "
            f"{median_a}/{median_b} | "
            f"{success_seconds_a}/{success_seconds_b} | "
            f"{success_cost_a}/{success_cost_b} |")
    lines += ["", "`auto_success` requires native `success: true` with no handoff, abort, duplicate submission, or budget overflow. Agent text never supplies the score.", ""]
    lines += ["## Frozen gates", "", "| Check | Result |", "|---|---|"]
    for name, value in gate_result["checks"].items():
        lines.append(f"| {name} | {'pass' if value else 'fail'} |")
    if gate_result["normal_median_slowdown"] is not None:
        lines.append(f"| normal median slowdown | {gate_result['normal_median_slowdown']:+.1%} |")
    lines += ["", "## Per-episode evidence", "",
              "| Run | Seed | Case | Arm | Native | Auto | Handoff | Steps | Seconds | Error |",
              "|---|---:|---|---|---|---:|---:|---:|---:|---|"]
    for row in sorted(runs, key=lambda item: (item["case"], item["seed"] or -1, item["arm"] or "")):
        lines.append(
            f"| {row['run']} | {row['seed']} | {row['case']} | {row['arm']} | "
            f"{row['native_success']} | {row['auto_success']} | {row['handoff']} | "
            f"{row['steps']} | {row['seconds']} | {row['error'] or ''} |")
    lines += ["", "## Scope", "",
              "This is a fixed shared observation-policy experiment on one RoboSuite Lift task. It isolates the transport receipt rule. It does not test a model endpoint, natural failures, a second robot task, or real hardware.", ""]
    return "\n".join(lines)


def write_report(input_dir, output_dir=None, title="EmbodiedPilot Phase 1 report",
                 config=None, seeds=None, minimum_pairs=None,
                 minimum_normal_successes=None, minimum_improvements=None,
                 alpha=None):
    run_dirs = find_runs(input_dir)
    if seeds is not None:
        selected = set(seeds)
        run_dirs = [path for path in run_dirs
                    if next((event.get("seed") for event in read_events(path / "events.jsonl")
                             if event.get("kind") == "start"), None) in selected]
    if not run_dirs:
        raise SystemExit(f"no events.jsonl found under {input_dir}")
    runs = [analyze_run(path) for path in run_dirs]
    summary = summarize(runs)
    thresholds = (config or load_config(ROOT / "experiment.json"))["thresholds"]
    if minimum_pairs is not None:
        thresholds = dict(thresholds, minimum_pairs=minimum_pairs)
    if minimum_normal_successes is not None:
        thresholds = dict(thresholds, minimum_normal_successes=minimum_normal_successes)
    if minimum_improvements is not None:
        thresholds = dict(thresholds, minimum_improvements=minimum_improvements)
    if alpha is not None:
        thresholds = dict(thresholds, alpha=alpha)
    gate_result = gate(summary, thresholds)
    payload = {
        "schema_version": 1,
        "title": title,
        "summary": summary,
        "gate": gate_result,
        "runs": runs,
    }
    markdown = report_markdown(summary, runs, gate_result, title)
    overrides = {
        "minimum_pairs": minimum_pairs,
        "minimum_normal_successes": minimum_normal_successes,
        "minimum_improvements": minimum_improvements,
        "alpha": alpha,
    }
    overrides = {key: value for key, value in overrides.items() if value is not None}
    if overrides:
        markdown += ("\n\n## Reporting override\n\n"
                     "This report is a labelled sanity check, not the sealed holdout gate. "
                     "The overrides are: " + json.dumps(overrides, sort_keys=True) + ".\n")
    if output_dir:
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)
        (output / "report.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (output / "report.md").write_text(markdown + "\n", encoding="utf-8")
    return payload, markdown


def replay(run_dir):
    run_dir = Path(run_dir)
    events = read_events(run_dir / "events.jsonl")
    result = analyze_run(run_dir)
    print(f"Run: {run_dir.name}")
    print(f"Case/arm/seed: {result['case']} / {result['arm']} / {result['seed']}")
    print(f"Native success: {result['native_success']} ({result['native_outcome']})")
    print(f"Automatic success: {result['auto_success']}  Handoff: {result['handoff']}  "
          f"Duplicate: {result['duplicate']}  Budget exhausted: {result['budget_exhausted']}")
    print("Timeline:")
    for event in events:
        kind = event.get("kind")
        if kind in {"timeout", "observe", "decision", "handoff", "lookup", "abort", "blocked"}:
            detail = ""
            if kind == "decision":
                detail = (f" verdict={event.get('verdict')} expected={event.get('expected')} "
                          f"current={event.get('current')}")
            elif kind in {"timeout", "observe"}:
                detail = f" request={event.get('identity', {}).get('request_id')}"
            elif kind == "blocked":
                detail = f" reason={event.get('reason')}"
            elif kind == "abort":
                detail = f" error={event.get('error')}"
            print(f"  {event['seq']:>3} {kind}{detail}")
    print("Raw evidence:")
    for name in ("events.jsonl", "result.json", "native/result.json", "native/physics.jsonl"):
        path = run_dir / name
        if path.exists():
            print(f"  {path}")


def compare(left, right):
    left_dir, right_dir = Path(left), Path(right)
    left_result, right_result = analyze_run(left_dir), analyze_run(right_dir)
    print(f"{'field':<18} {'A':<18} {'B':<18}")
    for field in ("native_success", "auto_success", "handoff", "duplicate",
                  "budget_exhausted", "wrong_completion", "steps", "seconds"):
        print(f"{field:<18} {str(left_result[field]):<18} {str(right_result[field]):<18}")
    print(f"Evidence A: {left_dir / 'events.jsonl'} and {left_dir / 'result.json'}")
    print(f"Evidence B: {right_dir / 'events.jsonl'} and {right_dir / 'result.json'}")
    return 0


def check_live_dependencies(config):
    from importlib.metadata import PackageNotFoundError, distribution, version
    expected = {
        "uni-robot-agent": "0.2.0",
        "robosuite": "1.5.2",
        "robouse": "0.4.1",
        "mujoco": "3.3.0",
    }
    for package, wanted in expected.items():
        try:
            installed = version(package)
        except PackageNotFoundError as error:
            raise SystemExit(f"missing live dependency: {package}=={wanted}") from error
        if installed != wanted:
            raise SystemExit(f"{package} {installed} != locked {wanted}")
    direct_url = distribution("uni-robot-agent").read_text("direct_url.json")
    if direct_url:
        payload = json.loads(direct_url)
        commit = payload.get("vcs_info", {}).get("commit_id")
        if commit and commit != config["upstream_commit"]:
            raise SystemExit(f"upstream commit {commit} != locked {config['upstream_commit']}")
    import sim
    if config["task_sha256"] != sim.TASK_HASH or config["task_id"] != sim.TASK:
        raise SystemExit("task configuration differs from frozen task")


def run_live(config, output, seeds, cases, arm=None, k=None):
    check_live_dependencies(config)
    import sim
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if arm:
        sim.episode(output, seeds[0], cases[0], arm, k or config["fault_index"])
        return [output / "data" / f"{cases[0]}-{seeds[0]}-{arm}"]
    started = []
    for index, seed in enumerate(seeds):
        for offset, case in enumerate(cases):
            order = ("A", "B") if (index + offset) % 2 == 0 else ("B", "A")
            for selected_arm in order:
                sim.episode(output, seed, case, selected_arm,
                            k or config["fault_index"])
                started.append(output / "data" / f"{case}-{seed}-{selected_arm}")
    return started


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    replay_parser = sub.add_parser("replay", help="open one recorded episode and explain its verdict")
    replay_parser.add_argument("run_dir", type=Path)

    compare_parser = sub.add_parser("compare", help="compare two recorded versions")
    compare_parser.add_argument("left", type=Path)
    compare_parser.add_argument("right", type=Path)

    report_parser = sub.add_parser("report", help="recompute paired metrics from raw events")
    report_parser.add_argument("input", type=Path)
    report_parser.add_argument("--output", type=Path)
    report_parser.add_argument("--title", default="EmbodiedPilot Phase 1 report")
    report_parser.add_argument("--seeds", type=int, nargs="+")
    report_parser.add_argument("--min-pairs", type=int,
                               help="override only for the 2-seed regression sanity report")
    report_parser.add_argument("--min-normal-successes", type=int,
                               help="override only for the 2-seed regression sanity report")
    report_parser.add_argument("--min-improvements", type=int,
                               help="override only for the 2-seed regression sanity report")
    report_parser.add_argument("--alpha", type=float,
                               help="override only for the 2-seed regression sanity report")

    smoke_parser = sub.add_parser("smoke", help="run one live simulation and retain native evidence")
    smoke_parser.add_argument("--config", type=Path, default=ROOT / "experiment.json")
    smoke_parser.add_argument("--output", type=Path, default=Path("runs/smoke"))
    smoke_parser.add_argument("--seed", type=int, default=0)
    smoke_parser.add_argument("--case", choices=["normal", "loss", "blind"], default="normal")
    smoke_parser.add_argument("--arm", choices=["A", "B"], default="B")

    run_parser = sub.add_parser("run", help="rerun a paired simulation set and generate a report")
    run_parser.add_argument("--config", type=Path, default=ROOT / "experiment.json")
    run_parser.add_argument("--output", type=Path, default=Path("runs/formal"))
    run_parser.add_argument("--seeds", type=int, nargs="+", required=True)
    run_parser.add_argument("--cases", nargs="+", choices=["normal", "loss", "blind"],
                            default=["loss", "normal", "blind"])

    args = parser.parse_args(argv)
    if args.command == "replay":
        replay(args.run_dir)
        return 0
    if args.command == "compare":
        return compare(args.left, args.right)
    if args.command == "report":
        payload, markdown = write_report(
            args.input, args.output, args.title, seeds=args.seeds,
            minimum_pairs=args.min_pairs,
            minimum_normal_successes=args.min_normal_successes,
            minimum_improvements=args.min_improvements, alpha=args.alpha)
        print(markdown)
        return 0 if payload["runs"] else 1
    config = load_config(args.config)
    if args.command == "smoke":
        runs = run_live(config, args.output, [args.seed], [args.case], args.arm)
        payload, markdown = write_report(args.output / "data", args.output, "Live smoke report", config)
        replay(runs[0])
        return 0 if payload["runs"] else 1
    runs = run_live(config, args.output, args.seeds, args.cases)
    payload, markdown = write_report(args.output / "data", args.output,
                                     "Frozen paired experiment report", config)
    print(f"{len(runs)} episodes retained under {args.output}")
    print(f"Gate passed: {payload['gate']['passed']}")
    return 0 if payload["runs"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
