# G2 复判 · 知识表示、元数据标准与专题事实

固定基线 `8a3453d30487912f45d4e1ba0f68fdd4d4bcc3a0`。复判 S13 与第 221–224 条。先核对交付对象及主科学问题，再判术语资源、元数据标准、方法评价或专题事实。9 项候选前后值仍待主线核查。 [原冲突](../../m1/conflict_review.json) · [候选前后值](proposed_edits.json) · [逐项裁决](review.json)

| 公开原证 | 判定范围 |
| --- | --- |
| FAO AGROVOC | 主要交付多语术语、概念及其组织关系，支持 A10.06.01 / E06.04.01.01。发布包登记 `agrovoc-release` 的版本字段空。词表核心或链接资源的格式、发布时间和权利各自待证。 [FAO 功能说明](https://www.fao.org/agrovoc/) · [精确包登记](https://data.apps.fao.org/catalog/api/3/action/package_show?id=agrovoc-release) |
| W3C DCAT 3 与 RO-Crate 1.2 | 前者是面向目录互操作的 RDF 词汇，后者以元数据描述研究对象及封装。适用范围为 A10.06.02 / E06.04.01.02。规范与采用它的具体数据各归各的范围。 [W3C 日期固定规范](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) · [RO-Crate 固定版本](https://www.researchobject.org/ro-crate/specification/1.2/) |
| F-UJI 的 FAIR 评价研究 | 实际评价研究将 FAIR 要求转为可测指标并应用到多学科科研数据，支持 A10.06.03 / E06.04.02。分类对象是论文报告的评价方法和结果。被测资源仍由其科学内容判定。 [原始研究](https://pubmed.ncbi.nlm.nih.gov/34820651/) · [评价工具说明](https://www.f-uji.net/) |
| GlobalTreeSearch 树种原生分布 | BGCI 明确整理树种名称和原生地国家级分布。已定位的分布内容支持 A06.03.03 / E02.02.01.03，分类名称部分、门户和具体数据版分别有待核实。 [BGCI 产品说明](https://www.bgci.org/resources/bgci-databases/globaltreesearch/) · [原研究 DOI](https://doi.org/10.1080/10549811.2017.1310049) |

第 221–223 条保留条件同范围。第 224 条保留待实证的候选部分重叠，仍需分别检验两轨的跨一级和不可拆分条件。复盘还覆盖分类图谱仅有 RDF 形式、治理记录仅能证明例行活动的两个近邻。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch12/verify.py | cmp - 02_taxonomy/science_review/g2_batch12/verification.json`。复验检查五项原证、两项合成反例、九项前后值和四条候选映射。未下载数据载荷或运行外部评价。G2 保持开放。 [原证回执](source_receipts.json) · [实际复验](verification.json)
