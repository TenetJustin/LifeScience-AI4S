# Phase 05 第 113 批 · 公开统计的修订和对照证据

按基线 `0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52` 复核两项待证需求。限定于政府公开统计的归档证据，两个原专业范围均保持待证。

- **DREQ-0484 工程生产性能历史与反馈记录。** 继第 108 批地球观测档案案例，本批另核英国 Cabinet Office 普通统计发行页中的首发、后续更正时间与受影响的发行物。ONS 的正式政策说明统计修订需随发布信息说明。该资料支持一般发行历史的记录，仍缺本需求所需的生产评价与反馈原证。[正式统计发布](https://www.gov.uk/government/statistics/civil-service-statistics-2024) · [ONS 修订政策](https://www.ons.gov.uk/methodology/methodologytopicsandstatisticalconcepts/revisions/populationandinternationalmigrationstatisticsrevisionspolicy)
- **DREQ-0499 生物反应器仿真与实测对照。** U.S. Census Bureau 明确说明既有宏观统计估计与后续普查汇总的回顾比较，并另行说明使用普查基准修订估计的公开产品。两个发布用途的分层可为记录基准依赖提供对照；原需求的专业模型、实际读数及其误差比较仍未核验。[正式评估说明](https://www.census.gov/programs-surveys/popest/technical-documentation/research/evaluation-estimates.html) · [2010–2020 发行说明](https://www2.census.gov/programs-surveys/popest/technical-documentation/methodology/intercensal/2010-2020-intercensal-estimates-methodology.pdf)

`adjudications.psv` 保留原 ID、观测或对照单位、纳入范围及未决条件。`evidence_receipts.json` 保存四个正式来源的发行信息、访问时间、哈希和六处定位。`retrieval_notes.json` 保存一个返回 404 的入口及实际取得的替代原件。只取发布说明及政策文本，未获取数据记录、个人资料或运行参数。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch113/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 113
```

`verification.json` 保存实际验证结果。本批范围补齐 0，正式准入 0，G2 开放。
