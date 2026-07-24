#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate source-aware Obsidian analysis note templates."""

import argparse
import hashlib
import json
import logging
import os
import re
import sys
from datetime import datetime

logger = logging.getLogger(__name__)

SOURCE_TYPES = (
    "arxiv",
    "pdf_url",
    "local_pdf",
    "project_page",
    "blog",
    "webpage",
    "local_document",
    "title",
)

PAPER_SOURCE_TYPES = {"arxiv", "pdf_url", "local_pdf", "local_document"}
WEB_SOURCE_TYPES = {"blog", "project_page", "webpage"}


def get_vault_path(cli_vault=None):
    if cli_vault:
        return cli_vault
    env_path = os.environ.get("OBSIDIAN_VAULT_PATH")
    if env_path:
        return env_path
    logger.error("未指定 vault 路径。请通过 --vault 或 OBSIDIAN_VAULT_PATH 设置。")
    sys.exit(1)


def stable_document_id(paper_id, source_url, title):
    if paper_id:
        return re.sub(r"v\d+$", "", paper_id, flags=re.IGNORECASE)
    basis = source_url or title
    prefix = "url" if source_url else "title"
    return f"{prefix}-{hashlib.sha256(basis.encode('utf-8')).hexdigest()[:16]}"


def yaml_scalar(value):
    return json.dumps(str(value or ""), ensure_ascii=False)


def build_frontmatter(
    document_id,
    paper_id,
    source_type,
    source_url,
    title,
    authors,
    published_date,
    domain,
    created,
    tags,
    analysis_level,
    evidence_scope,
):
    lines = [
        "---",
        f"document_id: {yaml_scalar(document_id)}",
    ]
    if source_type == "arxiv" and paper_id:
        lines.append(f"arxiv_id: {yaml_scalar(paper_id)}")
    lines.extend(
        [
            f"source_type: {yaml_scalar(source_type)}",
            f"source_url: {yaml_scalar(source_url)}",
            f"title: {yaml_scalar(title)}",
            f"authors: {yaml_scalar(authors)}",
            f"published: {yaml_scalar(published_date)}",
            f"domain: {yaml_scalar(domain)}",
            f"analysis_level: {yaml_scalar(analysis_level)}",
            f"evidence_scope: {yaml_scalar(evidence_scope)}",
            "tags:",
        ]
    )
    lines.extend(f"  - {yaml_scalar(tag)}" for tag in tags)
    lines.extend(
        [
            'quality_score: ""',
            "related_papers: []",
            f"created: {yaml_scalar(created)}",
            f"updated: {yaml_scalar(created)}",
            'status: "template"',
            "---",
        ]
    )
    return "\n".join(lines)


def evidence_scope_for(source_type):
    if source_type in PAPER_SOURCE_TYPES:
        return "template_only; source content not yet checked"
    if source_type in WEB_SOURCE_TYPES:
        return "visible_page_only; source content not yet checked"
    return "title_only; source content not yet checked"


def source_links(source_type, source_url, paper_id, language):
    if source_type == "arxiv" and paper_id:
        abs_url = source_url or f"https://arxiv.org/abs/{paper_id}"
        pdf_url = f"https://arxiv.org/pdf/{paper_id}"
        return f"[arXiv]({abs_url}) | [PDF]({pdf_url})"
    if source_url:
        label = "原始来源" if language == "zh" else "Original source"
        return f"[{label}]({source_url})"
    return "--"


def selective_reading_section(analysis_level, language):
    """Return the one user-approved paper-reading level section."""
    if language == "zh":
        sections = {
            "L1": """## 5分钟筛选结论
- **结论**：--

### 三个理由
1. **理由 1**：--
2. **理由 2**：--
3. **理由 3**：--

- **最大风险**：--
- **下一步**：--
- **停止条件**：--
""",
            "L2": """## 20分钟核心阅读路线

### 必读内容
- --

### 可跳过内容
- --

### 关键概念（3–5 个）
1. **概念 1**：--
2. **概念 2**：--
3. **概念 3**：--

### 关键图表
- --

### 主要结果
--

### 局限
- --

### 理解检查（恰好三题）
1. **问题 1**：--
2. **问题 2**：--
3. **问题 3**：--
""",
            "L3": """## L3 证据审计范围

[逐项填写实际检查范围；全文或补充材料不可得时，标记缺失范围，不得虚构已完成。]
- **全文**：--
- **补充材料**：--
- **公式核对**：--
- **指标定义**：--
- **数据划分**：--
- **公平比较**：--
- **作者明确局限**：--

## 主张—证据矩阵

| 主张 | 作者证据 | 页码/图/表定位 | 证据强度 | 状态 |
|---|---|---|---|---|
| -- | -- | -- | -- | -- |

### 作者证据
[只记录作者明确提供的论证、实验、表格或图示；未知写 --]

### 分析推断
[记录分析者基于上述证据作出的推断，并明确标记为推断；未知写 --]
""",
            "L4": """## 复现清单
- **输入**：--
- **预处理**：--
- **环境**：--
- **模型**：--
- **超参数**：--
- **构建/训练**：--
- **推理**：--
- **指标**：--
- **官方结果**：--
- **最小成功标准**：--
- **风险**：--
""",
        }
    else:
        sections = {
            "L1": """## 5-Minute Screening Decision
- **Decision**: --

### Exactly Three Reasons
1. **Reason 1**: --
2. **Reason 2**: --
3. **Reason 3**: --

- **Maximum risk**: --
- **Next step**: --
- **Stop condition**: --
""",
            "L2": """## 20-Minute Core Reading Route

### Must-Read Content
- --

### Skippable Content
- --

### Key Concepts (3–5)
1. **Concept 1**: --
2. **Concept 2**: --
3. **Concept 3**: --

### Key Figures
- --

### Main Result
--

### Limitations
- --

### Comprehension Check (Exactly Three Questions)
1. **Question 1**: --
2. **Question 2**: --
3. **Question 3**: --
""",
            "L3": """## L3 Evidence Audit Scope

[Record the scope actually checked. If the full paper or supplementary evidence is unavailable, mark the missing scope; do not fabricate completion.]
- **Full paper**: --
- **Supplementary material**: --
- **Formula audit**: --
- **Metric definitions**: --
- **Data splits**: --
- **Fair comparisons**: --
- **Author-stated limitations**: --

## Claim–Evidence Matrix

| Claim | Author evidence | Page/Figure/Table locator | Evidence strength | Status |
|---|---|---|---|---|
| -- | -- | -- | -- | -- |

### Author Evidence
[Record only arguments, experiments, tables, or figures explicitly supplied by the authors; use -- when unknown.]

### Analysis Inference
[Record inferences made by the analyst from the evidence above and label them as inference; use -- when unknown.]
""",
            "L4": """## Reproduction Checklist
- **Inputs**: --
- **Preprocessing**: --
- **Environment**: --
- **Model**: --
- **Hyperparameters**: --
- **Build/Training**: --
- **Inference**: --
- **Metrics**: --
- **Official result**: --
- **Minimum success criterion**: --
- **Risks**: --
""",
        }
    return sections[analysis_level]


def research_template(
    document_id,
    paper_id,
    source_type,
    source_url,
    title,
    authors,
    published_date,
    venue,
    domain,
    created,
    language,
    analysis_level,
    evidence_scope,
):
    tags = (["论文笔记", domain, source_type] if language == "zh"
            else ["paper-notes", domain, source_type])
    frontmatter = build_frontmatter(
        document_id,
        paper_id,
        source_type,
        source_url,
        title,
        authors,
        published_date,
        domain,
        created,
        tags,
        analysis_level,
        evidence_scope,
    )
    links = source_links(source_type, source_url, paper_id, language)
    identifier = paper_id if source_type == "arxiv" and paper_id else document_id
    level_section = selective_reading_section(analysis_level, language)

    if language == "zh":
        return f"""{frontmatter}

# {title}

## 核心信息
- **文档 ID**：{identifier or "--"}
- **来源类型**：{source_type}
- **作者**：{authors or "--"}
- **机构**：--
- **发布时间**：{published_date or "--"}
- **会议/期刊/发布方**：{venue or "--"}
- **链接**：{links}
- **引用**：--

{level_section}
## 摘要与核心要点

### 原文摘要
[从原文提取；若文档没有摘要，写 --]

### 中文概述
[准确概括，不增加原文没有的结论]

### 核心要点
- [研究背景或问题]
- [核心方法或主张]
- [主要结果]
- [研究意义]

## 研究背景与问题
[背景、动机、问题定义与适用边界]

## 方法概述

### 核心方法
[组件、流程、训练/推理过程]

### 关键概念的直观例子
[每个关键抽象概念使用“论文观点 → 通俗解释 → 直观例子 → 对本文的作用”；例子标记为“直观例子（帮助理解，并非论文实验）”]

### 关键公式
[行内使用 $...$，块级使用 $$...$$]

### 方法架构与图片
[使用 ![[filename.png|800]]。对每张已插图依次填写：]
- **这张图要回答什么问题**：
- **图中各部分是什么**：
- **应该按什么顺序阅读**：
- **关键结果**：
- **结果说明什么**：
- **容易误读的地方**：

## 实验与证据
- **数据集/任务**：--
- **基线**：--
- **指标**：--
- **主要结果**：--
- **消融与稳健性**：--

## 深度分析

### 核心贡献与创新
[区分作者主张和基于证据的判断]

### 优势
- [优势]

### 局限与风险
- [作者明确局限]
- [进一步推断，明确标记为分析]

### 适用场景
[何时适用、何时不适用]

## 相关工作与技术路线
- [[相关资料|显示标题]] — [关系]

## 综合评价

| 维度 | 分数 | 理由 |
|---|---:|---|
| 创新性 | --/10 | -- |
| 技术质量 | --/10 | -- |
| 证据充分性 | --/10 | -- |
| 写作质量 | --/10 | -- |
| 实用性 | --/10 | -- |

## 我的笔记

%% 在这里添加个人笔记 %%

## 外部资源
- [代码/项目主页/演示]
"""

    return f"""{frontmatter}

# {title}

## Core Information
- **Document ID**: {identifier or "--"}
- **Source type**: {source_type}
- **Authors**: {authors or "--"}
- **Affiliation**: --
- **Published**: {published_date or "--"}
- **Venue/Publisher**: {venue or "--"}
- **Links**: {links}
- **Citations**: --

{level_section}
## Abstract and Key Points

### Original Abstract
[Extract from the source, or -- if absent]

### Summary
[Faithful summary without unsupported conclusions]

### Key Points
- [Problem]
- [Method or claim]
- [Main result]
- [Significance]

## Background and Problem
[Motivation, problem definition, and scope]

## Method Overview

### Core Method
[Components, workflow, training, and inference]

### Illustrative Examples for Key Concepts
[For each key abstract concept, use: paper claim → plain explanation → one example → role in this paper. Label it “Illustrative Example (for understanding, not a paper experiment)”.]

### Key Formulas
[Use $...$ inline and $$...$$ for blocks]

### Architecture and Figures
[Use ![[filename.png|800]]. For every embedded figure, complete:]
- **Question answered**:
- **Components**:
- **Reading order**:
- **Key result**:
- **What it means**:
- **Common misreadings**:

## Experiments and Evidence
- **Datasets/Tasks**: --
- **Baselines**: --
- **Metrics**: --
- **Main results**: --
- **Ablations/Robustness**: --

## In-Depth Analysis

### Contributions and Novelty
[Separate author claims from evidence-based assessment]

### Strengths
- [Strength]

### Limitations and Risks
- [Stated limitation]
- [Inference, clearly labeled]

### Applicability
[When it applies and when it does not]

## Related Work and Roadmap
- [[Related note|Display title]] — [Relationship]

## Assessment

| Dimension | Score | Rationale |
|---|---:|---|
| Novelty | --/10 | -- |
| Technical quality | --/10 | -- |
| Evidence | --/10 | -- |
| Writing | --/10 | -- |
| Practicality | --/10 | -- |

## My Notes

%% Add personal notes here %%

## External Resources
- [Code/project/demo]
"""


def web_template(
    document_id,
    source_type,
    source_url,
    title,
    authors,
    published_date,
    domain,
    created,
    language,
    analysis_level,
    evidence_scope,
):
    tags = (["资料笔记", domain, source_type] if language == "zh"
            else ["source-notes", domain, source_type])
    frontmatter = build_frontmatter(
        document_id,
        "",
        source_type,
        source_url,
        title,
        authors,
        published_date,
        domain,
        created,
        tags,
        analysis_level,
        evidence_scope,
    )
    links = source_links(source_type, source_url, "", language)

    if language == "zh":
        return f"""{frontmatter}

# {title}

## 来源信息
- **文档 ID**：{document_id}
- **类型**：{source_type}
- **作者/机构**：{authors or "--"}
- **发布日期**：{published_date or "--"}
- **原始链接**：{links}

## 一句话概述
[用一句话概括文章或页面]

## 核心论点
- [论点 1]
- [论点 2]
- [论点 3]

## 内容脉络
[按文章结构解释论证或技术路线]

## 关键证据与引用
- [证据、数字、案例或引用来源]
- [明确区分作者主张与外部证据]

## 技术细节
[公式、算法、实现方式、实验或工程细节；没有则写 --]

## 可信度与局限
- **证据强度**：--
- **潜在偏差**：--
- **缺失信息**：--
- **适用边界**：--

## 与已有知识的关系
- [[相关资料|显示标题]] — [关系]

## 实践启示
- [可操作启示]
- [需要进一步验证的事项]

## 我的笔记

%% 在这里添加个人笔记 %%
"""

    return f"""{frontmatter}

# {title}

## Source Information
- **Document ID**: {document_id}
- **Type**: {source_type}
- **Author/Organization**: {authors or "--"}
- **Published**: {published_date or "--"}
- **Original link**: {links}

## One-Sentence Summary
[Summarize the source in one sentence]

## Core Claims
- [Claim 1]
- [Claim 2]
- [Claim 3]

## Content Structure
[Explain the argument or technical narrative]

## Key Evidence and Citations
- [Evidence, numbers, examples, or cited sources]
- [Separate author claims from external evidence]

## Technical Details
[Formulas, algorithms, implementation, or experiments; use -- if absent]

## Credibility and Limitations
- **Evidence strength**: --
- **Potential bias**: --
- **Missing information**: --
- **Scope**: --

## Relationship to Existing Knowledge
- [[Related note|Display title]] — [Relationship]

## Practical Takeaways
- [Actionable takeaway]
- [What needs further verification]

## My Notes

%% Add personal notes here %%
"""


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
        stream=sys.stderr,
    )
    parser = argparse.ArgumentParser(description="Generate a source-aware Obsidian analysis note")
    parser.add_argument("--paper-id", default="", help="arXiv ID; only for source-type arxiv")
    parser.add_argument("--document-id", default="", help="Stable source identifier")
    parser.add_argument("--source-type", choices=SOURCE_TYPES, default="arxiv")
    parser.add_argument("--source-url", default="", help="Original public source URL")
    parser.add_argument("--title", required=True)
    parser.add_argument("--authors", default="")
    parser.add_argument("--published-date", default="")
    parser.add_argument("--venue", default="")
    parser.add_argument("--domain", default="其他")
    parser.add_argument("--vault", default=None)
    parser.add_argument("--language", choices=["zh", "en"], default="zh")
    parser.add_argument(
        "--analysis-level",
        choices=["L1", "L2", "L3", "L4"],
        default="L2",
        help="User-approved selective-reading depth for paper/research sources",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing generated note")
    args = parser.parse_args()

    if args.source_type != "arxiv" and args.paper_id:
        logger.error("--paper-id 只能用于 source-type arxiv")
        return 2
    if args.source_type == "arxiv" and not args.paper_id:
        logger.error("source-type arxiv 需要 --paper-id")
        return 2

    vault_root = get_vault_path(args.vault)
    created = datetime.now().strftime("%Y-%m-%d")
    domain = args.domain.strip("/\\").replace("..", "") or ("其他" if args.language == "zh" else "Other")
    document_id = args.document_id or stable_document_id(args.paper_id, args.source_url, args.title)
    safe_title = re.sub(r'[ /\\:*?"<>|]+', "_", args.title).strip("_") or document_id
    effective_analysis_level = (
        args.analysis_level
        if args.source_type in PAPER_SOURCE_TYPES
        else "not_applicable"
    )

    note_dir = os.path.join(vault_root, "20_Research", "Papers", domain)
    os.makedirs(note_dir, exist_ok=True)
    note_path = os.path.join(note_dir, f"{safe_title}.md")
    if os.path.exists(note_path) and not args.force:
        logger.error("笔记已存在，拒绝覆盖: %s", note_path)
        return 2

    if args.source_type in PAPER_SOURCE_TYPES:
        content = research_template(
            document_id,
            args.paper_id,
            args.source_type,
            args.source_url,
            args.title,
            args.authors,
            args.published_date,
            args.venue,
            domain,
            created,
            args.language,
            effective_analysis_level,
            evidence_scope_for(args.source_type),
        )
    else:
        content = web_template(
            document_id,
            args.source_type,
            args.source_url,
            args.title,
            args.authors,
            args.published_date,
            domain,
            created,
            args.language,
            effective_analysis_level,
            evidence_scope_for(args.source_type),
        )

    try:
        with open(note_path, "w", encoding="utf-8") as handle:
            handle.write(content)
    except IOError as exc:
        logger.error("写入笔记失败: %s", exc)
        return 1

    print(f"笔记已生成: {note_path}" if args.language == "zh" else f"Note generated: {note_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
