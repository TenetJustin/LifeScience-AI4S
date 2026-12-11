# 07.11 · 科学实体标识标准化规则

用实体类型、发号机构、标识方案、具体标识与源版本或取证快照联合判定。项目实体 ID 稳定保存，外部语义由带版本的来源决定，显示名、旧符号和别名用于查找候选。来源未能确认时保留待证。 [官方记录及摘要](identity_sources.json)

| 实体 | 实际原证与标准化 |
| --- | --- |
| 物种 | NCBI Taxonomy 对 TaxId 9606 返回 `Homo sapiens` 与 `SPECIES`。原 TaxId 和发号机构一并保存。俗名、分类阶元及源谱系可供检索与关联，各自保留。当前查询无独立版号，以响应快照定位。 [NCBI 原始记录](https://api.ncbi.nlm.nih.gov/datasets/v2/taxonomy/taxon/9606) |
| 基因 | HGNC 批准记录 `HGNC:11998` 的当期符号为 TP53。历史或别名用于查找，跨命名空间确认须另有来源。源文修改日期和本次快照分别登记。 [HGNC 原始记录](https://rest.genenames.org/fetch/hgnc_id/HGNC:11998) |
| 蛋白质 | UniProtKB `P04637` 的查回记录为 reviewed，响应头显示发行 `2026_04`，保留核验的 TaxId。HGNC 同时记录该蛋白质交叉引用。该来源连接两个不同类型的实体。异构体等更细层级需要独立标识和同版原证。 [UniProtKB 返回字段与版本位置](identity_sources.json) |
| 疾病 | OLS 的 Mondo 记录确认 `MONDO:0007254` 的首选名、非过时状态及本体 `2026-12-01`。保留确切本体与版本，同时记录已审范围。名称相似、交叉引用及类别关系分别查证。 [Mondo 版本入口](https://www.ebi.ac.uk/ols4/api/ontologies/mondo) |

新快照先查当前状态与历史迁移，合并、退役或替换需有明确的源关系和日期。无法区分的名称、未定位版本、跨实体类型或未确证的别名不写为直接同一。基因与蛋白质交叉引用仅按原证表达；临床诊断或研究断言由独立医学证据核验。跨版本采用规则需保留旧值、来源、命名空间和变更依据。

四类真实标识均符合两版内部科学实体 Schema，10 项身份和拒绝用例可以离线复跑，其中缺发号源、旧版条目、候选异构体和跨实体替换都保留待证。只读取实体标识和题录字段。实际资产内的全量实体复核和外部本体版本更新属于后续执行。 [测试结果](verification.json)

```bash
python -B 11_validation/audit_reports/scientific_identity_design_next/verify.py | cmp - 11_validation/audit_reports/scientific_identity_design_next/verification.json
```
