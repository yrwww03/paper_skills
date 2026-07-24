# PatchCore 首次集成执行方案（第一篇）

目标：在 `research-pipeline` 中把 `paper-reproduce` 走完一轮最小闭环，优先验证流程是否可追踪、可复现、可中断，不在一开始追求高分。

## 研究项目信息

- `project`: `patchcore-mvtec-initial`
- `vault 目录`: `30_Projects/patchcore-mvtec-initial/`
- `compute`: 6×RTX 3090 + 1×RTX 4090（优先先 3090）
- `阅读/复现预算`: 6 小时（建议按阶段计）

## 目录约定（与 paper-reproduce / experiment-manager 对齐）

```text
30_Projects/patchcore-mvtec-initial/
├── project-card.md
├── Reproduction/
│   ├── reproduction-plan.md
│   ├── environment.md
│   ├── results.md
│   └── stage_records/
├── Experiments/
│   ├── registry.md
│   ├── configs/
│   └── reports/
└── Decisions/
    └── decision-log.md
```

## 阶段化执行（最小可交付）

### Stage 1：Source verification

1. 选择一篇可复现的工业异常检测论文（此处固定为 PatchCore）与代码仓库。
2. 记录：
   - `source_url`
   - `commit / tag`
   - `license`
3. 输出到 `Reproduction/results.md` 阶段 1。

### Stage 2：Environment lock

1. 记录 Python、框架、CUDA、核心依赖版本（可复用 `verify_environment.py` 生成报告）。
2. 输出到 `Reproduction/environment.md`，并复制 `environment_report.json` 路径到 `results.md`。

### Stage 3：Data verification

1. 使用一类或一组最小可控数据（例如 MVTec AD 某一类，如 `bottle`）验证：
   - 文件结构
   - 图像读取、标签/掩码齐套
2. 记录期望子集规模与实际规模。

### Stage 4：Smoke test（单卡）

1. 先只跑前向（或极小 batch 的训练 + 前向），确认脚本可启动、数据可读、GPU 可用。
2. 失败即止损：不得进入子集复现/全量复现。
3. 记录：
   - batch size
   - 失败日志（若有）
   - runtime（秒）

### Stage 5：Subset reproduction（单类）

1. 固定单类子集（建议 MVTec AD 的 1 个类别）
2. 跑最小训练/评估流程，得到图像级 AUROC / 像素级 AUROC。
3. 输出与论文表格子集可比项。

### Stage 6：Metric protocol verification

1. 对齐 metric 口径：AUROC、PRO、阈值、异常掩码后处理。
2. 在 `results.md` 说明 metric 实现是否与论文一致；不能一致要标注偏差与影响。

### Stage 7：Full baseline（当前阶段建议用单类别）

1. 先不直接上全类全量（避免超过预算），先定义为“最小固定基线”。  
2. 同步冻结：
   - 数据切分
   - 训练超参
   - 随机种子
   - 日志路径

### Stage 8：Results alignment

1. 输出阶段对齐情况：偏差 > 2% 的列明偏差来源（数据、实现差、资源限制、随机性）。
2. 若未对齐则给出 `NOT READY`；否则可进入实验阶段。

## 与 research-pipeline 的联动（hand-off 约束）

1. Stage 6/7 后，若 `results.md` 为 `**NOT READY**`，`research-pipeline` 应返回 `revise`。
2. 若 `**READY**` 且 `Decisions/decision-log.md` 保留完整证据，下一步进入 `experiment-manager`。
3. 实验必须先登记单变量对照，再做一条最小消融（例如特征层级、邻域半径、coreset 比例），不允许一次改 2+ 因素。

## 最小命令清单（示例）

```bash
# 证据写文件
python evil-read-arxiv-skills/paper-reproduce/scripts/verify_environment.py \
  --project-name patchcore-mvtec-initial \
  --output 30_Projects/patchcore-mvtec-initial/Reproduction/environment-report.json

# 复现结果卡（阶段汇总）
python evil-read-arxiv-skills/paper-reproduce/scripts/reproduction_card.py \
  --project patchcore-mvtec-initial \
  --output 30_Projects/patchcore-mvtec-initial/Reproduction/results.md \
  --paper-title "PatchCore"
```

## 判断标准（此项目内）

- 进入 Stage 7 之前，Stage 4 必须 PASS。
- Stage 5 与 Stage 6 任意一项失败时，可 `revise` 到小修复（如简化模型输入路径、修复标签、减小分辨率）或 `stop`。
- 任何日志条目必须指向实际文件路径，避免“口头复现”。
