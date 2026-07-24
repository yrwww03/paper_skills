---
name: experiment-manager
description: 管理对比实验，每个实验只改变一个变量，记录完整配置与结果。Use when the user wants to design, run, track, or compare experiments against a verified reproduction baseline.
---

# Experiment Manager

Manage controlled experiments against a verified reproduction baseline. Each experiment changes exactly one primary factor and records every artifact needed for reproducibility.

## Principles

1. **Single variable**: One experiment changes exactly one primary factor. If multiple factors change, it is a new sub-baseline, not a controlled experiment.
2. **Fixed protocol**: Before starting formal comparisons, freeze data split, metrics, and primary training budget. Do not change metrics or data splits because results are unfavorable.
3. **Traceable**: Every experiment references its baseline, hypothesis, and expected impact. Every result traces to config, code version, data version, command, log, and seed.
4. **Honest recording**: Save failed, neutral, and successful results. Never discard a result to make a method look better.

## Project directory structure

```
30_Projects/<project>/
├── project-card.md              <-- created by research-pipeline or manually
├── Reproduction/
│   └── results.md               <-- created by paper-reproduce
├── Experiments/
│   ├── registry.md              <-- experiment registry (this skill)
│   ├── configs/                 <-- frozen config snapshots
│   └── reports/                 <-- per-experiment reports
└── Decisions/
    └── decision-log.md          <-- research-pipeline decisions
```

Runtime logs, model weights, and large data stay in the code project directory. Vault only stores paths, config summaries, and conclusions.

## Experiment record

Each experiment follows this structure in `30_Projects/<project>/Experiments/registry.md`:

```markdown
## EXP-<sequential-ID>

- **Date**: <YYYY-MM-DD HH:mm>
- **Parent**: <EXP-ID of the baseline or preceding experiment, or `baseline`>
- **Hypothesis**: <what claim does this test?>
- **Single change**: <exactly one thing changed from parent>
- **Config snapshot**: `30_Projects/<project>/Experiments/configs/exp-<id>.yaml` or `--`
- **Code version**: <commit>
- **Data version**: <dataset commit/date, or -- if unchanged>
- **GPU**: <count × type>
- **Seed**: <value or range>
- **Command**: ```<shell command>```
- **Log path**: <path to log file or -- if external>
- **Weight path**: <path to saved weights or -- if discarded>
- **Metrics**: <key metric table>

| Metric | Parent (baseline) | This experiment | Delta |
|--------|-------------------|-----------------|-------|
| ...    | ...               | ...             | ...   |

- **Status**: invalid | failed | uncertain | supported
- **Conclusion**: <what did this experiment show?>
- **Next step**: <what experiment should follow, or `stop`>

### Notes
<free-text observations, unexpected behaviors, or failure reasons>
```

### Status definitions

| Status | Meaning |
|--------|---------|
| `invalid` | Run or metric protocol error; result cannot be used for comparison. |
| `failed` | Experiment completed correctly but did not support the hypothesis. |
| `uncertain` | Change smaller than noise floor, or insufficient evidence. |
| `supported` | Multiple runs (≥3) stably support the hypothesis within the fixed protocol. |

## Automated output

After a set of experiments, generate these comparison artifacts in `30_Projects/<project>/Experiments/reports/`:

### Baseline comparison table

| Method / Variant | Metric 1 | Metric 2 | Metric 3 | vs Baseline |
|------------------|----------|----------|----------|-------------|
| <baseline>       | --       | --       | --       | --          |
| EXP-01           | --       | --       | --       | +x% / -x%   |

### Ablation table

| Variant | Metric 1 | Metric 2 | Metric 3 | vs Full method |
|---------|----------|----------|----------|----------------|
| Full method | -- | -- | -- | -- |
| − component A | -- | -- | -- | -- |
| − component B | -- | -- | -- | -- |

### Cost table

| Experiment | GPU hours | Data used | Notes |
|------------|-----------|-----------|-------|
| Baseline   | --        | --        | --    |
| EXP-01     | --        | --        | --    |

### Failure reasons table

| Experiment | Expected | Actual | Failure reason |
|------------|----------|--------|----------------|
| EXP-02     | --       | --     | --             |

### Typical case list

<Selected representative success and failure cases with qualitative comparison.>

## Boundaries

- This skill does not run reproduction; it manages experiments on top of an already-verified baseline from `paper-reproduce`.
- Experiments must always reference a completed baseline or a parent experiment.
- The `invalid` status means the run itself was flawed; do not convert an `invalid` result into a `failed` one to salvage a comparison.
- Do not discard runs that contradict the hypothesis — they are `failed`, not erased.
- If a config differs from the parent in more than one factor, split it into multiple sequential experiments.
