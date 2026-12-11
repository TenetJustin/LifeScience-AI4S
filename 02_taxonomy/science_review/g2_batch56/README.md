# 受体水环境候选的真实反例与同级边界

固定基线 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef`。本批复判第 55 批的两个受体环境叶、祖先路径与各轨近邻。新取证是一份政府原始报告及其发布链，内容只核到报告身份、河床环境与底栖无脊椎动物群落的状况统计。 [原有候选建议](../g2_batch55/review.json) · [本批结构化复判](review.json)

美国 EPA 的《National Rivers and Streams Assessment: The Third Collaborative Survey》标识为 EPA 841-R-22-004，观测期标记 2018–19。报告页明确说明所取版本发布于 2024 年 9 月，修订自 2023 年 12 月，未核具体日。重点结果包含河床沉积物状况和以底栖无脊椎动物丰度及多样性评定的生物状况。已核这两项结果的交付角色是河流生态状况评估，其报告说明未给出动物生产与这两项结果的共同分析。这个反例保留为 A06.04.02 和 E02.03.01.02 的相关范围对照。对只报告沉积物物理状态的独立记录，仍需核查是否有生物响应或其他科学主对象。报告发布入口的网页描述字段误标为另一项湿地调查，身份以页面正文、正式引用、版本说明及发布目录交叉核准。 [正式报告](https://riverstreamassessment.epa.gov/webreport/) · [原始结果](https://www.epa.gov/national-aquatic-resource-surveys/national-river-and-streams-assessment-2018-19-key-findings) · [发布目录](https://www.epa.gov/national-aquatic-resource-surveys/reports-and-data-national-rivers-and-streams-assessment-2018-19)

A08.04.02 和 E04.05.01.02 的拟议收录条件增加了需同时可定位的两项证据。出版物要提出与生产系统相关的分析问题，并实际分析生产变量与所报受体结果的关系。条件允许明确披露的统计关联。一般土地覆盖分组、区域背景与观测点的生产标签不能代替这两项证据。第 55 批的两篇论文分别提供牧草覆盖代理和林业放牧混合关联，继续支持局部研究入口，未核定以动物生产为明确对象的直接正例或单独归因。两处拟议收录澄清保存固定旧值、第 55 批拟值和本批补充措辞，均未应用。 [拟议措辞与证据边界](review.json)

| 近邻交付 | 核验条件 |
| --- | --- |
| 农业生产系统自身的土壤、水分或养分状态 | A08.04.01 和 E04.05.01.01 依原范围候审。生产现场观测单项资源状态，不能自然延伸为独立受体水体及其生产关联结果。 |
| 单纯畜牧取用水估算 | 已核 USGS v2 资源统计作为排除对照。独立估算不提供受体生态结果，也未证明综合评价或优化。A08.04.03 的既有定义可包含生产资源、持续性或管理策略的综合评价，E04.05.02 已收窄为生产系统优化的直接科学结果。两个参见均不能据单项用水统计自动转成本轨主类。 [独立 USGS 版本复核](../../../11_validation/audit_reports/g2_asset_identity_batch51/README.md) |
| 动物繁殖、生长、生产性能和福利 | 主要结果为动物状态时，核对 A08.05.03 和 E04.03.01.02。周边水体存在并不足以改变主科学结果。 |

四个官方页面属于同一实际报告。网页原响应哈希、九个合成对照和固定树字段均通过复跑。未读取科学数据记录。候选树与映射保持原值，A/E 范围差异继续独立记录，无正式关闭，G2 开放。 [来源回执](source_receipts.json) · [复跑输出](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch56/verify.py | cmp - 02_taxonomy/science_review/g2_batch56/verification.json
```
