---
name: paper-reproduce
description: 按阶梯流程复现论文基线，从冒烟测试到完整结果对齐。Use when the user asks to reproduce a paper baseline, run smoke tests, or verify official results for a paper that has passed L4 readiness.
---

# Paper Reproduction

Reproduce a paper baseline through gated stages. Each stage must pass before the next may begin. All results are recorded in the Vault project directory under `30_Projects/<project>/Reproduction/`.

## Input

- L4 reproduction-ready note from `paper-analyze` (with inputs, preprocessing, environment, model, hyperparameters, metrics, official results, minimum success criteria, and risks).
- Code repository path or URL.
- Local project path (where the code will be cloned or already exists).
- Dataset path(s).
- Available GPU count and type.

## Stage gates

Stages are sequential. A stage that fails forbids the next stage from starting.

### Stage 1: Source verification

1. Verify official code repository, stated paper version, license, and submitted commit hash.
2. If the repository has multiple versions, confirm which one matches the paper.
3. Record: `source_url`, `commit`, `license`, `paper_version`, `verified_date`.

### Stage 2: Environment lock

1. Lock Python version, framework version, CUDA version, and all core dependencies.
2. Use `requirements.txt`, `environment.yaml`, `Dockerfile`, or manual lock as available.
3. If the official environment cannot be reproduced, document the drift and why it is acceptable.
4. Record: `python`, `framework`, `cuda`, `dependencies` (key ones), `lock_method`, `drift_notes`.

### Stage 3: Data verification

1. Verify data source, expected directory structure, file count, and checksum if provided.
2. Verify preprocessing reproduces the expected input shape and format.
3. If data is not publicly available, document access status and fallback.
4. Record: `data_source`, `expected_count`, `actual_count`, `checksum_match`, `preprocessing_verified`, `access_status`.

### Stage 4: Smoke test

1. Run a single sample or single batch (forward pass only, or forward + loss).
2. Confirm no runtime errors (CUDA OOM, shape mismatch, NaN, etc.).
3. If smoke fails, block Stage 5. Report the error and stop.
4. Record: `batch_size`, `status` (pass/fail), `error_log` (if failed), `runtime_seconds`.

### Stage 5: Single-category / subset reproduction

1. Run training or evaluation on one category or a small data subset.
2. Compare result against the paper's reported metric for that category/subset.
3. If the result deviates from the minimum success criterion, block Stage 6.
4. Record: `category_or_subset`, `expected_metric`, `actual_metric`, `deviation`, `status`, `config_used`.

### Stage 6: Metric protocol verification

1. Confirm the metric implementation matches the paper's definition (e.g., AUROC computation, PRO score, threshold protocol).
2. If the metric protocol cannot be confirmed, the run cannot claim reproduction success.
3. Record: `metric_name`, `implementation_verified`, `protocol_notes`, `status`.

### Stage 7: Full baseline

1. Run the full training/evaluation on all categories or the complete dataset.
2. Use the verified environment, data, metric protocol, and the same config from Stage 5.
3. Record: `full_command`, `config_snapshot`, `total_runtime`, `per_category_results`, `aggregated_results`.

### Stage 8: Results alignment

1. Compare full results against the paper's reported tables.
2. Explain any discrepancy > 2% relative or > 0.5 points absolute (whichever is smaller).
3. If results align within tolerance, the baseline is ready for experiment use.
4. Record: `paper_table_reference`, `aligned_metrics`, `discrepancies`, `alignment_verdict`.

## Reproduction card template

After completing reproduction, create or update `30_Projects/<project>/Reproduction/results.md`:

```markdown
# Reproduction Results: <Paper Title>

- **Paper**: <title> (<arxiv_id or DOI>)
- **Source**: <repository URL> @ <commit>
- **License**: <license>
- **Environment**: Python <version>, <framework> <version>, CUDA <version>
- **Data**: <dataset> (<access status>)
- **GPU**: <count> × <type>

## Stage Records

| Stage | Status | Key Output |
|-------|--------|------------|
| 1. Source verification | pass/fail | commit, license |
| 2. Environment lock | pass/fail | key dependencies |
| 3. Data verification | pass/fail | count, checksum |
| 4. Smoke test | pass/fail | runtime |
| 5. Subset reproduction | pass/fail | metric vs expected |
| 6. Metric protocol | pass/fail | verification notes |
| 7. Full baseline | pass/fail | full results |
| 8. Results alignment | pass/fail | alignment verdict |

## Full Baseline Results

<per-category and aggregated metrics>

## Discrepancies

<if any>

## Baseline Verdict

**READY** / **NOT READY** for experiment use. If NOT READY, state which stage blocks and why.
```

## Boundaries

- This skill only runs reproduction; it does not design experiments, compare methods beyond the paper's own baselines, or suggest improvements.
- Stage 4 failure blocks all further stages. Stage 5 failure blocks Stage 7.
- If the official code or data is unavailable after reasonable search, state `不可获得` and stop; do not attempt to reimplement from the paper description alone.
- Do not modify the paper's code architecture. Only change configuration, paths, and environment to match local setup.
- Record all commands run so that another person (or the same user later) can replay them exactly.
