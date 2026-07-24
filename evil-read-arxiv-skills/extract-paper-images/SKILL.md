---
name: extract-paper-images
description: 从 arXiv ID/link、公开直接 PDF URL 或本地论文 PDF 提取架构图、方法图和实验图，保存到 Obsidian images 目录并生成索引。Use when the user asks to extract figures or another research skill needs embeddable images.
---

# 提取研究文档图片

## 输入识别

1. 将当前 SKILL.md 的父目录视为 <skill-dir>。
2. 从 OBSIDIAN_VAULT_PATH 解析 <vault>；缺失时要求用户提供 Vault 路径。
3. 接受：
   - 合法 arXiv ID、arXiv:ID 或 arxiv.org 链接；
   - 返回 PDF 内容的公开 HTTP(S) URL；
   - 已存在的本地 PDF。
4. 非 arXiv 网页不能直接传给图片脚本。先使用 paper-analyze/scripts/resolve_source.py；若其返回 selected_pdf_url 或 local_pdf，再传该值。
5. 确认输出目录位于 <vault>/20_Research/Papers/<domain>/<note-stem>/images。已有图片默认保留，除非用户要求刷新。

## 执行

    <python> "<skill-dir>/scripts/extract_images.py" "<arxiv-id-or-pdf-url-or-local-pdf>" "<images-dir>" "<images-dir>/index.md"

脚本自动执行：

- arXiv：源码图片优先，源码中的 figure PDF 次之，论文 PDF 回退。
- 直接 PDF URL：下载到临时目录后从 PDF 提取。
- 本地 PDF：直接提取，不进行网络访问。

## 候选图索引与正文嵌入推荐

1. `index.md` 是完整的候选图索引：确认其中列出的文件实际存在，并检查 PNG 可读性。脚本和 index.md 可以保留更多候选图；未被选入正文不表示应删除该候选文件。
2. 另行给出面向笔记正文的推荐嵌入图短名单，只推荐高价值、可读且不重复的图。过滤或降级 logo、小图标、重复图、裁剪错误、文字不可读和弱相关图。
3. 仅当存在足够多的高价值、可读、非重复图时，推荐 3–5 张；不足 3 张时不得凑数。
4. 推荐顺序固定为：方法图 → 主结果图 → 消融图 → 误报/漏报图。架构图或总体流水线图归入方法图类别，不作为排在方法图之前的额外类别。
5. 在笔记正文中使用 ![[filename.png|800]] 实际插入选中的图片。只有实际插入正文的图片才可交给 `paper-analyze` 做六字段图示解释；未实际插入正文的候选图不得批量进行详细解释。

## 失败处理

- URL 返回 HTML 而非 PDF：停止并提示先运行来源解析器，不把 URL 当 arXiv ID。
- 公开下载失败：报告 HTTP 状态或内容类型，不尝试登录或绕过访问控制。
- 输出路径越出 Vault：停止。
- 不删除已有图片，不把临时下载留在 Vault。
