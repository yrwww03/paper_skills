#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Subprocess contract tests for paper-analyze selective-reading levels."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "paper-analyze" / "scripts" / "generate_note.py"
SKILL = ROOT / "paper-analyze" / "SKILL.md"


class GenerateNoteLevelTests(unittest.TestCase):
    ZH_LEVEL_HEADINGS = {
        "L1": "## 5分钟筛选结论",
        "L2": "## 20分钟核心阅读路线",
        "L3": "## 主张—证据矩阵",
        "L4": "## 复现清单",
    }
    EN_LEVEL_HEADINGS = {
        "L1": "## 5-Minute Screening Decision",
        "L2": "## 20-Minute Core Reading Route",
        "L3": "## Claim–Evidence Matrix",
        "L4": "## Reproduction Checklist",
    }

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.vault = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_generator(
        self,
        *,
        level=None,
        language="zh",
        source_type="local_pdf",
        title="Selective Reading Test",
        paper_id="",
        source_url="",
        force=False,
    ):
        command = [
            sys.executable,
            str(SCRIPT),
            "--title",
            title,
            "--vault",
            str(self.vault),
            "--language",
            language,
            "--source-type",
            source_type,
        ]
        if level is not None:
            command.extend(["--analysis-level", level])
        if paper_id:
            command.extend(["--paper-id", paper_id])
        if source_url:
            command.extend(["--source-url", source_url])
        if force:
            command.append("--force")

        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=False,
        )

    def generated_note(self):
        notes = list((self.vault / "20_Research" / "Papers").rglob("*.md"))
        self.assertEqual(1, len(notes), notes)
        return notes[0], notes[0].read_text(encoding="utf-8")

    def assert_success(self, result):
        self.assertEqual(
            0,
            result.returncode,
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )

    def cleanup_generated_notes(self):
        papers_dir = self.vault / "20_Research" / "Papers"
        if not papers_dir.exists():
            return
        for note_path in papers_dir.rglob("*.md"):
            note_path.unlink()

    def assert_level_sections_are_mutually_exclusive(
        self, note, selected_level, headings
    ):
        for level, heading in headings.items():
            if level == selected_level:
                self.assertIn(heading, note)
            else:
                self.assertNotIn(heading, note)

    def test_default_is_l2_and_frontmatter_records_truthful_evidence_scope(self):
        result = self.run_generator(source_type="local_document")
        self.assert_success(result)
        _, note = self.generated_note()

        self.assertRegex(note, r'(?m)^analysis_level: "L2"$')
        self.assertRegex(
            note,
            r'(?m)^evidence_scope: "template_only; source content not yet checked"$',
        )
        self.assertRegex(note, r'(?m)^status: "template"$')
        self.assertIn("## 20分钟核心阅读路线", note)
        self.assertNotIn("## 主张—证据矩阵", note)
        self.assertNotIn("## 复现清单", note)

    def test_chinese_l1_contract_and_excludes_higher_level_sections(self):
        result = self.run_generator(level="L1")
        self.assert_success(result)
        _, note = self.generated_note()

        self.assertIn("## 5分钟筛选结论", note)
        self.assertIn("**最大风险**", note)
        self.assertIn("**下一步**", note)
        self.assertIn("**停止条件**", note)
        self.assertEqual(3, len(re.findall(r"\*\*理由 [123]\*\*", note)))
        self.assert_level_sections_are_mutually_exclusive(
            note, "L1", self.ZH_LEVEL_HEADINGS
        )

    def test_chinese_l2_contract_has_three_to_five_concepts_and_three_questions(self):
        result = self.run_generator(level="L2")
        self.assert_success(result)
        _, note = self.generated_note()

        for expected in (
            "## 20分钟核心阅读路线",
            "### 必读内容",
            "### 可跳过内容",
            "### 关键概念（3–5 个）",
            "### 关键图表",
            "### 主要结果",
            "### 局限",
            "### 理解检查（恰好三题）",
        ):
            self.assertIn(expected, note)
        self.assertEqual(3, len(re.findall(r"\*\*概念 [123]\*\*", note)))
        self.assertEqual(3, len(re.findall(r"\*\*问题 [123]\*\*", note)))
        self.assert_level_sections_are_mutually_exclusive(
            note, "L2", self.ZH_LEVEL_HEADINGS
        )

    def test_chinese_l3_contract_separates_author_evidence_from_inference(self):
        result = self.run_generator(level="L3")
        self.assert_success(result)
        _, note = self.generated_note()

        for audit_field in (
            "全文",
            "补充材料",
            "公式核对",
            "指标定义",
            "数据划分",
            "公平比较",
            "作者明确局限",
        ):
            self.assertIn(f"**{audit_field}**", note)
        self.assertIn("## 主张—证据矩阵", note)
        self.assertIn(
            "| 主张 | 作者证据 | 页码/图/表定位 | 证据强度 | 状态 |",
            note,
        )
        self.assertIn("### 作者证据", note)
        self.assertIn("### 分析推断", note)
        self.assertIn("标记缺失范围，不得虚构已完成", note)
        self.assert_level_sections_are_mutually_exclusive(
            note, "L3", self.ZH_LEVEL_HEADINGS
        )

    def test_chinese_l4_contract(self):
        result = self.run_generator(level="L4")
        self.assert_success(result)
        _, note = self.generated_note()

        self.assertIn("## 复现清单", note)
        for field in (
            "输入",
            "预处理",
            "环境",
            "模型",
            "超参数",
            "构建/训练",
            "推理",
            "指标",
            "官方结果",
            "最小成功标准",
            "风险",
        ):
            self.assertIn(f"**{field}**", note)
        self.assert_level_sections_are_mutually_exclusive(
            note, "L4", self.ZH_LEVEL_HEADINGS
        )

    def test_english_level_contracts_have_equivalent_fields_and_boundaries(self):
        expected_by_level = {
            "L1": (
                "## 5-Minute Screening Decision",
                "**Maximum risk**",
                "**Next step**",
                "**Stop condition**",
            ),
            "L2": (
                "## 20-Minute Core Reading Route",
                "### Must-Read Content",
                "### Skippable Content",
                "### Key Concepts (3–5)",
                "### Key Figures",
                "### Main Result",
                "### Limitations",
                "### Comprehension Check (Exactly Three Questions)",
            ),
            "L3": (
                "**Full paper**",
                "**Supplementary material**",
                "**Formula audit**",
                "**Metric definitions**",
                "**Data splits**",
                "**Fair comparisons**",
                "**Author-stated limitations**",
                "## Claim–Evidence Matrix",
                "| Claim | Author evidence | Page/Figure/Table locator | Evidence strength | Status |",
                "### Author Evidence",
                "### Analysis Inference",
                "mark the missing scope; do not fabricate completion",
            ),
            "L4": (
                "## Reproduction Checklist",
                "**Inputs**",
                "**Preprocessing**",
                "**Environment**",
                "**Model**",
                "**Hyperparameters**",
                "**Build/Training**",
                "**Inference**",
                "**Metrics**",
                "**Official result**",
                "**Minimum success criterion**",
                "**Risks**",
            ),
        }

        for index, (level, expected_fields) in enumerate(expected_by_level.items()):
            with self.subTest(level=level):
                try:
                    result = self.run_generator(
                        level=level,
                        language="en",
                        title=f"English Contract {index}",
                    )
                    self.assert_success(result)
                    _, note = self.generated_note()
                    for expected in expected_fields:
                        self.assertIn(expected, note)
                    self.assertRegex(note, rf'(?m)^analysis_level: "{level}"$')
                    if level == "L1":
                        self.assertEqual(
                            3,
                            len(re.findall(r"\*\*Reason [123]\*\*", note)),
                        )
                    elif level == "L2":
                        self.assertEqual(
                            3,
                            len(re.findall(r"\*\*Concept [123]\*\*", note)),
                        )
                        self.assertEqual(
                            3,
                            len(re.findall(r"\*\*Question [123]\*\*", note)),
                        )
                    self.assert_level_sections_are_mutually_exclusive(
                        note, level, self.EN_LEVEL_HEADINGS
                    )
                finally:
                    self.cleanup_generated_notes()

    def test_web_sources_record_visible_page_scope_without_paper_only_structures(self):
        for index, level in enumerate(("L3", "L4")):
            for source_type in ("blog", "project_page", "webpage"):
                with self.subTest(level=level, source_type=source_type):
                    try:
                        result = self.run_generator(
                            level=level,
                            source_type=source_type,
                            title=f"Web Boundary {index} {source_type}",
                            source_url=f"https://example.com/{source_type}",
                        )
                        self.assert_success(result)
                        _, note = self.generated_note()
                        self.assertRegex(
                            note,
                            r'(?m)^analysis_level: "not_applicable"$',
                        )
                        self.assertRegex(
                            note,
                            r'(?m)^evidence_scope: "visible_page_only; source content not yet checked"$',
                        )
                        self.assertNotIn("## 主张—证据矩阵", note)
                        self.assertNotIn("## 复现清单", note)
                        self.assertNotIn("**官方结果**", note)
                    finally:
                        self.cleanup_generated_notes()

    def test_title_only_ignores_l4_and_has_no_paper_level_structures(self):
        result = self.run_generator(
            level="L4",
            language="en",
            source_type="title",
            title="Unresolved Paper Title",
        )
        self.assert_success(result)
        _, note = self.generated_note()

        self.assertRegex(note, r'(?m)^analysis_level: "not_applicable"$')
        self.assertRegex(
            note,
            r'(?m)^evidence_scope: "title_only; source content not yet checked"$',
        )
        self.assertIn("## Source Information", note)
        for heading in self.EN_LEVEL_HEADINGS.values():
            self.assertNotIn(heading, note)
        self.assertNotIn("## Method Overview", note)
        self.assertNotIn("**Official result**", note)

    def test_arxiv_id_is_arxiv_only_and_source_validation_is_preserved(self):
        arxiv = self.run_generator(
            level="L2",
            source_type="arxiv",
            title="Arxiv Source",
            paper_id="2401.01234v2",
            source_url="https://arxiv.org/abs/2401.01234v2",
        )
        self.assert_success(arxiv)
        _, arxiv_note = self.generated_note()
        self.assertRegex(arxiv_note, r'(?m)^arxiv_id: "2401.01234v2"$')
        self.assertRegex(arxiv_note, r'(?m)^document_id: "2401.01234"$')

        other_vault = Path(tempfile.mkdtemp(dir=self.temp_dir.name))
        original_vault = self.vault
        self.vault = other_vault
        invalid = self.run_generator(
            level="L2",
            source_type="local_pdf",
            paper_id="2401.01234",
        )
        self.vault = original_vault
        self.assertEqual(2, invalid.returncode)
        self.assertIn("--paper-id", invalid.stderr)

    def test_refuses_overwrite_without_force_and_force_still_replaces(self):
        first = self.run_generator(level="L2")
        self.assert_success(first)
        note_path, _ = self.generated_note()
        with note_path.open("a", encoding="utf-8") as handle:
            handle.write("\nSENTINEL\n")

        refused = self.run_generator(level="L3")
        self.assertEqual(2, refused.returncode)
        self.assertIn("拒绝覆盖", refused.stderr)
        self.assertIn("SENTINEL", note_path.read_text(encoding="utf-8"))

        forced = self.run_generator(level="L3", force=True)
        self.assert_success(forced)
        replaced = note_path.read_text(encoding="utf-8")
        self.assertNotIn("SENTINEL", replaced)
        self.assertIn("## 主张—证据矩阵", replaced)

    def test_skill_documents_levels_evidence_gate_and_complete_command(self):
        skill = SKILL.read_text(encoding="utf-8")

        for expected in (
            "L1",
            "5分钟筛选",
            "L2",
            "20分钟核心阅读",
            "L3",
            "主张—证据矩阵",
            "L4",
            "复现",
            "默认 L2",
            "evidence_scope",
            "不得升级到高于用户明确批准的级别",
            'analysis_level 写为 `not_applicable`',
            "title-only",
            "--analysis-level L2",
        ):
            self.assertIn(expected, skill)
        self.assertRegex(
            skill,
            r"(?s)generate_note\.py.*--analysis-level L2",
        )
        for preserved_rule in (
            "直观例子（帮助理解，并非论文实验）",
            "Markdown LaTeX",
            "这张图要回答什么问题",
            "图中各部分是什么",
            "应该按什么顺序阅读",
            "关键结果",
            "结果说明什么",
            "容易误读的地方",
            "不覆盖用户笔记",
        ):
            self.assertIn(preserved_rule, skill)


if __name__ == "__main__":
    unittest.main()
