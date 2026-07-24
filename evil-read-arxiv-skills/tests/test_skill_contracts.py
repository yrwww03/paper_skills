import unittest

from skill_test_helpers import WORKSPACE, read_workspace_text


class ContractHarnessTest(unittest.TestCase):
    def test_reads_existing_utf8_skill_from_workspace(self):
        text = read_workspace_text("evil-read-arxiv-skills/start-my-day/SKILL.md")
        self.assertIn("name: start-my-day", text)
        self.assertIn("每日", text)


class PaperSearchContractTest(unittest.TestCase):
    def test_reports_reading_status_and_bounds_collision_comparisons(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-search/SKILL.md")

        self.assertIn(
            "Keep title, author, keyword, tag, domain, and arXiv-ID searches available.",
            text,
        )
        for required in ["analysis_level", "论文角色", "领域", "标题"]:
            self.assertIn(required, text)
        self.assertIn(
            "Search only existing Markdown notes in `<vault>/20_Research/Papers`",
            text,
        )
        self.assertIn("do not download papers", text)

        for ordinary_result_field in [
            "[[标题]]",
            "路径或领域",
            "相关性/匹配依据",
            "论文角色",
            "已完成的 analysis_level",
            "匹配位置",
        ]:
            self.assertIn(ordinary_result_field, text)
        self.assertIn("普通搜索保持简洁", text)
        self.assertIn("不得自动生成碰撞矩阵", text)
        self.assertIn("unknown 或 --", text)
        self.assertIn("不得从正文推断", text)

        for executable_command in [
            'rg -i --glob "*.md" "查询关键词" "<vault>/20_Research/Papers"',
            'rg -i --glob "*.md" "^(标题|title|作者|authors|领域|论文角色|角色|role|analysis_level|arXiv ID|arxiv_id):.*查询关键词" "<vault>/20_Research/Papers"',
            'rg -i --glob "*.md" "^领域:.*查询关键词" "<vault>/20_Research/Papers"',
        ]:
            self.assertIn(executable_command, text)
        self.assertNotIn("grep -r", text)

        self.assertIn(
            "| 相同问题 | 相同方法 | 相同数据 | 关键差异 | 创新剩余空间 |",
            text,
        )
        self.assertIn("仅当用户明确询问是否碰撞、重复，或还剩什么创新空间", text)
        self.assertIn("L0/L1", text)
        self.assertIn("初步/证据不足", text)
        self.assertIn("建议检查 L3 证据", text)


class ShuidaoContractTest(unittest.TestCase):
    def test_exposes_research_card_and_reading_gate(self):
        text = read_workspace_text("shuidao-skill/SKILL.md")
        for required in ["研究任务卡", "L0", "L1", "L2", "L3", "L4", "continue", "revise", "stop"]:
            self.assertIn(required, text)
        for boundary in ["指标迁就", "数据挑选", "结果造假", "不公平比较"]:
            self.assertIn(boundary, text)

    def test_uses_required_research_card_reference_path(self):
        reference_path = WORKSPACE / "shuidao-skill/references/研究任务卡与阅读门槛.md"
        self.assertTrue(reference_path.is_file(), str(reference_path))
        reference_text = reference_path.read_text(encoding="utf-8")
        for field in [
            "target",
            "deadline",
            "daily_hours",
            "compute",
            "baseline",
            "max_reproduction_hours",
            "module_budget",
            "stop_conditions",
        ]:
            self.assertIn(field, reference_text)

    def test_research_card_preserves_explicit_values(self):
        reference_text = read_workspace_text(
            "shuidao-skill/references/研究任务卡与阅读门槛.md"
        )
        for required in ["用户明确给出的值必须原样保留", "建议值单独记录", "unknown"]:
            self.assertIn(required, reference_text)

    def test_defines_all_five_decision_only_gates_and_outcomes(self):
        reference_text = read_workspace_text(
            "shuidao-skill/references/研究任务卡与阅读门槛.md"
        )

        for exact_gate_rule in [
            "**相关性门**：与当前课题无直接关系 → `stop`。",
            (
                "**复现性门**：没有可获得数据、可信代码或清楚实现细节 → "
                "`revise`，论文角色降级为 `只需知道`，且不得进入 L4。"
            ),
            (
                "**基线门**：冒烟测试或小规模指标未通过 → `stop` 或 `revise`；"
                "不得启动完整基线。"
            ),
            (
                "**改进门**：没有清楚机制、最小实验或稳定收益 → "
                "`stop`，停止投入该模块。"
            ),
            (
                "**投稿门**：只有具备公平比较、消融、失败案例和可追溯配置后"
                "才可进入写作；否则 → `revise`。"
            ),
        ]:
            self.assertIn(exact_gate_rule, reference_text)

        for decision_only_boundary in [
            "不解释论文全文、不做公式推导、不运行实验",
            "本接口仅作研究决策与交接",
        ]:
            self.assertIn(decision_only_boundary, reference_text)


class StartMyDayContractTest(unittest.TestCase):
    def test_emits_l0_cards_without_automatic_deep_reading(self):
        text = read_workspace_text("evil-read-arxiv-skills/start-my-day/SKILL.md")

        english_marker = '**English (`language: "en"`)**:'
        chinese_marker = '**Chinese (`language: "zh"`)**:'
        l0_rules_marker = "**L0 格式与边界规则**："
        l0_rules_start = text.index(l0_rules_marker)
        chinese_start = text.rindex(chinese_marker, 0, l0_rules_start)
        english_start = text.rindex(english_marker, 0, chinese_start)
        english_template = text[english_start:chinese_start]
        chinese_template = text[chinese_start:l0_rules_start]

        for chinese_field_token in [
            "**标题**：",
            "**来源**：",
            "**角色**：",
            "**相关性**：",
            "**核心主张**：",
            "**代码**：",
            "**数据**：",
            "**阅读成本**：",
            "**复现成本**：",
            "**撞题风险**：",
            "**建议等级**：",
            "**下一步**：",
        ]:
            self.assertIn(chinese_field_token, chinese_template)
        for english_field_token in [
            "**Title**:",
            "**Source**:",
            "**Role**:",
            "**Relevance**:",
            "**Core Claim**:",
            "**Code**:",
            "**Data**:",
            "**Reading Cost**:",
            "**Reproduction Cost**:",
            "**Topic-Collision Risk**:",
            "**Suggested Level**:",
            "**Next Step**:",
        ]:
            self.assertIn(english_field_token, english_template)
        for role in [
            "必懂基线",
            "模块来源",
            "直接竞争",
            "实验参考",
            "写作模板",
            "只需知道",
        ]:
            self.assertIn(role, chinese_template)

        self.assertIn(
            (
                "**Suggested Level**: "
                "[L0 | L1 | L2 | L3 | L4; recommendation only; "
                "does not start that level]"
            ),
            english_template,
        )
        self.assertIn(
            "**建议等级**：[L0｜L1｜L2｜L3｜L4；仅为建议，不会启动该等级]",
            chinese_template,
        )
        self.assertNotIn("high/medium/low", english_template.lower())
        self.assertNotIn("**建议等级**：[高/中/低优先级", chinese_template)

        for required in [
            "只生成 L0 推荐卡",
            "用户明确批准",
        ]:
            self.assertIn(required, text)
        for obsolete in [
            "前三篇论文插入图片和调用详细分析",
            "前3篇特殊处理",
            "论文中的所有图片都要用上",
            "对前三篇论文执行深度分析",
        ]:
            self.assertNotIn(obsolete, text)


class ConferencePapersContractTest(unittest.TestCase):
    def test_ranks_l0_cards_without_automatic_top_three_analysis(self):
        text = read_workspace_text("evil-read-arxiv-skills/conf-papers/SKILL.md")
        for required in [
            "只生成 L0 年度推荐卡",
            "标题",
            "来源",
            "角色",
            "相关性",
            "核心主张",
            "代码",
            "数据",
            "阅读成本",
            "复现成本",
            "撞题风险",
            "建议等级",
            "下一步",
            "必懂基线",
            "模块来源",
            "直接竞争",
            "实验参考",
            "写作模板",
            "只需知道",
            "不能替代相关性和复现性判断",
            "arXiv 可用性只记录为来源元数据",
            "保存并完成关键词链接后立即停止",
            "本次 `conf-papers` 调用不调用 `paper-analyze` 或 `extract-paper-images`",
            "用户明确批准",
        ]:
            self.assertIn(required, text)
        for obsolete in [
            "前 3 篇特殊处理",
            "对前 3 篇论文执行深度分析",
            "前 3 篇论文执行深度分析",
            "arXiv 可用性都是 L0 排名证据",
        ]:
            self.assertNotIn(obsolete, text)

    def test_uses_bilingual_l0_to_l4_suggested_level_schema(self):
        text = read_workspace_text("evil-read-arxiv-skills/conf-papers/SKILL.md")
        english_marker = "### English L0 Annual Recommendation Card"
        self.assertIn(english_marker, text)
        chinese_start = text.index("### L0 年度推荐卡（所有结果统一使用）")
        english_start = text.index(english_marker)
        chinese_template = text[chinese_start:english_start]
        english_template = text[english_start:]

        self.assertIn("language: zh", text)
        self.assertIn("未配置时默认为 `zh`", text)
        self.assertIn(
            "**建议等级**：{L0｜L1｜L2｜L3｜L4；仅为建议，不触发分析}",
            chinese_template,
        )
        self.assertIn(
            (
                "**Suggested Level**: "
                "{L0 | L1 | L2 | L3 | L4; recommendation only; "
                "does not trigger analysis}"
            ),
            english_template,
        )
        self.assertNotIn("**建议等级**：{高/中/低优先级", chinese_template)
        self.assertNotIn(
            "**suggested level**: {high/medium/low",
            english_template.lower(),
        )

        for field in [
            "**Title**:",
            "**Source**:",
            "**Role**:",
            "**Relevance**:",
            "**Core Claim**:",
            "**Code**:",
            "**Data**:",
            "**Reading Cost**:",
            "**Reproduction Cost**:",
            "**Topic-Collision Risk**:",
            "**Suggested Level**:",
            "**Next Step**:",
        ]:
            self.assertIn(field, english_template)
        for role in [
            "must-understand baseline",
            "module source",
            "direct competitor",
            "experimental reference",
            "writing template",
            "awareness only",
        ]:
            self.assertIn(role, english_template)


class ExtractImagesContractTest(unittest.TestCase):
    def test_separates_candidate_index_from_embedded_figure_shortlist(self):
        text = read_workspace_text("evil-read-arxiv-skills/extract-paper-images/SKILL.md")
        for required in [
            "候选图索引",
            "3–5",
            "仅当存在足够多的高价值、可读、非重复图时，推荐 3–5 张",
            "方法图 → 主结果图 → 消融图 → 误报/漏报图",
            "架构图或总体流水线图归入方法图类别，不作为排在方法图之前的额外类别",
            "实际插入",
            "不足 3 张时不得凑数",
            "未实际插入正文的候选图不得批量进行详细解释",
            "脚本和 index.md 可以保留更多候选图",
            "过滤或降级 logo、小图标、重复图、裁剪错误、文字不可读和弱相关图",
            "未被选入正文不表示应删除该候选文件",
            "index.md",
            "![[filename.png|800]]",
            "输出路径越出 Vault：停止。",
        ]:
            self.assertIn(required, text)
        self.assertNotIn("架构图 → 方法图 → 主结果图 → 消融图", text)


class PaperReproduceContractTest(unittest.TestCase):
    def test_eight_stage_gates_are_sequential(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-reproduce/SKILL.md")

        stages_in_order = [
            "Stage 1: Source verification",
            "Stage 2: Environment lock",
            "Stage 3: Data verification",
            "Stage 4: Smoke test",
            "Stage 5: Single-category / subset reproduction",
            "Stage 6: Metric protocol verification",
            "Stage 7: Full baseline",
            "Stage 8: Results alignment",
        ]
        prev_index = -1
        for stage in stages_in_order:
            idx = text.index(stage)
            self.assertGreater(idx, prev_index, f"{stage} not after previous stage")
            prev_index = idx

    def test_smoke_failure_blocks_downstream_stages(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-reproduce/SKILL.md")
        self.assertIn("If smoke fails, block Stage 5", text)
        self.assertIn("Stage 4 failure blocks all further stages", text)
        self.assertIn("Stage 5 failure blocks Stage 7", text)

    def test_reproduction_card_has_required_fields(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-reproduce/SKILL.md")
        for field in [
            "## Stage Records",
            "| Stage | Status | Key Output |",
            "## Full Baseline Results",
            "## Discrepancies",
            "## Baseline Verdict",
            "**READY**",
            "**NOT READY**",
        ]:
            self.assertIn(field, text)

    def test_reproduce_requires_l4_input(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-reproduce/SKILL.md")
        self.assertIn("L4 reproduction-ready note", text)
        self.assertIn("Code repository path or URL", text)
        self.assertIn("Dataset path(s)", text)
        self.assertIn("Available GPU count", text)

    def test_does_not_design_experiments_or_reimplement_code(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-reproduce/SKILL.md")
        self.assertIn(
            "it does not design experiments, compare methods beyond the paper's own baselines, or suggest improvements",
            text,
        )
        self.assertIn(
            "do not attempt to reimplement from the paper description alone",
            text,
        )
        self.assertIn(
            "Record all commands run so that another person (or the same user later) can replay them exactly",
            text,
        )


class ExperimentManagerContractTest(unittest.TestCase):
    def test_single_variable_principle(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        self.assertIn(
            "One experiment changes exactly one primary factor",
            text,
        )
        self.assertIn(
            "If multiple factors change, it is a new sub-baseline, not a controlled experiment",
            text,
        )

    def test_four_statuses_are_defined(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        self.assertIn("`invalid`", text)
        self.assertIn("`failed`", text)
        self.assertIn("`uncertain`", text)
        self.assertIn("`supported`", text)

    def test_experiment_record_has_all_fields(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        for field in [
            "## EXP-<sequential-ID>",
            "**Hypothesis**",
            "**Single change**",
            "**Config snapshot**",
            "**Code version**",
            "**Data version**",
            "**GPU**",
            "**Seed**",
            "**Command**",
            "**Log path**",
            "**Metrics**",
            "**Status**",
            "**Conclusion**",
            "**Next step**",
        ]:
            self.assertIn(field, text)

    def test_prohibits_discarding_unfavorable_results(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        self.assertIn(
            "do not convert an `invalid` result into a `failed` one to salvage a comparison",
            text,
        )
        self.assertIn(
            "they are `failed`, not erased",
            text,
        )
        self.assertIn("Save failed, neutral, and successful results", text)

    def test_requires_fixed_protocol_before_formal_comparison(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        self.assertIn(
            "Before starting formal comparisons, freeze data split, metrics, and primary training budget",
            text,
        )
        self.assertIn(
            "Do not change metrics or data splits because results are unfavorable",
            text,
        )

    def test_produces_automated_comparison_tables(self):
        text = read_workspace_text("evil-read-arxiv-skills/experiment-manager/SKILL.md")
        for table_header in [
            "### Baseline comparison table",
            "### Ablation table",
            "### Cost table",
            "### Failure reasons table",
            "### Typical case list",
        ]:
            self.assertIn(table_header, text)


class ResearchPipelineContractTest(unittest.TestCase):
    def test_ten_pipeline_stages_are_defined_in_order(self):
        text = read_workspace_text("evil-read-arxiv-skills/research-pipeline/SKILL.md")
        stages_in_order = [
            "0. Project card",
            "1. Task card",
            "2. Paper discovery",
            "3. Screening",
            "4. Core reading",
            "5. Full audit",
            "6. Reproduction prep",
            "7. Reproduction",
            "8. Experiments",
            "9. Improvement loop",
            "10. Writing check",
        ]
        prev_index = -1
        for stage in stages_in_order:
            idx = text.index(stage)
            self.assertGreater(idx, prev_index, f"{stage} not after previous stage")
            prev_index = idx

    def test_five_gates_delegated_to_owning_skills(self):
        text = read_workspace_text("evil-read-arxiv-skills/research-pipeline/SKILL.md")
        self.assertIn("1. **相关性门**", text)
        self.assertIn("2. **复现性门**", text)
        self.assertIn("3. **基线门**", text)
        self.assertIn("4. **改进门**", text)
        self.assertIn("5. **投稿门**", text)
        for decision in ["`continue`", "`revise`", "`stop`"]:
            self.assertIn(decision, text)

    def test_lightweight_orchestration_only(self):
        text = read_workspace_text("evil-read-arxiv-skills/research-pipeline/SKILL.md")
        self.assertIn(
            "This skill only manages call order, gate checks, and next-step recommendations",
            text,
        )
        self.assertIn(
            "It does not implement paper analysis, figure extraction, search, reproduction commands, or experiment configuration",
            text,
        )
        self.assertIn(
            "Gate decisions must reference the evidence produced by the owning skill, not reproduce the evidence check itself",
            text,
        )

    def test_requires_user_approval_before_advancing(self):
        text = read_workspace_text("evil-read-arxiv-skills/research-pipeline/SKILL.md")
        self.assertIn(
            "Do not call the next skill automatically unless the user explicitly approves",
            text,
        )
        self.assertIn(
            "it always waits for user approval before calling the next skill",
            text,
        )

    def test_project_card_has_required_fields(self):
        text = read_workspace_text("evil-read-arxiv-skills/research-pipeline/SKILL.md")
        for field in [
            "**目标**",
            "**投稿目标**",
            "**最晚投稿时间**",
            "**每日时间**",
            "**GPU**",
            "**数据集**",
            "**基线论文**",
            "**状态**",
            "**上次更新时间**",
        ]:
            self.assertIn(field, text)


class IntegratedReadingContractTest(unittest.TestCase):
    PAPER_SKILLS = {
        "start-my-day": "evil-read-arxiv-skills/start-my-day",
        "conf-papers": "evil-read-arxiv-skills/conf-papers",
        "paper-analyze": "evil-read-arxiv-skills/paper-analyze",
        "extract-paper-images": "evil-read-arxiv-skills/extract-paper-images",
        "paper-search": "evil-read-arxiv-skills/paper-search",
    }
    PHASE2_SKILLS = {
        "paper-reproduce": "evil-read-arxiv-skills/paper-reproduce",
        "experiment-manager": "evil-read-arxiv-skills/experiment-manager",
        "research-pipeline": "evil-read-arxiv-skills/research-pipeline",
    }
    ALL_SKILLS = {
        **PAPER_SKILLS,
        **PHASE2_SKILLS,
        "shuidao-skill": "shuidao-skill",
    }

    def test_phase_one_skills_do_not_claim_pipeline_ownership(self):
        combined = "\n".join(
            read_workspace_text(f"{folder}/SKILL.md")
            for folder in self.PAPER_SKILLS.values()
        )

        self.assertNotIn("创建 research-pipeline", combined)
        self.assertNotIn("自动升级到下一等级", combined)
        self.assertNotIn("接管 research-pipeline", combined)

    def test_phase_two_skills_are_not_referenced_by_phase_one_skills(self):
        combined = "\n".join(
            read_workspace_text(f"{folder}/SKILL.md")
            for folder in self.PAPER_SKILLS.values()
        )
        for phase2_skill in ["paper-reproduce", "experiment-manager", "research-pipeline"]:
            self.assertNotIn(phase2_skill, combined)

    def test_recommendation_skills_remain_l0_only(self):
        start_text = read_workspace_text(
            "evil-read-arxiv-skills/start-my-day/SKILL.md"
        )
        conference_text = read_workspace_text(
            "evil-read-arxiv-skills/conf-papers/SKILL.md"
        )

        self.assertIn("只生成 L0 推荐卡", start_text)
        self.assertIn("只生成 L0 年度推荐卡", conference_text)
        for text in [start_text, conference_text]:
            self.assertIn("用户明确批准", text)
            for active_top_three_rule in [
                "前三篇论文插入图片和调用详细分析",
                "对前三篇论文执行深度分析",
                "对前 3 篇论文执行深度分析",
                "前 3 篇论文执行深度分析",
            ]:
                self.assertNotIn(active_top_three_rule, text)

    def test_paper_analyze_defaults_to_l2_and_reserves_full_audit_for_l3(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-analyze/SKILL.md")

        self.assertIn("默认 L2", text)
        self.assertIn("未指定等级时直接使用 L2，无需另行确认", text)
        self.assertIn("明确指定 L1、L2、L3 或 L4 时尊重该等级", text)
        self.assertIn(
            "完成当前等级后，若要进入任何更高等级，必须先获得用户明确批准",
            text,
        )
        self.assertIn("L2 — 20分钟核心阅读", text)
        self.assertIn("不得加入 L3 的主张—证据矩阵", text)
        self.assertIn("L3 — 证据审计", text)
        self.assertIn("填写完整的主张—证据矩阵", text)
        self.assertIn("明确分开作者证据与分析推断", text)

    def test_paper_analyze_documents_complete_l3_and_l4_handoffs(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-analyze/SKILL.md")

        for l3_requirement in [
            "全文",
            "补充材料",
            "公式",
            "指标定义",
            "数据划分",
            "公平比较",
            "作者明确局限",
            "主张—证据—页码/图/表定位矩阵",
            "证据强度和状态",
            "作者证据与分析推断",
            "标记缺失范围，不得虚构已完成",
        ]:
            self.assertIn(l3_requirement, text)

        for l4_requirement in [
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
        ]:
            self.assertIn(l4_requirement, text)

    def test_image_candidates_and_embeds_have_distinct_contracts(self):
        text = read_workspace_text(
            "evil-read-arxiv-skills/extract-paper-images/SKILL.md"
        )

        for required in [
            "完整的候选图索引",
            "推荐嵌入图短名单",
            "仅当存在足够多的高价值、可读、非重复图时，推荐 3–5 张",
            "不足 3 张时不得凑数",
            "实际插入正文的图片才可交给 `paper-analyze` 做六字段图示解释",
            "未实际插入正文的候选图不得批量进行详细解释",
        ]:
            self.assertIn(required, text)

    def test_ordinary_search_is_separate_from_conditional_collision_mode(self):
        text = read_workspace_text("evil-read-arxiv-skills/paper-search/SKILL.md")

        self.assertIn("普通搜索保持简洁", text)
        self.assertIn("普通搜索不得自动生成碰撞矩阵", text)
        self.assertIn("仅当用户明确询问是否碰撞、重复，或还剩什么创新空间", text)
        self.assertIn("A normal search is not that trigger.", text)

    def test_all_skill_folders_have_matching_frontmatter_names(self):
        for name, folder in self.ALL_SKILLS.items():
            with self.subTest(skill=name):
                skill_folder = WORKSPACE / folder
                skill_file = skill_folder / "SKILL.md"
                self.assertTrue(skill_folder.is_dir(), str(skill_folder))
                self.assertTrue(skill_file.is_file(), str(skill_file))
                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), str(skill_file))
                frontmatter = text.split("---", 2)[1]
                self.assertIn(f"\nname: {name}\n", f"\n{frontmatter}\n")


if __name__ == "__main__":
    unittest.main()
