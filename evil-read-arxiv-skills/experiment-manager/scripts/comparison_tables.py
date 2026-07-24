#!/usr/bin/env python3
"""
Generate experiment comparison tables.

Produces baseline comparison, ablation, cost, failure-reason and typical-case
tables from experiment registry data.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List


def parse_registry(registry_text: str) -> List[Dict]:
    """Parse registry.md into a list of experiment dicts."""
    experiments: List[Dict] = []
    current = None
    current_key = None
    current_value_lines: List[str] = []

    for raw_line in registry_text.splitlines():
        line = raw_line.lstrip("\ufeff")
        if line.startswith("## EXP-"):
            if current is not None:
                if current_key and current_value_lines:
                    current[current_key] = "\n".join(current_value_lines).strip()
                experiments.append(current)
            exp_id = line.split("## EXP-", 1)[1].strip().split()[0]
            current = {"id": exp_id}
            current_key = None
            current_value_lines = []
        elif current is not None:
            field_match = re.match(r"^\s*[-*]?\s*\*\*(\w+(?: \w+)*)\*\*:\s*(.*)", line)
            if field_match:
                if current_key and current_value_lines:
                    current[current_key] = "\n".join(current_value_lines).strip()
                current_key = field_match.group(1).lower().replace(" ", "_").replace("-", "_")
                current_value = field_match.group(2).strip()
                current_value_lines = [current_value]
            elif current_key and line.strip():
                current_value_lines.append(line.strip())

    if current is not None:
        if current_key and current_value_lines:
            current[current_key] = "\n".join(current_value_lines).strip()
        experiments.append(current)

    return experiments


def extract_metrics(metrics_text: str) -> Dict[str, list]:
    """Extract metric rows from a markdown metrics table."""
    metrics: Dict[str, list] = {}
    if not metrics_text:
        return metrics

    pending_metric_name = None

    for line in metrics_text.splitlines():
        raw = line.strip()
        if not raw.startswith("|"):
            continue
        if raw.startswith("|---") or raw.startswith("| ---"):
            continue

        parts = [p.strip() for p in raw.strip("|").split("|")]
        if len(parts) < 2:
            continue
        metric_name = parts[0]
        # header-like rows: first column is metric name and usually no numeric values
        has_numeric = False
        for p in parts[1:]:
            try:
                float(p.replace("--", "0").strip())
                has_numeric = True
                break
            except ValueError:
                continue

        if metric_name.lower() in {"metric", "method / variant"}:
            continue

        # If first column is not numeric, keep it as the name context
        # for the next numeric-only row (e.g., AUROC | Base | Exp | Delta).
        is_numeric_name = False
        try:
            float(metric_name.replace("--", "0").strip())
            is_numeric_name = True
        except ValueError:
            pending_metric_name = metric_name

        values = []
        if is_numeric_name and pending_metric_name:
            metric_name = pending_metric_name
        elif pending_metric_name is None and is_numeric_name:
            # Truly unlabeled numeric line; skip
            continue

        if not has_numeric:
            continue

        for p in parts[1:]:
            try:
                values.append(float(p.replace("--", "0").strip()))
            except ValueError:
                # Non-numeric columns (e.g., metric names), skip
                continue
        if values:
            metrics[metric_name] = values

    return metrics


def generate_baseline_comparison(experiments: List[Dict]) -> str:
    if not experiments:
        return ""

    all_metrics: List[str] = []
    for exp in experiments:
        parsed = extract_metrics(exp.get("metrics", ""))
        for metric_name in parsed.keys():
            if metric_name not in all_metrics:
                all_metrics.append(metric_name)

    if not all_metrics:
        return ""

    header = "| Method / Variant | " + " | ".join(all_metrics) + " | vs Baseline |"
    separator = "|---|" * (len(all_metrics) + 2)
    lines = [header, separator]

    baseline_id = None
    for exp in experiments:
        if (exp.get("parent", "").strip().lower() in ("baseline", "baseline")):
            baseline_id = exp.get("id")
            break

    baseline_metrics = {}
    if baseline_id:
        for exp in experiments:
            if exp.get("id") == baseline_id:
                baseline_metrics = extract_metrics(exp.get("metrics", ""))
                break

    for exp in experiments:
        exp_id = exp.get("id", "??")
        name = f"EXP-{exp_id}"
        exp_metrics = extract_metrics(exp.get("metrics", ""))

        row_metrics = []
        deltas = []
        for m in all_metrics:
            metric_data = exp_metrics.get(m, [])
            val = metric_data[0] if metric_data else "--"
            row_metrics.append(str(val))
            if baseline_metrics.get(m):
                base_val = baseline_metrics[m][0] if isinstance(baseline_metrics[m], list) else baseline_metrics[m]
                if isinstance(val, (int, float)) and isinstance(base_val, (int, float)):
                    delta = val - base_val
                    deltas.append(f"{delta:+.2f}" if delta != 0 else "0.00")
                else:
                    deltas.append("--")
            else:
                deltas.append("--")

        vs_baseline = deltas[0] if deltas else "--"
        lines.append(f"| {name} | " + " | ".join(row_metrics) + f" | {vs_baseline} |")

    return "\n".join(lines)


def generate_ablation_table(experiments: List[Dict]) -> str:
    if not experiments:
        return ""

    full_id = None
    for exp in experiments:
        hypothesis = (exp.get("hypothesis", "") or "").lower()
        if "full" in hypothesis or "baseline" in exp.get("parent", "").lower():
            full_id = exp.get("id")
            break
    if not full_id:
        full_id = experiments[0].get("id")

    full_metrics = {}
    full_name = f"EXP-{full_id}"
    for exp in experiments:
        if exp.get("id") == full_id:
            full_metrics = extract_metrics(exp.get("metrics", ""))
            break

    all_metrics = list(full_metrics.keys())
    if not all_metrics:
        return ""

    header = "| Variant | " + " | ".join(all_metrics) + " | vs Full method |"
    separator = "|---|" * (len(all_metrics) + 2)
    lines = [header, separator]
    full_vals = [str(full_metrics[m][0]) if isinstance(full_metrics[m], list) else str(full_metrics[m]) for m in all_metrics]
    lines.append(f"| {full_name} (full) | " + " | ".join(full_vals) + " | -- |")

    for exp in experiments:
        if exp.get("id") == full_id:
            continue
        exp_id = exp.get("id", "??")
        name = exp.get("single_change", f"EXP-{exp_id}")[:30]
        exp_metrics = extract_metrics(exp.get("metrics", ""))
        row_vals = []
        deltas = []
        for m in all_metrics:
            metric_data = exp_metrics.get(m, [])
            val = metric_data[0] if metric_data else "--"
            row_vals.append(str(val))
            full_value = full_metrics.get(m)
            full_val_num = full_value[0] if isinstance(full_value, list) else full_value
            if isinstance(val, (int, float)) and isinstance(full_val_num, (int, float)):
                delta = val - full_val_num
                deltas.append(f"{delta:+.2f}" if delta != 0 else "0.00")
            else:
                deltas.append("--")
        vs_full = deltas[0] if deltas else "--"
        lines.append(f"| {name} | " + " | ".join(row_vals) + f" | {vs_full} |")

    return "\n".join(lines)


def generate_cost_table(experiments: List[Dict]) -> str:
    lines = ["| Experiment | GPU hours | Data used | Notes |", "|------------|-----------|-----------|-------|"]
    for exp in experiments:
        exp_id = exp.get("id", "??")
        gpu_hours = exp.get("gpu_hours", "--")
        data = exp.get("data_version", "--")
        notes = (exp.get("notes", "") or "")[:40]
        lines.append(f"| EXP-{exp_id} | {gpu_hours} | {data} | {notes} |")
    return "\n".join(lines)


def generate_failure_table(experiments: List[Dict]) -> str:
    lines = ["| Experiment | Expected | Actual | Failure reason |", "|------------|----------|--------|----------------|"]
    found = False
    for exp in experiments:
        status = (exp.get("status", "") or "").strip().lower()
        if status in ("failed", "invalid"):
            found = True
            exp_id = exp.get("id", "??")
            conclusion = (exp.get("conclusion", "") or "")[:40]
            expected = (exp.get("hypothesis", "") or "")[:40]
            lines.append(f"| EXP-{exp_id} | {expected} | -- | {conclusion} |")
    if not found:
        return "*(No failed experiments)*"
    return "\n".join(lines)


def generate_typical_cases(experiments: List[Dict]) -> str:
    cases = []
    for exp in experiments:
        if (exp.get("status", "") or "").strip().lower() == "supported":
            exp_id = exp.get("id", "??")
            change = (exp.get("single_change", "") or "")[:40]
            conclusion = (exp.get("conclusion", "") or "")[:80]
            cases.append(f"- **EXP-{exp_id}** ({change}): {conclusion}")
    if not cases:
        return "*(No supported experiments yet)*"
    return "\n".join(cases)


def main():
    parser = argparse.ArgumentParser(description="Generate experiment comparison tables")
    parser.add_argument("--registry", type=Path, required=True, help="Path to registry.md")
    parser.add_argument("--output", type=Path, help="Output directory (default: <registry_dir>/reports/)")
    args = parser.parse_args()

    if not args.registry.is_file():
        print(f"Error: {args.registry} not found", file=sys.stderr)
        sys.exit(1)

    text = args.registry.read_text(encoding="utf-8")
    experiments = parse_registry(text)
    if not experiments:
        print("No experiments found in registry.")
        return

    output_dir = args.output if args.output else args.registry.parent / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    tables = {
        "baseline_comparison.md": generate_baseline_comparison(experiments),
        "ablation.md": generate_ablation_table(experiments),
        "cost.md": generate_cost_table(experiments),
        "failure_reasons.md": generate_failure_table(experiments),
        "typical_cases.md": generate_typical_cases(experiments),
    }

    for filename, content in tables.items():
        if content:
            path = output_dir / filename
            path.write_text(content, encoding="utf-8")
            print(f"{path}")

    print(f"\n{len(experiments)} experiment(s) analyzed in {args.registry}")
    print(f"Tables written to {output_dir}/")


if __name__ == "__main__":
    main()
