# G2 食品组成及健康证据候选复判

以 `2bbf0e9` 为基线复核已具范围证据的 3 个食品科学 DREQ。固定发行、观测单位、证据关系和独立数据类型分别审查。本轮增加实际公开发行和候选边界证据，原 DREQ 状态及覆盖计算保留。 [上一轮专业裁决](../../../01_research/phase_05/specialist_batch21/README.md) · [逐项复判](review.json)

| 候选 | 本轮证据与处置 |
| --- | --- |
| DREQ-0666 食品组成测量 | USDA 把 Foundation Foods 10/2026 CSV 作为独立分发，实际匿名 HEAD 返回 HTTP 200、4,209,875 字节。发布者说明有个体样本分析，API 指南声明 FDC 数据为 CC0 1.0。只有证实为样本级成分实测的记录可支撑缩窄候选。可进入独立类型审查，文件内容、方法一致性和双轨挂载仍待证。 [发行与格式](https://fdc.nal.usda.gov/download-datasets/) · [科学说明](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) · [发布者许可](https://fdc.nal.usda.gov/api-guide/) |
| DREQ-0671 食品、成分与人体健康证据 | EFSA 科学指南 Rev.3 可证明评议主张所要求的来源、成分描述和科学证据角色。该指南提供审查规则，具体主张须另有适用研究和正式证据。本轮按证据关系复判。 [指导文件原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7996105/) |
| DREQ-0682 前后状态的组成或品质观察 | USDA Retention Release 6 的固定原文说明其因子可用于估计缺少直接测量的状态。因子对照属于派生机制证据；仍缺同批或同样本的实际两端测量及发行字段。保留复合候选待证。 [官方 Release 6](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/retn/retn06.pdf) |

重跑确认原 DREQ 处置、来源凭据和四项合成反例。注册和公共文档、实际文件 HEAD 分层留存。EFSA 官方页面重定向后的出版端点拒绝访问，从 NLM 存档取得相同 DOI 正文。真实文件内容、正式准入和 G2 签核在本批均待独立验收。 [来源与访问记录](source_receipts.json) · [复验](verification.json)

```sh
python -B 11_validation/audit_reports/g2_type_intake_next/verify.py | cmp - 11_validation/audit_reports/g2_type_intake_next/verification.json
```
