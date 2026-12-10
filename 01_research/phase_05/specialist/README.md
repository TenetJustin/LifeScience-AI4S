# Phase 05 专业研究增补

研究版本为 phase05-specialist.1，继承 PR #2 的 f0cefa60a968b017950a774f941921c3d1b95649。V0.2、M1 草案、A/E 分类和元数据修订保留原件。按 DREQ ID 对照 [M1 注册表](../m1/demand_registry_m1.jsonl) 和 [V0.2 原表](../../phase_07a/upstream/phase05_v0.2/phase05_batch02/data_demand_registry_v0.2.csv)。

## 产出及含义

- [研究注册表](registry.jsonl) 保留 698 个 DREQ，每项有逐行撰写的定义、观测单元、必要科学上下文、收录与排除规则、可追溯来源及处置提案。覆盖全部 490 项原规则生成定义。十组以分隔符保存的研究稿按领域给出可读的原始行。
- [语义对账](semantic_adjudications.psv) 记录 30 对优先审查关系。变异效应预测和预测结构各有一个共享科学内容提案，预测与实测仍保留各自证据方式和资产身份。
- [原证解释](../../../07_evidence/phase_05_specialist/interpreted_fields.psv) 的 51 项解释覆盖 249 条需求，其中医学和药学 84 条。其余 449 条已定位到支持所涉定义或观测语境的证据，仍需对照具体科学外延和专项原证。
- [验证摘要](../../../11_validation/audit_reports/phase_05_specialist/verification.json) 区分逐项研究、证据定位、重点原证解释、独立科学验收及正式准入。

## 状态词

| 字段 | 含义 |
| --- | --- |
| `prior_definition_provenance` | 保留上一版本的字段来源，可辨认规则生成、继承及 M1 重点稿。 |
| `item_level_curatorial_research` | 本轮按项撰写研究条目，给出观察单位和科学边界。 |
| `focused_source_interpretation` | 有原证字段或研究口径的逐条解释，注明其支持范围及限制。 |
| `source_locator_with_bounded_scope` | 逐项记录了可定位的原证，支持限定的术语或数据口径。更窄的科学外延仍须补证。 |
| `candidate_only` | 此条保持研究候选，独立科学验收待完成。 |

独立数据类型提案需有可区分的观察单位、科学内容和独立的实际交付。复合记录需能证明各端同一性。拆分、共享内容、元数据和知识关系等处置可并存于原始 DREQ 注册表，不占用正式分类号。4 项数据类型边界继续保留待定。工程和自然感染专题只登记对研究分类必要的公开证据粒度。

从仓库根目录运行 `python -B 09_scripts/phase05/verify_specialist.py`。脚本验证并重建此目录的注册表，将工程汇总输出至标准输出。 [独立复核](../../../11_validation/audit_reports/phase_05_specialist/README.md)
