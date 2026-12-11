# 06.01 图书分类号与生物分类标识的设计研究验收

06.01 的验收对象是图书分类号与生物分类编码的设计逻辑。继承前置研究对《中图法》简表、LCC、MARC 索书号和 NCBI Taxonomy 的比较，本轮补核正式字段定义与沿革语义。原计划另列 06.02–06.14 的具体设计、实现和验收。正式编码与发布依 G2。 [主计划](../../../MASTER_PLAN.md) · [前置研究与原证](../classification_notation_research_next/README.md)

| 设计问题 | 原证及可采用的结论 |
| --- | --- |
| 如何区分同码、不同方案和不同版 | MARC 084 分别记录权威分类方案和版次。前置研究的 `Q` 在《中图法》简表与 LCC 中表示不同主题。分类号引用需要同时保存方案和版次。 [MARC 084](https://www.loc.gov/marc/classification/cd084.html) |
| 号段、父级与文献定位怎样解读 | MARC 153 分开单号或号段、分类号层级、类目名称层级和表号。前置研究的 MARC 050 将分类号部分与文献定位部分分栏。NCBI 节点数据显式记录 `tax_id`、父 ID 与阶元，前置原证中两条父边经独立字段确认。分类位置、父级与被编目对象需要各自可查。 [MARC 153](https://www.loc.gov/marc/classification/cd153.html) · [MARC 050](https://www.loc.gov/marc/bibliographic/bd050.html) · [NCBI 格式](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) |
| 如何处理号码变更 | MARC 685 明确迁移、废弃、扩展、号码重用和权威生效日，并保留前后号码及版次。NCBI 分别记录合并前后 ID 与已删除节点。任何历史解析都应有明确关系类型和来源版本。 [MARC 685](https://www.loc.gov/marc/classification/cd685.html) · [NCBI 格式](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) |

四份官方文档实际取得，复跑确认 24 处原文锚点、响应哈希及前置结果。六个合成例检查同码跨方案、同方案跨版重用、显式父级、合并到明确目标和删除记录。独立复核确认研究结论已达到 06.01 的比较任务范围。正式注册表复验为空，A/E 与 G2–G5 状态沿用既有决定。 [机器裁决](review.json) · [复验回执](verification.json) · [独立复核](../phenology_release_semantics_next/notation_research_independent.md)

## 复跑

```sh
set -o pipefail
audit=11_validation/audit_reports/classification_notation_research_acceptance_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
```

`collect.py --cache` 可把公开说明存入已有临时目录，以 `verify.py --source-cache` 核查同批文证的摘要和原文锚点。机读原始出处保存在 `source_receipts.json`。
