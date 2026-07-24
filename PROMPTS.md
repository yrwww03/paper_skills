# 提示词库（可直接粘贴）

以下模板按你当前“shuidao + evil-read”双技能协同模式写好。

## 0）总开场指令（必发）

你现在作为我的论文助手，请严格按“双技能协同模式”工作：
1) 先用 `shuidao-skill` 建立/更新研究任务卡；
2) 再用 `start-my-day` 或 `conf-papers` 给出 L0 候选；
3) 我明确选定论文后才调用 `paper-analyze`；
4) 每一步做 gate 检查（continue/revise/stop）；
5) 不要自动连贯执行到 L4/复现；
6) 每次只推进一个阶段。

我已设置：
- OBSIDIAN_VAULT_PATH: D:\roway_code\文档\my\MyVault
- GPU: 4×RTX 3090 + 1×RTX 4090
- 每天可用时间: 6小时
- 截止时间: 2026-09-11

## 1）建立任务卡

请先给我一个可执行的研究任务卡：
- 研究方向/问题
- 开题目标与9月11日倒推里程碑
- 本周任务与每周成果
- 失败兜底条件

## 2）只做候选筛选（L0）

请只做 L0 筛选，不要深读，不要自动调用 paper-analyze。
给每篇输出：
- 标题 + 为什么适合
- 相关性评分（高/中/低）
- 阅读成本（低/中/高）
- 是否有官方代码/数据可见性

## 3）按会议/年份筛选（conf-papers）

请按 CVPR / ICCV / ECCV / ICLR / AAAI / NeurIPS，2024-2025，结合我的方向给我候选。
只输出 L0，不自动深读。

## 4）查重与撞题（paper-search）

请检查下面标题在 Obsidian 是否重复：
- [标题1]
- [标题2]

只输出：已有路径、analysis level、是否已读、可复用点。

## 5）第一轮阅读（paper-analyze L2）

对论文 [输入 arXiv ID / 链接] 做 L2：
- 问题、方法、实验核心结论
- 给3个关键概念的直观理解
- 是否适合我这个硬件条件

## 6）深度阅读（paper-analyze L3）

我确认做论文写作，请输出 L3：
- Claim-evidence 矩阵
- 证据与推断区分
- 局限和失败案例
- 关键图是否支持结论

## 7）复现前检查（paper-reproduce）

请先只做 Stage 1~4：
- source
- env
- data
- smoke

给我通过/失败原因与下一步命令。

## 8）实验管理（experiment-manager）

基线通过后，给我 1~3 个单变量实验计划：
- 每个实验只改一个参数/组件
- 预期影响方向
- 评估指标与停止条件

## 9）阶段总结（research-pipeline）

请输出当前阶段报告：
- 当前阶段
- 证据是否齐全
- 下一步推荐
- 是否建议 revise / stop

## 10）看产出文件（简化阅读）

请按顺序帮我读：
1. project-card
2. decision-log 最新1条
3. paper-analyze
4. Reproduction/results
5. Experiments/registry

每条只给一句“状态 + 下一步”。

## 11）投稿可行性检查

请对目标论文给出：
- 投稿难度（SCI/EI/CCF）
- 创新性（高/中/低）
- 工作量（低/中/高）
- 如果失败，最可能失败点在哪（代码/数据/指标/复现偏差）
