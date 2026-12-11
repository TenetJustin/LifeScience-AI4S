# DREQ-0190 科学范围反证复审

固定基线 `f9b63038907b83980ac9e41fffe893c5195e274a`。新查三个正式出版对照，独立检验上轮拟提交的繁殖物候直接状态。复审认为，明确个体或斑块在实际观察日的具名繁殖阶段与显式状态，可以提交独立科学审查。原需求整体、准确起始、峰值、结束和发行专属缺测规则继续待证。 [原直接观察复核](../g2_batch63/README.md) · [逐项审查](review.json)

| 实际出版交付 | 对限域的反证 |
| --- | --- |
| 4TU 扩展春季指数固定 v1，2024 年 3 月 19 日 | First Bloom 是模型发布的格网日期。地面物候观察用于验证该结果。索引和验证样本是不同交付角色，格网日期无法对应某次个体观察及状态。 [固定出版页](https://data.4tu.nl/datasets/aca56a60-8fcc-45b5-b817-50b68d4b5c63/1) · [正式 DOI 登记](https://api.datacite.org/dois/10.4121/aca56a60-8fcc-45b5-b817-50b68d4b5c63.v1) |
| NOAA 首叶及首花历史档，登记发布年 2003 | 官方目录描述年度首次日期。所关联研究称同时使用模型和实际物候材料，题录未逐项归属日期来源。年度日期也无法恢复各次观察状态及缺报。版号及具体发行日未核。 [官方目录](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/noaa-other-5981/html) · [DOI 登记](https://api.datacite.org/dois/10.25921/yr1r-wy24) |
| USDA《Crop Progress》2025 年 7 月 28 日固定期次 | 官方说明进度问题要求估计达到或超过指定阶段的作物比例。期次日期属于报告时间，比较单位为所汇总的作物比例。现有题录未证明单株或小区的连续观测，也未证明个体首次达到阶段的日期。 [固定期次](https://esmis.nal.usda.gov/publication/crop-progress/2025-07-28) · [官方发布范围](https://www.nass.usda.gov/surveys/guide-to-nass-surveys/crop-progress-and-condition) |

DREQ-0389 明确面向作物生长与物候时序。它与 DREQ-0190 可能共用主体、观察日期、阶段和状态的记录方式。是否归为同一正式类型仍须核对实际交付、自然或生产的主要科学用途，以及连续生长记录的语义。本批保留两个 DREQ 编号与原候选范围，对第 52 条也不提出改动。

六项官方回应和七个合成案例通过复跑。本批未取科学文件或实际测量。独立科学审查所缺的交付证据包括同版覆盖的阶段、实际调查与未调查编码、观察主体和事件的连接、以及派生时间指标的发布定义。正式准入为零，G2 仍开放。 [证据回执](source_receipts.json) · [复跑结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch64/verify.py | cmp - 02_taxonomy/science_review/g2_batch64/verification.json
```
