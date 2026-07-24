#!/usr/bin/env python3
"""
Generate or update a paper reproduction card.

Reads stage result JSONs and produces/updates the markdown reproduction card
at 30_Projects/<project>/Reproduction/results.md.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List


STAGE_NAMES = [
    "Source verification",
    "Environment lock",
    "Data verification",
    "Smoke test",
    "Subset reproduction",
    "Metric protocol",
    "Full baseline",
    "Results alignment",
]


def load_stage_results(paths: List[Path]) -> Dict[str, Dict]:
    """Load multiple stage result JSONs and merge by stage name."""
    stages = {}
    for p in paths:
        if not p.is_file():
            print(f"Warning: {p} not found, skipping", file=sys.stderr)
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        stage = data.get("stage", p.stem)
        stages[stage] = data
    return stages


def validate_stage_order(stages: Dict[str, Dict]) -> List[str]:
    """Check that stages are completed in order and none are skipped."""
    errors = []
    for i, name in enumerate(STAGE_NAMES):
        stage_data = stages.get(name)
        if stage_data is None:
            if i == 0:
                errors.append(f"Stage 1 ({name}) has no data; reproduction cannot start.")
            break
        status = stage_data.get("status", "unknown")
        if status == "fail" and i < len(STAGE_NAMES) - 1:
            next_name = STAGE_NAMES[i + 1]
            if next_name in stages:
                errors.append(
                    f"Stage {i+1} ({name}) failed but Stage {i+2} ({next_name}) has data. "
                    "Downstream stages blocked by failure."
                )
    return errors


def format_stage_table(stages: Dict[str, Dict]) -> str:
    """Format the stage records table."""
    lines = ["| Stage | Status | Key Output |", "|-------|--------|------------|"]
    for name in STAGE_NAMES:
        data = stages.get(name, {})
        status = data.get("status", "not_started")
        key = data.get("key_output", data.get("output", "not_recorded"))
        if len(str(key)) > 60:
            key = str(key)[:57] + "..."
        lines.append(f"| {name} | {status} | {key} |")
    return "\n".join(lines)


def format_metrics_table(metrics: Dict[str, Dict[str, float]]) -> str:
    """Format per-category metrics table from full baseline."""
    if not metrics:
        return ""
    lines = ["| Category | Metric | Expected | Actual | Delta |", "|----------|--------|----------|--------|-------|"]
    for cat, vals in metrics.items():
        expected = vals.get("expected", "not_set")
        actual = vals.get("actual", "not_set")
        delta = vals.get("delta", "not_set")
        metric_name = vals.get("metric_name", "primary")
        lines.append(f"| {cat} | {metric_name} | {expected} | {actual} | {delta} |")
    return "\n".join(lines)


def format_discrepancies(discrepancies: List[Dict]) -> str:
    """Format discrepancy explanations."""
    if not discrepancies:
        return "None."
    lines = []
    for d in discrepancies:
        metric = d.get("metric", "unknown")
        expected = d.get("expected", "?")
        actual = d.get("actual", "?")
        reason = d.get("reason", "pending")
        lines.append(f"- **{metric}**: expected {expected}, got {actual} - {reason}")
    return "\n".join(lines)


def make_verdict(stages: Dict[str, Dict]) -> str:
    """Determine baseline verdict based on stage results."""
    for name in STAGE_NAMES:
        data = stages.get(name)
        if data and data.get("status") == "fail":
            return f"**NOT READY** blocked at Stage {STAGE_NAMES.index(name) + 1} ({name})."
    last_stage = stages.get(STAGE_NAMES[-1])
    if last_stage and last_stage.get("status") == "pass":
        return "**READY** for experiment use."
    return "**NOT READY** reproduction incomplete."


def main():
    parser = argparse.ArgumentParser(
        description="Generate/update reproduction card at 30_Projects/<project>/Reproduction/results.md"
    )
    parser.add_argument("--project", required=True, help="Project name (creates in 30_Projects/<project>/Reproduction/)")
    parser.add_argument("--paper-title", help="Paper title")
    parser.add_argument("--arxiv-id", help="ArXiv ID or DOI")
    parser.add_argument("--source-url", help="Code repository URL")
    parser.add_argument("--commit", help="Source commit hash")
    parser.add_argument("--license", default="unknown", help="Code license")
    parser.add_argument("--environment", help="Key environment info (Python, framework, CUDA)")
    parser.add_argument("--data", help="Dataset and access status")
    parser.add_argument("--gpu", help="GPU count and type")
    parser.add_argument("--stage-results", nargs="*", type=Path, default=[], help="Stage result JSON files")
    parser.add_argument(
        "--metrics",
        type=Path,
        help="JSON file with per-category metrics: {category: {expected, actual, delta, metric_name}}",
    )
    parser.add_argument(
        "--discrepancies",
        type=Path,
        help="JSON file with discrepancy explanations: [{metric, expected, actual, reason}]",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Override output path (default: 30_Projects/<project>/Reproduction/results.md)",
    )
    args = parser.parse_args()

    stages = load_stage_results(args.stage_results or [])
    errors = validate_stage_order(stages)

    if args.output:
        output_path = args.output
    else:
        vault = Path.cwd()
        output_path = vault / f"30_Projects/{args.project}/Reproduction/results.md"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    metrics = {}
    if args.metrics and args.metrics.is_file():
        metrics = json.loads(args.metrics.read_text(encoding="utf-8"))
    discrepancies = []
    if args.discrepancies and args.discrepancies.is_file():
        discrepancies = json.loads(args.discrepancies.read_text(encoding="utf-8"))

    lines = ["# Reproduction Results" + (f": {args.paper_title}" if args.paper_title else ""), ""]
    lines.append("## Metadata")
    lines.append("")
    lines.append(f"- **Paper**: {args.paper_title or 'unknown'} ({args.arxiv_id or 'no ID'})")
    lines.append(f"- **Source**: {args.source_url or 'unknown'} @ {args.commit or 'unknown'}")
    lines.append(f"- **License**: {args.license}")
    lines.append(f"- **Environment**: {args.environment or 'unknown'}")
    lines.append(f"- **Data**: {args.data or 'unknown'}")
    lines.append(f"- **GPU**: {args.gpu or 'unknown'}")
    lines.append("")
    lines.append("## Stage Records")
    lines.append("")
    lines.append(format_stage_table(stages))
    lines.append("")

    if errors:
        lines.append("### Stage Order Violations")
        lines.append("")
        for err in errors:
            lines.append(f"- {err}")
        lines.append("")

    if metrics:
        lines.append("## Full Baseline Results")
        lines.append("")
        lines.append(format_metrics_table(metrics))
        lines.append("")

    if discrepancies:
        lines.append("## Discrepancies")
        lines.append("")
        lines.append(format_discrepancies(discrepancies))
        lines.append("")

    lines.append("## Baseline Verdict")
    lines.append("")
    lines.append(make_verdict(stages))
    lines.append("")
    lines.append(f"*Card generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Reproduction card written to {output_path}")
    print(f"Verdict: {make_verdict(stages)}")

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
