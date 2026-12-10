# 07.12 数据集与科学文献关系复核

复核基线 `18d7c1c`。建议独立验收主计划 07.12 的**关联规则设计**。正向书目边由数据集记录指向类型为 `literature` 的科学实体，使用 `cites` 和 `provenance_statement`。识别数据集版本或登记范围及具体文献后，保存同一来源范围的原值、定位及引用方向。其余知识关系设计、生产发布与真实数据试点仍分别排期。 [主计划](../../../MASTER_PLAN.md) · [机器可读规则](literature_rules.json)

| 原证 | 采用边界 |
| --- | --- |
| DataCite 4.7 对 `Cites`、`IsCitedBy`、`References`、`IsReferencedBy` 的定义 | 只有方向和端点匹配的明确正向引证才投影到本地 `cites`。倒向引证及信息来源关系保留外部原类型和方向。补充资料关系独立登记。 [DataCite 4.7 Appendix 1](https://datacite-metadata-schema.readthedocs.io/en/4.7/appendices/appendix-1/relationType/) |
| DCAT 3 对 `dcterms:isReferencedBy` 和 `dcat:qualifiedRelation` 的用法 | 允许从数据定位引用该数据的论文。带角色的一般关联保持原限定信息，投影到本地正向 `cites` 另需明示引证。 [DCAT 3 §6.4.23](https://www.w3.org/TR/vocab-dcat-3/#Property:resource_is_referenced_by) |
| PROV-O `prov:wasDerivedFrom` | 处理或变换关系依赖相应的输入和输出证据。目录书目边只记录来源所声明的书目关系。 [PROV-O](https://www.w3.org/TR/prov-o/#wasDerivedFrom) |

两例均重新取得数据端与文献登记端的对应证据。OpenNeuro 固定标签读取 `/DatasetDOI` 和 `/ReferencesAndLinks/0`，文献 DOI 为 `10.3389/fnins.2012.00080`。BioStudies 读取 `/accno` 和 Publication 子节的 DOI，文献 DOI 为 `10.1038/s41586-019-0933-9`，范围保留项目登记。Crossref 核对两篇文献 DOI 和资源类型。 [固定标签](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/dataset_description.json) · [BioStudies E-MTAB-6967](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-6967) · [七份公开回执](source_receipts.json)

用原 `0.1.0` 和 M1 `0.2.0-m1` 验证器各复跑两条正式剖面样例及十条带设定错误的变体，24/24 得到预期诊断。两条正例各检查八个关系叶字段与来源定位。负例覆盖文献悬空、目标类型错误、端点方向颠倒、冒用因果认知类型、正式剖面缺引证事实证据。BioStudies 同一入口后续两次重试超时，保留先前 HTTP 200 的取得回执及超时日志。 [验证输出](verification.json)

在仓库根目录离线重放。历史和 M1 验证器的相应输入均读取仓库保存的版本。

```bash
python -B 11_validation/audit_reports/metadata_relations_next/verify.py | diff -u 11_validation/audit_reports/metadata_relations_next/verification.json -
```

07.13 的实体、实验和模型关系继续待综合验收。以上书目规则及样例的验证不改变 A/E 研究状态，G2、G3 保持开放。
