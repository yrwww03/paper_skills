#!/usr/bin/env python3
"""
Experiment Registry Manager

Register, list, and detect duplicate experiment configurations.
Experiments are stored in 30_Projects/<project>/Experiments/registry.md.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


REGISTRY_HEADER = """# Experiment Registry

基线、单变量实验和对比记录。每个实验只改变一个主要因素。

"""


def read_registry(registry_path: Path) -> List[Dict]:
    """Read existing registry entries from markdown. Returns list of experiment dicts."""
    if not registry_path.is_file():
        return []

    text = registry_path.read_text(encoding="utf-8")
    experiments = []
    current = None
    current_key = None
    current_value_lines = []

    for raw_line in text.splitlines():
        line = raw_line.lstrip("\ufeff")
        # Detect experiment header: ## EXP-<ID>
        if line.startswith("## EXP-"):
            if current is not None:
                if current_key and current_value_lines:
                    current[current_key] = "\n".join(current_value_lines).strip()
                experiments.append(current)
            current = {"id": line.split("## EXP-", 1)[1].strip().split()[0]}
            current_key = None
            current_value_lines = []
        elif current is not None:
            field_match = __import__("re").match(r"^\s*[-*]?\s*\*\*(\w+(?: \w+)*)\*\*:\s*(.*)", line)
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


def find_duplicate_config(
    experiments: List[Dict], new_config: Dict
) -> Optional[Dict]:
    """Check if a config duplicates an existing experiment."""
    new_single_change = (new_config.get("single_change", "") or "").strip().lower()
    new_hypothesis = (new_config.get("hypothesis", "") or "").strip().lower()

    for exp in experiments:
        exp_change = (exp.get("single_change", "") or "").strip().lower()
        # Same single change + same hypothesis ≈ duplicate
        if exp_change and new_single_change and exp_change == new_single_change:
            exp_hypothesis = (exp.get("hypothesis", "") or "").strip().lower()
            if new_hypothesis and exp_hypothesis and new_hypothesis == exp_hypothesis:
                return exp
    return None


def format_experiment_entry(
    exp_id: str, fields: Dict[str, str]
) -> str:
    """Format a single experiment entry for the registry markdown."""
    lines = [f"## EXP-{exp_id}", ""]

    field_order = [
        "date", "parent", "hypothesis", "single_change", "config_snapshot",
        "code_version", "data_version", "gpu", "seed", "command",
        "log_path", "weight_path", "metrics", "status", "conclusion", "next_step",
    ]

    for f in field_order:
        value = fields.get(f, "—")
        display_name = f.replace("_", " ").title()
        if f == "command":
            lines.append(f"- **{display_name}**:")
            lines.append(f"  ```shell")
            lines.append(f"  {value}")
            lines.append(f"  ```")
        else:
            lines.append(f"- **{display_name}**: {value}")

    notes = fields.get("notes", "")
    if notes:
        lines.append("")
        lines.append("### Notes")
        lines.append("")
        lines.append(notes)

    lines.append("")
    return "\n".join(lines)


def next_experiment_id(experiments: List[Dict]) -> str:
    """Generate the next sequential experiment ID."""
    max_num = 0
    for exp in experiments:
        exp_id = exp.get("id", "00")
        try:
            num = int(exp_id.lstrip("0") or "0")
            max_num = max(max_num, num)
        except ValueError:
            pass
    return f"{max_num + 1:02d}"


def main():
    parser = argparse.ArgumentParser(
        description="Manage experiment registry in 30_Projects/<project>/Experiments/registry.md"
    )
    parser.add_argument("--project", required=True, help="Project name")
    parser.add_argument("--action", choices=["add", "list", "check-dup"], default="list", help="Action")
    parser.add_argument("--registry-path", type=Path, help="Override registry path")
    parser.add_argument("--json", type=Path, help="Experiment JSON file for --action add or check-dup")

    args = parser.parse_args()

    if args.registry_path:
        registry_path = args.registry_path
    else:
        vault = Path.cwd()
        registry_path = vault / f"30_Projects/{args.project}/Experiments/registry.md"

    registry_path.parent.mkdir(parents=True, exist_ok=True)

    experiments = read_registry(registry_path)

    if args.action == "list":
        if not experiments:
            print(f"No experiments found in {registry_path}")
            return
        print(f"Experiment Registry: {registry_path}")
        print(f"Total: {len(experiments)} experiment(s)\n")
        for exp in experiments:
            exp_id = exp.get("id", "??")
            hypothesis = (exp.get("hypothesis", "") or "")[:60]
            status = exp.get("status", "—")
            change = (exp.get("single_change", "") or "")[:40]
            print(f"  EXP-{exp_id} | {status:12s} | {change:40s} | {hypothesis}")

    elif args.action == "check-dup":
        if not args.json:
            print("Error: --json required for check-dup", file=sys.stderr)
            sys.exit(1)
        new_config = json.loads(args.json.read_text(encoding="utf-8-sig"))
        duplicate = find_duplicate_config(experiments, new_config)
        if duplicate:
            dup_id = duplicate.get("id", "??")
            print(f"WARNING: Duplicate configuration found: EXP-{dup_id}")
            print(f"   Single change: {duplicate.get('single_change', '?')}")
            print(f"   Hypothesis: {duplicate.get('hypothesis', '?')}")
            sys.exit(1)
        else:
            print("OK: No duplicate configuration found.")

    elif args.action == "add":
        if not args.json:
            print("Error: --json required for add", file=sys.stderr)
            sys.exit(1)
        fields = json.loads(args.json.read_text(encoding="utf-8-sig"))

        # Check for duplicates first
        duplicate = find_duplicate_config(experiments, fields)
        if duplicate:
            dup_id = duplicate.get("id", "??")
            print(f"ERROR: Refusing to add: duplicates EXP-{dup_id}")
            print(f"   Single change: {duplicate.get('single_change', '?')}")
            sys.exit(1)

        exp_id = next_experiment_id(experiments)
        fields.setdefault("date", datetime.now().strftime("%Y-%m-%d %H:%M"))

        # Read existing content or create new
        if registry_path.is_file():
            existing = registry_path.read_text(encoding="utf-8")
        else:
            existing = REGISTRY_HEADER

        entry = format_experiment_entry(exp_id, fields)
        # Append before any trailing space
        updated = existing.rstrip() + "\n\n" + entry
        registry_path.write_text(updated, encoding="utf-8")
        print(f"OK: EXP-{exp_id} added to {registry_path}")


if __name__ == "__main__":
    main()
