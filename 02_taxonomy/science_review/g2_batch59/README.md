# DREQ-0234 群落事件计数、出现记录与逐物种趋势

固定基线 `b0349fca23a58585c837fd567f76f5334196ceea`。承接已有 NEON 和 Darwin Core 的独立准入预核，新增两份外部发布的固定版本元数据。只核可定位的出版交付与字段角色。本批未调取实际观测行、影像或地点记录。 [既有准入预核](../../../11_validation/audit_reports/g2_macro_type_admission_screen_next/README.md)

| 原始发布 | 观测单位和候选范围 |
| --- | --- |
| INBO 蝶类监测，`10.15468/wwrgcd`，v1.7，2025 年 10 月 8 日 | 出版者冻结版与 GBIF 一致标明采样事件核心。版本描述明确以事件标识连接发生记录，后者可载分类单元、所记个体数及明确出现状态。支持 DREQ-0234 的事件内计数候选，联系 A06.03.02 和 E02.02.01.02。未核行级成员全集、可比性、去重和跨事件矩阵。 [原始版本元数据](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.7) · [登记元数据](https://api.gbif.org/v1/dataset/81b909c7-5612-4148-8e70-99fea2cdb572) |
| Natuurpunt 蝶类出现汇编，`10.15468/ezfbee`，v1.10，2021 年 4 月 30 日 | 发布者将志愿者发生记录作为出现型交付。现有证据不足以把名单当作同一次调查的群落构成，亦不足以把无记录解释为未见。候选近邻为 A06.03.03 和 E02.02.01.03。未核该版实际状态字段的全体取值。 [原始版本元数据](https://ipt.inbo.be/eml.do?r=dagvlinders-natuurpunt-occurrences&v=1.10) · [原始论文](https://zookeys.pensoft.net/article/8019/) |

第 54 批已核的按物种分别估计的趋势仍走第 89 条近邻。即使同一发布同时列有多个物种，缺少共同调查事件和群落交付也不足以支持第 90 条。第 90 条原义保持，附录建议把纳入条件写明为可辨认的共同调查事件或同等可追溯的成员范围。显式未检出按记录保留，缺行保持未知。跨事件比较需另核调查范围、重复和适用分母。共现记录不证明直接互作，两个轨道的范围均保持候选。 [逐物种趋势原复核](../g2_batch54/README.md) · [拟议澄清与测试](review.json)

INBO v1.7 的冻结 EML、GBIF 许可字段和 DataCite 均标 CC BY-NC 4.0。说明文字又提到 CC0，本批保留矛盾并仅使用发布元数据。Natuurpunt v1.10 的许可另有 CC0 登记。所引 ZooKeys 论文的出版页面与 Crossref 日期相差一个月，两组出版物的数据版本日期仍以各自冻结 EML 为据。八项官方元数据及九个合成用例均通过复跑。DREQ-0234 未正式准入，第 89–91 条均未改动，G2 开放。 [来源与实取回执](source_receipts.json) · [复跑结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch59/verify.py | cmp - 02_taxonomy/science_review/g2_batch59/verification.json
```
