# DREQ-0234 的独立路线事件汇总计数

固定基线 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7`。在 INBO v1.7 的未决条件之外，查到 Norwegian Institute for Nature Research（NINA）的独立固定出版。DataCite 登记 `10.15468/3kfsmg`，GBIF 目录标为采样事件资源。出版者冻结 EML 的 UUID 对应同一目录记录，包标识含 v1.2，出版日为 2026 年 8 月 18 日。源发布页声明 Darwin Core Archive 的通用表结构。本批仅核出版说明和版本元数据，未读取归档、科学记录或地点。 [原始固定发布页](https://ipt.nina.no/resource?r=wetlands_2026&v=1.2) · [原始冻结 EML](https://ipt.nina.no/eml.do?r=wetlands_2026&v=1.2) · [GBIF 目录](https://api.gbif.org/v1/dataset/a7ade074-3fae-48c8-921f-befbd5b7fd00)

这份同版 EML 明确，发布的计数汇总到**调查路线事件**。每项发生记录是某一分类单元的已记录汇总数量，资料可用时再区分人口学类别。EML 以 `organismQuantity` 描述该数量，且把结果限定为先导调查，不能理解为总种群数量估计。项目还明确有多个湿地鸟类目标组。这个发布比 INBO 的公开说明更明确地给出了本案的单元及计数颗粒度。两个项目的事件单元及其完成状态不得互相替代。 [同版原始定义](https://ipt.nina.no/eml.do?r=wetlands_2026&v=1.2)

| 科学判定 | 范围 |
| --- | --- |
| 支持 | 独立固定发布、调查路线事件汇总、按分类单元及可用属性分组的已报数量，以及监测项目的多分类单元范围。 |
| 待证 | 每个事件的完成或取消状态、实际采用的目标框、精确数量单位词表、缺报和零值语义。已查公开元数据列表只返回 EML。 |
| 排除 | 从路线汇总推单点记录，把项目目标组等同于单事件完整调查，或把该版字段规则回填 INBO v1.7。 |

五项正式来源与六个合成用例通过复跑。保留 DREQ-0234 的事件内已报计数候选，第 90 条仍是共同调查框得到核验时的局部条件关系。未正式准入，G2 保持开放。 [出处、判断与测试](review.json) · [来源回执](source_receipts.json) · [验证结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch67/verify.py | cmp - 02_taxonomy/science_review/g2_batch67/verification.json
```
