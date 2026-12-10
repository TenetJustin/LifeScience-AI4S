# Phase 07 通用数据资产属性验收复核

复核基线为 `8022d4da6bb323c375c28c67998388efd4069b7b`。建议验收主计划 **07.04「确定所有数据资产的通用属性」**。通用设计有逐字段字典、来源与发行身份约束、两版可运行 Schema 和资料源证据，可独立于正式分类号及专业属性定稿验收。07.14 保持待办，M1 研究候选的字段级字典和适用范围仍需同步。 [主计划](../../../MASTER_PLAN.md) · [Phase 07-A 报告](../../../01_research/phase_07a/phase07a_v0.1.0/phase07a_research_report.md)

| 通用属性 | 执行范围 |
| --- | --- |
| 必填身份核心 | 项目 `id`、`schema_version`、标题、资产种类、至少一个有作用范围和发号机构的标识、来源名称与记录 URL。五种已登记资产形态共用此约束。记录 URL 的形态检查与真实资源的来源语义核验分别执行。 |
| 共用的可选描述 | 说明、责任方、发行与更新、研究对象与观测上下文、内容、规模、分发、质量与不确定性、AI 用途、权限引用。按适用性与取证情况使用同一字段定义，观测单元、分发入口和权限可各自核验。未知值按原证据规则留空缺。 |
| 分类与发布边界 | 正式分类和候选、历史、参见分别登记，由本地版本化的分类注册及 M1 规则核验。发布剖面要求逐叶事实证据。采集、专业属性、权利决定和正式发布按各自主计划事项验收。 |

沿用 Phase 07-A 的原始来源定位。可回查 DataCite 4.7 的标识、题名和资产类型，DCAT 3 的分发、版本和访问权利，以及 Bioschemas 的资产名称、描述与标识。项目保存映射方向及适用条件。DataCite 对注册资源的必填约束和 Bioschemas 剖面的最低项各自生效。 [标准映射及定位](../../../01_research/phase_07a/phase07a_v0.1.0/standard_field_mapping.csv) · [来源回执索引](../../../01_research/phase_07a/evidence/source_index.json)

| 回放 | 实际结果 |
| --- | --- |
| 原研究 `0.1.0`、历史归档 `1.0.0`、公开仓库 `1.0.1-public` | 公开仓库回放通过，含 13 份原研究字节一致、4 处公布的源跳转改写及历史上游 16 个成员校验。原研究 35/35。 |
| M1 Schema 候选 `0.2.0-m1` | 原用例迁移 35/35，独立分类增量 17/17。 |
| 新增独立通用属性验证 | 两版共有 18 个非分类根属性，六个必填项相同。六项结构对照通过，32/32 合成用例得到预期结果，包括五种资产形态的最小记录、逐个缺必填、非法种类、空标识、缺来源、错 Schema 版本、无证发布。 |

[本批通用约束结果](results.json) · [继承验证回执](recheck_receipt.json)

07.14 待完成的实测缺口是 M1 没有与候选 Schema 同版的分类字段字典。原版字典的 `/classification` 为数组，M1 Schema 使用对象，并新增候选、历史和参见路径。待补同版本字段条目、类型、基数、多轨分支枚举及释义，再复核共用单位与专业约束的生效范围。既有 `normalized-unit-mismatch` 已通过回放。通用设计验收记录与 G2、G3 的科学、真实试点验收各自登记。

从仓库根目录复跑，依赖 Python 3 和仓库所列的 `jsonschema`、`referencing`。

```bash
python -B 01_research/phase_07a/review/verify_repository.py
python -B 01_research/phase_07a/m1/test_classification.py
python -B 11_validation/audit_reports/metadata_acceptance_next/run_common_contract.py | diff -u 11_validation/audit_reports/metadata_acceptance_next/results.json -
```
