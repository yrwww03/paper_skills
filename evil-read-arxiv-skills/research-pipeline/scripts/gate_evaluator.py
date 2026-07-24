#!/usr/bin/env python3
"""
Runtime helper for research-pipeline gate checks.

This script is a lightweight evaluator: it reads current project state and
decision log, applies the 5-gate contract, and suggests continue/revise/stop
for the next stage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple


GATES = [
    "相关性门",
    "复现性门",
    "基线门",
    "改进门",
    "投稿门",
]


def _parse_kv_markdown(path: Path) -> Dict[str, str]:
    data: Dict[str, str] = {}
    if not path.is_file():
        return data
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        m = re.match(r"^\s*[-*]\s*\*\*(.*?)\*\*:\s*(.*)\s*$", line)
        if m:
            key = m.group(1).strip().replace("\ufeff", "")
            value = m.group(2).strip()
            data[key] = value
    return data


def _read_latest_decision(log_path: Path) -> Dict[str, str]:
    """
    Read a decision log block that uses the documented decision log format.
    Returns only the latest parsed kv block.
    """
    if not log_path.is_file():
        return {}
    text = log_path.read_text(encoding="utf-8")
    blocks = re.split(r"^##\s*Decision Log:.*$", text, flags=re.MULTILINE)
    for block in reversed(blocks):
        data = {}
        for line in block.splitlines():
            m = re.match(r"^\s*[-*]\s*\*\*(.*?)\*\*:\s*(.*)\s*$", line)
            if m:
                data[m.group(1).strip()] = m.group(2).strip()
        if data:
            return data
    return {}


def _file_exists(path_hint: str) -> bool:
    return Path(path_hint).expanduser().is_file()


def evaluate_runtime_gate(project_stage: int, project: Dict[str, str], latest_decision: Dict[str, str]) -> Tuple[str, str, str]:
    """
    Runtime gate decision logic.
    Returns (decision, gate_name, rationale).
    """
    # Decision log can directly force stop/revise/continue
    if latest_decision:
        decision = latest_decision.get("Decision", "").lower()
        if decision in {"continue", "revise", "stop"}:
            return decision, latest_decision.get("Gate", "人工决策"), latest_decision.get("Reason", "来自决策日志")

    stage = project_stage
    # stage mapping: relevance->repro->baseline->improve->submission
    if stage <= 2:
        gate = GATES[0]
        return "revise", gate, "缺少任务卡或未确认 topic-alignment 判定"

    # Reproducibility gate
    if stage <= 6:
        gate = GATES[1]
        # heuristic: need checklist artifacts in project card
        paper = project.get("锥虹嚎璁烘枃") or project.get("Reproduction target", "")
        if not paper or paper == "pending":
            return "revise", gate, "未指定复现目标论文"
        return "continue", gate, "论文任务卡可继续交给 L4 复现准备"

    # Baseline gate
    if stage <= 7:
        gate = GATES[2]
        project_dir = Path(project.get("项目目录", ""))
        if project_dir:
            smoke = project_dir / "Reproduction" / "smoke_result.json"
            subset = project_dir / "Reproduction" / "subset_result.json"
            if not _file_exists(str(smoke)) and not _file_exists(str(subset)):
                return (
                    "revise",
                    gate,
                    "尚未完成烟雾测试或子集复现；请先输出 smoke/subset 结果",
                )
        return "continue", gate, "基线可进入 full baseline 或保持最小复现阻断"

    # Improvement gate
    if stage <= 9:
        gate = GATES[3]
        project_dir = Path(project.get("项目目录", ""))
        if project_dir:
            registry = project_dir / "Experiments" / "registry.md"
            if not registry.is_file():
                return "revise", gate, "缺少实验注册表，不允许开始改进宣称"
            reg_text = registry.read_text(encoding="utf-8", errors="ignore")
            if "## EXP-" not in reg_text:
                return "stop", gate, "实验尚未形成可追踪单变量对照"
        return "continue", gate, "有可追踪实验，可评估改进门"

    # Submission gate
    gate = GATES[4]
    project_dir = Path(project.get("项目目录", ""))
    if project_dir:
        reports = project_dir / "Experiments" / "reports"
        required = {"baseline_comparison.md", "ablation.md", "failure_reasons.md", "typical_cases.md"}
        if not reports.is_dir() or not required.issubset({p.name for p in reports.glob("*.md")}):
            return "revise", gate, "缺少完整报告（对照/消融/失败/案例）"
        results = project_dir / "Reproduction" / "results.md"
        if results.is_file():
            text = results.read_text(encoding="utf-8", errors="ignore")
            if "NOT READY" in text or "ready" not in text:
                return "revise", gate, "复现结果未通过 READY 判定"
    return "continue", gate, "投稿前条件满足，可进入写作准备"


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate research-pipeline gates")
    parser.add_argument("--project-card", type=Path, required=True)
    parser.add_argument("--decision-log", type=Path, required=False)
    parser.add_argument("--project-stage", type=int, default=0)
    parser.add_argument("--as-json", action="store_true", help="Print machine-readable JSON only")
    args = parser.parse_args()

    project = _parse_kv_markdown(args.project_card)
    latest_decision = _read_latest_decision(args.decision_log) if args.decision_log else {}
    decision, gate, reason = evaluate_runtime_gate(args.project_stage, project, latest_decision)

    next_step = "continue to next skill only with user approval"
    if args.project_stage < 6:
        next_step = "run shuidao-skill for L1/L2/L3/L4"
    elif args.project_stage == 6:
        next_step = "run paper-reproduce Stage 1-8"
    elif args.project_stage <= 8:
        next_step = "add experiment to Experiments/registry.md"
    elif args.project_stage <= 10:
        next_step = "generate experiment reports and complete submission checks"

    payload = {
        "decision": decision,
        "gate": gate,
        "reason": reason,
        "next_step": next_step,
        "evaluated_at": datetime.now().isoformat(timespec="seconds"),
    }

    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Decision: {decision}")
        print(f"Gate: {gate}")
        print(f"Reason: {reason}")
        print(f"Next step: {next_step}")
        print("Hint: do not auto-advance without user approval.")
    return 0 if decision in {"continue", "revise", "stop"} else 2


if __name__ == "__main__":
    sys.exit(main())
