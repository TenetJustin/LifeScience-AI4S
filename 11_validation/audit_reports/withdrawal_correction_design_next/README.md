# 11.12 数据撤回、论文撤稿和错误更正机制设计

基线为 `0862b18b4792aef9af4f72a0e50bbc50625b33b9`。建议验收主计划 **11.12 的机制设计**。本批限开放文献、生态数据、文件和公开元数据。通知、重新索引、停用输出和复跑均使用合成记录验证。 [主计划](../../../MASTER_PLAN.md) · [机器可读事件与规则](lifecycle_policy.json) · [原证版本和访问回执](source_receipts.json)

| 来源 | 采用规则 |
| --- | --- |
| COPE 撤稿指南 2025 年 8 月第 3 版 | 由期刊核定撤稿。公开通知应明确原文并互相连接。事实不足时，编辑可分别发布关注声明。撤稿对象是所指论文及其研究主张。 [COPE](https://publicationethics.org/guidance/guideline/retraction-guidelines) |
| Crossref、Crossmark 与 Retraction Watch | 保存更新、原文 DOI、公告 DOI、方向、更新类型和来源。根据登记字段取得定位，再检查原公告及影响范围。引用索引和 Crossmark 的覆盖有边界，查无记录时保留未知。 [更新登记](https://www.crossref.org/documentation/register-maintain-records/maintaining-your-metadata/registering-updates/) · [Crossmark](https://www.crossref.org/documentation/crossmark/) · [Retraction Watch](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) |
| DataCite | 资产移除时保留已注册 DOI 及墓碑说明。DOI 可解析、元数据可发现和载荷可访问分别登记。存在实际新发行时保留旧标识及方向明确的版本关系。 [墓碑实践](https://support.datacite.org/docs/tombstone-pages) · [DOI 状态](https://support.datacite.org/docs/doi-states) · [4.7 关系类型](https://datacite-metadata-schema.readthedocs.io/en/4.7/appendices/appendix-1/relationType/#isnewversionof) |
| W3C PROV-O | 把实体、派生、活动及已知的失效关联到适用对象。版本失效或用途冻结时保留历史账本。 [PROV-O](https://www.w3.org/TR/prov-o/#wasInvalidatedBy) |

## 事件处理

1. 保存源公告、发布时间或生效时间、观察时间、证据 ID、来源角色、目标记录、固定发布和公告范围。期刊编辑或授权出版方的公告可改变论文状态，数据发布方的明确公告可改变数据版本或文件的状态。未知目标、版本、权限或范围进入复核，保留原回执。相同通知 ID 与内容幂等，相同 ID 的冲突内容先复核。
2. 论文撤稿时保留原 DOI、可定位公告和撤稿标识。原文可供研究撤稿事件，科学结论的继续引用需要独立证据。明确依赖该结论的产出先冻结相应主张，普通引用提示状态，潜在或未核依赖进入核查。仅有论文和数据的引用关系时，数据发布状态保持原登记。
3. 数据撤回时按已核实的版本或组件停止新访问、导出、训练、评测或使用所涉载荷。版本撤回在 DOI 入口保留墓碑。仅撤一项文件时保留该组件状态、理由、日期及通知位置，其他组件按原范围处理。保留可公开的标识、题名、版本、理由、公告、历史引用和溯源记录。具体的删除、归档或更改访问由项目和发布方依各自权限决定。
4. 数据文件更正时先停止使用受影响的旧范围。修订件发布后新增固定版本或修订文件引用，保留旧标识与哈希。不以同名文件替换既有运行输入。纯元数据更正记录原值、修订值、字段指针和依据，只触发受影响字段及使用该字段的索引复核。对任何后来补录的正确文件，原撤回处置须经独立决定方可解除。
5. 由确认的来源关系定位派生文件、索引、报告、科学主张和可能受影响的运行。针对受影响范围生成冻结、复核、重算或提醒的计划。保留通知目标、处置原因和投递记录。遇到未知关系，登记待查范围而不自动从引用推定衍生。原始或衍生对象的再准入需各自版本、权利与验证依据。

与 11.11 并行衔接时，版本账簿仍保存固定发布、文件、摘要及版本关系。此机制只挂接生命周期事件与处置，新增版本或元数据修订不会改写已冻结的记录或自动解除历史限制。

## 复验

九个官方端点返回 HTTP 200，另保留一次实际 404 和沿官方页找到的替代入口。17 项合成测试全部通过。覆盖撤稿和关联数据分开、关注声明、文件局部撤回、纯元数据更正、固定修订件、未知版或组件、原证缺失、授权主体不符、DOI 可发现状态变化、影响链回路、事件幂等和重复公告矛盾。未发送实际通知，未变更外部记录及载荷。 [合成回执](verification.json)

```bash
python -B 11_validation/audit_reports/withdrawal_correction_design_next/verify.py | diff -u 11_validation/audit_reports/withdrawal_correction_design_next/verification.json -
```

生产监控、权威公告持续更新、缓存与模型处置及投递确认仍有各自的实施和验收条件。G2、G3 保持开放。
