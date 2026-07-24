---
name: paper-analyze
description: 深度分析 arXiv 论文、公开 PDF URL、本地 PDF、研究项目页、技术博客或普通网页，自动识别来源类型并生成带证据与图片的 Obsidian 笔记。Use when the user provides an arXiv ID/link、public PDF URL、company research page、blog URL、local PDF or existing note and asks for analysis, summary, evaluation, or knowledge-base capture.
---

# 多来源深度分析

先确定来源类型，再选择论文或网页分析结构。不得因输入含数字就假定是 arXiv，也不得给博客、公司报告或普通 PDF 伪造 arXiv 元数据。

## 解析路径

1. 将当前 SKILL.md 的父目录视为 <skill-dir>。
2. 从 OBSIDIAN_VAULT_PATH 解析 <vault>；缺失时要求用户提供 Vault 路径。
3. 验证 <vault>/20_Research/Papers，读取研究配置中的 language；缺失时使用 zh。
4. 在系统临时目录创建本次 <work>，不在 skill 目录或 Vault 中保存临时下载。

## 识别来源

始终先运行：

    <python> "<skill-dir>/scripts/resolve_source.py" --input "<user-input>" --work-dir "<work>" --output "<work>/source.json"

读取 source.json，并按 source_type 分支：

- arxiv：仅当输入是合法的 YYMM.NNNN/NNNNN、arXiv:ID 或 arxiv.org 链接时使用。保留 arxiv_id、摘要页和 PDF 链接。
- pdf_url：公开 URL 返回 PDF 内容或 PDF Content-Type。使用原始 URL，分析下载到 <work> 的 local_pdf。
- local_pdf：分析用户提供的本地 PDF。
- local_document：分析用户提供的本地研究文档。
- project_page：研究项目页或公司页面中发现明确的 Paper/PDF 链接。联合分析页面与自动下载的 selected_pdf_url；同时保留项目页和 PDF URL。
- blog：具有文章日期/作者元数据，或 URL 路径含 blog/posts/article 的 HTML。按博客结构分析，不套论文评审模板。
- webpage：其他公开 HTML 页面。按网页资料分析并标注证据边界。
- title：既不是路径、URL，也不是 arXiv ID 的文本。仅在用户确实只给标题时再搜索一手来源。

若公开页面依赖 JavaScript，resolver 提取不完整时使用 当前 agent 的网页访问能力读取页面；仍以 source.json 的 URL 和来源类型为准。

## 获取与查重

1. 在 Vault 中按 document_id、arxiv_id、规范化标题和 source_url 查重。
2. 已有笔记时保留手工内容，只局部补充。
3. 论文/PDF 分支以 PDF 原文为主要证据；项目页可补充作者、机构、代码和演示。
4. blog/webpage 分支以页面正文为主要证据；区分作者主张、引用证据与 agent 推断。
5. 无法访问全文时只分析可见内容，并明确说明缺失范围。

## 选择性阅读级别

arxiv、pdf_url、local_pdf 和 local_document 使用以下论文/研究文档级别；默认 L2。用户调用 `paper-analyze` 未指定等级时直接使用 L2，无需另行确认；用户明确指定 L1、L2、L3 或 L4 时尊重该等级。完成当前等级后，若要进入任何更高等级，必须先获得用户明确批准；不得自动升级，也不得升级到高于用户明确批准的级别。用户要求较浅级别时，不因资料充足或模型判断而自动加入更高级别的结构。

- L1 — 5分钟筛选：填写筛选结论、恰好三个理由、最大风险、下一步和停止条件。
- L2 — 20分钟核心阅读：填写必读内容、可跳过内容、3–5 个关键概念、关键图表、主要结果、局限和恰好三个理解问题；不得加入 L3 的主张—证据矩阵或 L4 的复现清单。
- L3 — 证据审计：检查全文与补充材料，核对公式、指标定义、数据划分、公平比较和作者明确局限；填写完整的主张—证据矩阵，即主张—证据—页码/图/表定位矩阵，逐项记录证据强度和状态，并用独立小节明确分开作者证据与分析推断。全文或补充材料不可得时，标记缺失范围，不得虚构已完成。
- L4 — 复现准备：填写输入、预处理、环境、模型、超参数、构建/训练、推理、指标、官方结果、最小成功标准和风险。

英文论文/研究文档笔记必须使用等价的 L1–L4 标题、字段和边界，不能删减任何级别字段。只有 arxiv、pdf_url、local_pdf 和 local_document 使用论文等级；blog、project_page、webpage 与尚未解析的一手来源 title 的 analysis_level 写为 `not_applicable`。网页来源始终保留网页/资料笔记结构，即使调用时传入 L3 或 L4，也不得加入论文专属的主张—证据矩阵、复现清单或已复现声明。

title 在解析到一手来源之前使用 title-only 资料模板，不进入论文研究模板，也不生成任何 L1–L4 区块、主张—证据矩阵或复现清单。取得一手来源后，重新按解析得到的实际 source_type 分支。

## 证据范围

frontmatter 的 evidence_scope 必须诚实描述当前实际检查范围，空模板不能声称已经检查全文：

- 论文/研究文档空模板写 `template_only; source content not yet checked`，完成阅读后才按实际页码、章节、图表或全文覆盖范围更新。
- blog、project_page 和 webpage 空模板写 `visible_page_only; source content not yet checked`；分析后仍只记录实际可见页面或已打开附件的范围。
- title-only 且尚未取得一手来源时写 `title_only; source content not yet checked`。

未知事实继续写 `--`，不得用模板字段推断或虚构结果、元数据和证据。

## 图片

对 arxiv、pdf_url 或 local_pdf，需要图片时读取相邻 ../extract-paper-images/SKILL.md，并把 arXiv ID、直接 PDF URL 或 local_pdf 传给脚本。

对 blog/project_page/webpage，只保存能帮助理解内容且允许公开访问的页面图片；不要把导航图标、头像或品牌 logo 当作研究插图。

## 生成笔记

仅在目标笔记不存在时创建模板：

    <python> "<skill-dir>/scripts/generate_note.py" --title "<title>" --authors "<authors>" --domain "<domain>" --vault "<vault>" --language "<zh|en>" --source-type "arxiv" --source-url "https://arxiv.org/abs/<arxiv_id>" --document-id "<document_id>" --paper-id "<arxiv_id>" --published-date "<published_date>" --venue "<venue>" --analysis-level L2

模板分支：

- arxiv/pdf_url/local_pdf/local_document：研究文档结构；只生成用户批准的 L1、L2、L3 或 L4 选择性阅读区块，并保留问题、方法、公式、实验、局限、相关工作和评分的通用证据槽位。
- blog/project_page/webpage：资料结构，覆盖核心论点、内容脉络、关键证据、技术细节、可信度、局限和实践启示；不要求会议、引用数或论文 ID。
- title：解析到一手来源前使用 title-only 资料结构，仅保留标题级证据边界；不生成论文等级区块。

替换全部占位符后再更新图谱：

    <python> "<skill-dir>/scripts/update_graph.py" --title "<title>" --domain "<domain>" --score <0-10> --vault "<vault>" --language "<zh|en>" --source-type "<source_type>" --source-url "<source_url>" --paper-id "<arxiv_id>" --document-id "<document_id>"

## 格式与证据规则

- frontmatter 至少保留 document_id、source_type、source_url、title、authors、published、domain、analysis_level、evidence_scope。
- 只有 arxiv 类型才写 arxiv_id 与 arXiv/PDF 派生链接。
- 直接 PDF、博客与网页始终保留用户给出的原始 URL；重定向后的 canonical_url 可另外记录。
- 公式使用 Markdown LaTeX；图片使用 ![[filename.png|800]]；笔记链接使用 [[File_Name|Display Title]]。
- 未知作者、日期、机构、会议或数字写 --，不猜测。
- 不覆盖用户笔记，不删除旧图片，不把网页主张改写成已经复现的事实。

## 面向初学者的解释与例子

对每个关键且抽象的概念，依次写：论文观点、通俗解释、一个直观例子、对本文的作用。例子优先使用与论文任务一致的具体场景或简单数字对比，并统一标记为“直观例子（帮助理解，并非论文实验）”。例子只用于解释概念，不得虚构论文数据、实验结果或作者主张。保留原公式和专业术语，例子不能替代技术描述。

## 图片精读

对正文中实际插入的每一张研究图片，查看原图后依次解释：这张图要回答什么问题、图中各部分是什么、应该按什么顺序阅读、关键结果、结果说明什么、容易误读的地方。解释横轴、纵轴、子图、颜色、曲线、图例和特殊标记。精确数字以正文或表格为证据；只能从曲线目测的数字写“约”。不得仅凭文件名猜图意，也不批量解释未插入正文的候选图片。
