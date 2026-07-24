---
name: research-pipeline
description: 编排研究流水线：研究任务卡 → 阅读等级 → 复现 → 实验 → 投稿判断。只做编排和门槛判断，不复制其他 skills 的技术内容。Use when the user asks to start or advance a research project through the complete pipeline, or to check which gate a project is currently at.
---

# Research Pipeline

Lightweight orchestration across `shuidao-skill`, paper-reading skills, `paper-reproduce`, and `experiment-manager`. This skill only manages call order, gate checks, and next-step recommendations. It does not implement paper analysis, figure extraction, search, reproduction commands, or experiment configuration — those belong to the respective specialized skills.

## Pipeline stages

| Stage | Owner skill | Gate | Output |
|-------|-------------|------|--------|
| 0. Project card | research-pipeline | — | `30_Projects/<project>/project-card.md` |
| 1. Task card | shuidao-skill | — | Research task card fields |
| 2. Paper discovery | start-my-day / conf-papers | — | L0 candidate list |
| 3. Screening | paper-analyze (L1) | — | Screening decision |
| 4. Core reading | paper-analyze (L2) | — | Core reading note |
| 5. Full audit | paper-analyze (L3) | 相关性门 | Claim—evidence matrix |
| 6. Reproduction prep | paper-analyze (L4) | 复现性门 | Reproduction checklist |
| 7. Reproduction | paper-reproduce | 基线门 | Baseline results |
| 8. Experiments | experiment-manager | — | Experiment registry |
| 9. Improvement loop | experiment-manager | 改进门 | Ablation & comparison |
| 10. Writing check | research-pipeline | 投稿门 | Writing readiness |

## Five gates (decision-only)

Each gate returns `continue`, `revise`, or `stop` with a reason and next step. These gates come from the shuidao-skill research card reference and are evaluated here for pipeline flow control.

1. **相关性门** (Relevance gate, after L0/L1): Paper not directly related to the current课题 → `stop`. Return to discovery.
2. **复现性门** (Reproducibility gate, before L4): No available data, trusted code, or clear implementation details → `revise`, downgrade paper role to `只需知道`, and do not enter L4.
3. **基线门** (Baseline gate, before full reproduction): Smoke test or subset metric fails → `stop` or `revise`. Do not start full baseline.
4. **改进门** (Improvement gate, during experiments): No clear mechanism, minimal experiment, or stable gain from a module → `stop`. Stop investing in that module.
5. **投稿门** (Submission gate, before writing): Only proceed to writing if fair comparison, ablation, failure cases, and traceable config exist. Otherwise → `revise`.

## Runtime gate evaluation flow

When advancing a live project, perform this check in order:

1. **Load project state**
   - Read `30_Projects/<project>/project-card.md` and infer `current_stage`.
   - Read latest entry from `30_Projects/<project>/Decisions/decision-log.md` (if exists).
   - Confirm required evidence paths for the next gate.

2. **Evaluate the relevant gate contract**

| Gate owner in this pipeline | Runtime check inputs | Fail return | Success return |
|---|---|---|---|
| Relevant gate | Research task card and at least one paper in L0/L1 selection. If clear topic mismatch appears, set `stop`. | `stop` + reason + `next_step="revise task card"` | `continue` |
| Reproducibility gate | `paper-analyze` L4 style checklist exists and includes `code`, `data`, `preprocessing`, `environment`, `risk`, `min_hours`. | `revise` | `continue` |
| Baseline gate | Stage 4/5/6/7 artifacts exist and are status-coded. If smoke or subset fails, return `stop` or `revise` with exact failure. | `stop`/`revise` | `continue` |
| Improvement gate | `Experiments/registry.md` has at least one **valid** baseline and one comparison experiment before progress claim. | `stop` for no stable gain | `continue` |
| Submission gate | `Experiments/reports/*` includes baseline comparison, ablation, failure reasons, and typical cases; latest reproduction verdict is READY. | `revise` | `continue` |

3. **Emit a decision record**
   - If required evidence is missing, return `decision: revise` with reason and `next_step` for the missing artifacts.
   - Always include the gate name, evidence keys, and one concrete next command.

## Recommended decision log format

`30_Projects/<project>/Decisions/decision-log.md` should append one block per decision:

```markdown
## Decision Log: <YYYY-MM-DD HH:MM>

- **Date**: <ISO time>
- **Project**: <project>
- **Current Stage**: <0-10>
- **Decision**: continue | revise | stop
- **Gate**: <one of five gate names>
- **Reason**: <short reason>
- **Next Step**: <specific action>
- **Evidence**:
  - <path / check 1>
  - <path / check 2>
```

Use one log entry per gate evaluation; do not overwrite prior entries.

## Runtime helper script

If automation is available, call:

```bash
python evil-read-arxiv-skills/research-pipeline/scripts/gate_evaluator.py \
  --project-card 30_Projects/<project>/project-card.md \
  --decision-log 30_Projects/<project>/Decisions/decision-log.md \
  --project-stage 6 \
  --as-json
```

The script returns `continue/revise/stop` and the recommended next command.

## Pipeline execution

### Start a project

1. Ask the user for the research goal, deadline, available compute, and dataset.
2. Create `30_Projects/<project>/project-card.md` with these fields:

```markdown
# Project Card: <project name>

- **目标**: <research goal>
- **投稿目标**: <target venue>
- **最晚投稿时间**: <YYYY-MM-DD>
- **每日时间**: <hours>
- **GPU**: <count and type>
- **数据集**: <dataset name and access status>
- **基线论文**: <paper title / arxiv ID, or pending>
- **状态**: <pipeline stage name>
- **上次更新时间**: <YYYY-MM-DD>
```

3. Ask the user or `shuidao-skill` to fill in a research task card in `30_Projects/<project>/project-card.md`.
4. Proceed to paper discovery.

### Advance to the next stage

When the user asks to advance, check the current stage's gate:

- If the gate returns `stop`, explain why and suggest alternatives.
- If `revise`, explain what needs to change and how.
- If `continue`, recommend which skill to call next with the required parameters.
- Do not call the next skill automatically unless the user explicitly approves the next stage and its parameters.

### Pipeline status check

When the user asks "where is my project", read `30_Projects/<project>/project-card.md` and report:

- Current pipeline stage.
- Which gates have passed and which are pending.
- What the next recommended action is and which skill would handle it.
- Any blocked gates with reasons.

## Boundaries

- This skill only orchestrates and gates. It does not run paper analysis, image extraction, paper search, reproduction commands, or experiment configs.
- Gate decisions must reference the evidence produced by the owning skill, not reproduce the evidence check itself.
- The pipeline does not automatically advance; it always waits for user approval before calling the next skill.
- All five gates must be evaluated at their respective stages; skipping a gate is not allowed.
- Project cards and decision logs are the only files this skill creates directly.
