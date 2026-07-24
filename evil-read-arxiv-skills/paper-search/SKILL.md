---
name: paper-search
description: Use when the user asks to find, filter, revisit, compare, or assess novelty against papers already captured in local Obsidian notes; do not use for downloading new papers.
---

# Paper Search

Search only existing Markdown notes in `<vault>/20_Research/Papers`. Keep a normal search an index lookup; do not download papers or promote an unread note to a completed analysis.

## Search scope and fields

Keep title, author, keyword, tag, domain, and arXiv-ID searches available. Read these fields when present:

- `标题` / `title`
- `作者` / `authors`
- `标签` / `tags`
- `领域`
- `论文角色`, `角色`, or `role`
- `analysis_level`
- `arXiv ID` / `arxiv_id`

For missing role or reading metadata, display `unknown 或 --`; 不得从正文推断 a completed `analysis_level` or paper role.

## Windows / PowerShell search commands

Use `rg`, quote both the search term and Papers path, and limit Markdown files with `--glob "*.md"`.

```powershell
# Case-insensitive content search (keywords, tags, arXiv ID, or any note text)
rg -i --glob "*.md" "查询关键词" "<vault>/20_Research/Papers"

# Focused frontmatter/field search (title, author, domain, role, or analysis level)
rg -i --glob "*.md" "^(标题|title|作者|authors|领域|论文角色|角色|role|analysis_level|arXiv ID|arxiv_id):.*查询关键词" "<vault>/20_Research/Papers"

# Search only the domain field
rg -i --glob "*.md" "^领域:.*查询关键词" "<vault>/20_Research/Papers"
```

Use the matching line to identify whether the hit is title, author, keyword, tag, domain, arXiv ID, or body content. Prefer exact title and field matches when ranking, but retain useful content matches.

## Ordinary search output

普通搜索保持简洁. It is an index result, not a paper analysis. For each result, include:

```markdown
1. [[标题]]
   - 路径或领域：`20_Research/Papers/...` / 领域值（unknown 或 --）
   - 相关性/匹配依据：高/中/低；匹配位置：标题、作者、关键词、标签、领域、arXiv ID 或正文
   - 论文角色：值（unknown 或 --）
   - 已完成的 analysis_level：值（unknown 或 --）
```

Title, author, keyword, tag, domain, and arXiv-ID searches use this concise form. Do not automatically inspect full papers, produce a comparison, or infer a reading level. 普通搜索不得自动生成碰撞矩阵.

## Collision and novelty mode

仅当用户明确询问是否碰撞、重复，或还剩什么创新空间时，进入碰撞/创新模式。 A normal search is not that trigger.

Compare only evidence that is present in the local notes, and provide exactly this matrix header:

| 相同问题 | 相同方法 | 相同数据 | 关键差异 | 创新剩余空间 |
| --- | --- | --- | --- | --- |

For every comparison, state the supporting local-note evidence. If any comparison note is only L0/L1 or lacks full-text evidence, label the conclusion `初步/证据不足`; do not conclude that there is no collision. When resolving the comparison requires full-text support, 建议检查 L3 证据 before making a firm novelty claim.

Do not expand collision mode into full-paper analysis unless the user separately asks for analysis.
