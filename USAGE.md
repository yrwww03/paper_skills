# 使用说明：paper_skills（shuidao + evil-read）

> 目标：用“可控流程”替代乱读论文。
> 场景：你是研0，时间紧（每天6小时），有跨学院导师背景，需要尽快产出。

## 0. 先准备环境

```bash
# Obsidian 路径
$env:OBSIDIAN_VAULT_PATH = "D:\roway_code\文档\my\MyVault"

# 进入本仓库
cd D:\roway_code\文档\my\paper_skills
```

如果你使用的是 Bash，可改为 `export OBSIDIAN_VAULT_PATH=...`。

## 1. 第一阶段：任务与目标（shuidao）

先让大模型读取 `shuidao-skill`，建立研究任务卡。任务卡建议包含：
- 研究目标（例如“工业异常检测 + 轻量改造”）
- 最晚截止（如 2026-09-11）
- 时间预算（每天6小时）
- 硬件（4×3090 + 1×4090）
- 论文目标（SCI优先，EI/CCF-B/C可备选）

### 目标输出
- `30_Projects/<project>/project-card.md`
- `30_Projects/<project>/Decisions/decision-log.md`（记录每次 gate 决策）

## 2. 第二阶段：只做候选筛选（L0）

使用 `start-my-day`（按天）或 `conf-papers`（按会议/年份）输出候选。

只做读不读：
- 不深读全文；
- 不自动调用 `paper-analyze`；
- 标记“相关度、摘要、风险、复现性”。

## 3. 第三阶段：查重与撞题（paper-search）

在 Obsidian 本地笔记中查重，避免重复劳动：
- 同名重复？
- 是否已有 L2/L3/L4 笔记？
- 是否和当前任务冲突/重复？

## 4. 第四阶段：核心阅读（paper-analyze）

对你选中的论文先做 L2。
- L2：约20分钟抓主线（问题/方法/实验/局限）
- L3：写作/投稿前，需严格证据时再做
- L4：准备复现并写出可执行清单时才做

## 5. 第五阶段：图与机制（extract-paper-images，可选）

只在 L2/L3 后抽图，不要提前抽图。
- 只对正文关键图做精讲
- 其他图先保留，不强制逐张解释

## 6. 第六阶段：复现（paper-reproduce）

当论文通过筛选并决定复现时，按以下顺序执行：
1) Source verification（源码版本核验）
2) Environment lock（环境锁定）
3) Data verification（数据核验）
4) Smoke test（冒烟测试）
5) Subset reproduction（子集复现）
6) Metric verification（指标协议核验）
7) Full baseline（完整基线）
8) Results alignment（结果对齐）

未过某阶段不继续下一阶段。

## 7. 第七阶段：实验改造（experiment-manager）

先有可复现基线后再做。
- 只改一个变量；
- 记录配置、随机种子、命令、日志路径和结果。

## 8. 第八阶段：阶段门控（research-pipeline）

每次关键切换执行 gate 检查：`continue / revise / stop`。
- continue：可继续下一阶段
- revise：补齐证据后再继续
- stop：暂缓或转向

## 9. 产出文件怎么读

### 你最该先看的五类文件
1. `30_Projects/<project>/project-card.md`
2. `30_Projects/<project>/Decisions/decision-log.md`
3. `30_Projects/<project>/Reproduction/results.md`
4. `30_Projects/<project>/Experiments/registry.md`
5. `MyVault/20_Research/Papers/...md`

### 判读逻辑
- 看看 frontmatter：`analysis_level`、`evidence_scope`、`role`、`domain`
- 看复现文件是否有 `block reason`
- 看实验是否有 baseline 对照和失败分析

## 10. 你的执行建议（适用于你现在）

- 先把候选方向缩到 1~2 个，不要分散；
- 每天6小时中只保留一个核心动作：筛选/读论文/复现之一；
- 先跑通一个 end-to-end，再决定是否扩展。
