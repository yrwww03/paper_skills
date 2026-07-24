# paper_skills

这是一个“研0论文写作流水线”仓库，把两套 skill 组合到一起使用：
- `shuidao-skill`：负责生存/选题/进度/策略；
- `evil-read-arxiv-skills`：负责论文发现、筛选、复现、实验等（含 `paper-reproduce`、`experiment-manager`）。

本仓库用于在本地统一管理你论文相关的工作流，配合 Obsidian 生成的笔记文件可直接追踪。

## 1. 快速开始（1 分钟）

```powershell
# 进入仓库
cd D:\roway_code\文档\my\paper_skills

# 配置 Obsidian 路径（按你的实际路径）
$env:OBSIDIAN_VAULT_PATH = "D:\roway_code\文档\my\MyVault"
```

设置好后，在 Codex/Agent 对话中按文档里的提示词依次推进，不会自动跳步。

## 2. 目录结构

```text
paper_skills/
├─ README.md
├─ USAGE.md                       # 使用方法
├─ PROMPTS.md                     # 可以直接粘贴给大模型的提示词
├─ shuidao-skill/                  # 研0生存与选题策略 skill
└─ evil-read-arxiv-skills/         # 论文发现与验证技能集
    ├─ start-my-day/
    ├─ conf-papers/
    ├─ paper-search/
    ├─ paper-analyze/
    ├─ extract-paper-images/
    ├─ paper-reproduce/
    ├─ experiment-manager/
    └─ research-pipeline/
```

## 3. 这两个 skill 如何协同

1. **shuidao-skill（上层）**
   - 建立研究目标、时间线、投稿目标；
   - 输出研究任务卡、门槛与阶段性决策。

2. **start-my-day / conf-papers（入口）**
   - 先做 L0 候选筛选，不直接深读。

3. **paper-search（查重）**
   - 检查 Obsidian 本地已有笔记是否有重复主题、已有分析程度。

4. **paper-analyze（解读）**
   - 先默认 L2；需要严谨证据再升级到 L3/L4。

5. **extract-paper-images（读图）**
   - 配合 L2/L3 深读，帮助快速理解关键机制。

6. **paper-reproduce（复现）**
   - 按阶段执行，先源码/环境/数据，后冒烟和子集复现，再看全量对齐。

7. **experiment-manager（实验）**
   - 基线完成后，做单变量对比实验与成本记录。

8. **research-pipeline（调度）**
   - 每次关键阶段给出 `continue / revise / stop` 决策，避免“凭感觉”往前跑。

## 4. 输出文件怎么看（最关键）

- `project-card.md`：当前项目目标、阶段、截止时间、硬件、目标投稿。
- `Decisions/decision-log.md`：每一步的门控决策日志（重点）。
- `Reproduction/results.md`：复现阶段是否通过，是否可进入下一阶段。
- `Experiments/registry.md`：每条实验的对照和配置、结果。
- `MyVault/20_Research/Papers/...md`：论文笔记本体（L0/L2/L3/L4 标注在 frontmatter）。

## 5. 建议你直接照着跑的顺序

```text
1) 研究任务卡（shuidao）
2) 每周候选筛选（start-my-day / conf-papers）
3) 查重核验（paper-search）
4) 选 1~2 篇做 L2（paper-analyze）
5) 可复现目标通过后执行 paper-reproduce
6) 做 1~2 个单变量实验（experiment-manager）
7) 决定投稿版本
```

## 6. 注意事项

1. 每次只推进一个阶段，不要跳级。
2. 先有 Stage 4 冒烟通过，再考虑完整复现。
3. 实验不要一次改多个变量。
4. 文件命名与证据要可追溯，便于写作时直接引用。
