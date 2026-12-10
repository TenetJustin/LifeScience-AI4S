# 双轨分类研究 · M1 修订候选

候选版本为 `m1-draft.1`。A/E 一级沿用 G1 已确认的路径，拟议修订随证据与旧路径登记。M1 启动时的项目负责人 G2 签核约定后经 D-025 更新，由 Codex 按既定标准完成独立科学审查及 G2 决定。候选科学审查和 G2 仍待完成。 [Phase 03 独立验证](../phase_03/) · [GPT V1.0 交接](../../07_evidence/phase_03/gpt_v1.0/) · [权限决策](../../DECISIONS.md)

| 文件 | 用途 |
| --- | --- |
| [候选分类树](candidate_nodes.json) · [逐节点核对](node_audit.json) | 节点 ID、定义和收排除、父子路径、同级节点、源代码核对和待审标记。原定义及来源继续保留。 |
| [历史及迁移](node_history.json) · [节点修订输入](node_edits.tsv) | 旧版全部 642 个路径及目标。涉及分类范围拆分的路径需要重新读取原资产。 |
| [跨轨映射](crosswalk.json) · [A → E](a_to_e.csv) · [E → A](e_to_a.csv) | 226 条上游映射的跟踪及一条新提案，保留反向关系、继承状态和处置缘由。 |
| [权威体系核对](authority_audit.json) | 来源版本、编码、定位、语义状态。字段复现与科学范围审查分别记录。 |
| [18 项冲突](conflict_review.json) · [23 项映射决策](mapping_decisions.tsv) | 对应 Phase 03 问题逐项给出范围解释、反例和待审条件。 |
| [29 组压力案例](stress_review.json) · [10 项旧边界](boundary_review.json) · [跨域规则](cross_domain_rules.json) | 按资产交付边界复查。包含 GeoLifeCLEF、LAB-Bench、One Health 和放射生物学。 |

重点边界包括独立工程化细胞与多细胞或代谢生产用途，自然细胞动态与多轴干预，非退行性或未定病因与已证实退行性病理，整株生理与局部组织发育。父子链接、同级同名和路径可达已核对。重复继承范围、同级科学外延、概念等价和部分缺锚节点列入科学审查。

从仓库根目录运行 `python -B 09_scripts/m1/taxonomy.py`，再运行 `python -B 09_scripts/m1/review_cases.py`。这些脚本只重建本目录的派生成果。
