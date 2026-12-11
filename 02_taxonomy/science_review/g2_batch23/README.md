# 第 91 条自然物种分布与检出证据复核

固定基线 `21890db6a9d2ee24143896adfbdd0717abe16a60`。本批复核 A06.03.03 与 E02.02.01.03 的观测范围。先核对既有的评测资产、街道树、原生地清查和 GAP 栖息地模型，本批补固定的自然鸟类调查、事件证据及原观测与派生趋势关系。第 91 条保留「局部条件相同」候选，两轨节点原值保留。

物种分布候选须按发布版本记录地点、时间与交付对象。观测在场、明确范围内的未检出、确认未调查、调查覆盖未知及模型预测分别保留。确认访问了调查地点也不能仅凭缺行推断未检出。需核该事件的目标分类范围、报告口径和明确记录。模型覆盖或图上没有着色同样不能判断某处实际缺失，事件的信息不得从另一层级继承。 [GBIF 发布指南](https://docs.gbif.org/guide-publishing-survey-data/en/)

## 实际发布对照

| 可定位对象 | 核验结果 |
| --- | --- |
| NEON Breeding landbird point counts RELEASE-2025 | 2025-01-28 发布，登记采集覆盖截至 2023-07-31。该版本说明所记录的自然鸟类物种识别与直接观察，支持两轨中的地点出现组件。未核观测表的缺行及零值。 [指定版本 DOI](https://doi.org/10.48443/3nka-yg96) · [原产品 API](https://data.neonscience.org/api/v0/products/DP1.10003.001) |
| NEON GBIF 采样事件登记 | 数据类型为 SAMPLING_EVENT，登记独立 DOI。登记没有明确数值版次，无法继承原生产品的 RELEASE-2025。 [GBIF 注册](https://api.gbif.org/v1/dataset/516eb7c0-3586-4dfc-bc18-c1fc1e765b7f) |
| USGS BBS 2025 原调查与派生分析 | 原调查记录为已被替代的历史点计数发布。另一个 DOI 的种群趋势及年度丰度估计与原观测对象不同，支持种群动态候选。 [调查数据](https://doi.org/10.5066/P14SNUV4) · [分析数据](https://doi.org/10.5066/P13NU2PR) |
| Cornell eBird Observation Dataset | 存在明确的观测汇编 DOI。具体清单、数据更新版与地图预测发行未核，不能以观测汇编身份推断未检出。 [观测库 DOI](https://doi.org/10.15468/aomfnb) |
| 既有 GAP 栖息地对照 | 第 21 批核定的固定发布对象是逐物种适生环境预测。候选可保留模型分布角色，模型预测不可替代野外出现记录。 [第 21 批原证](../g2_batch21/review.json) |

## 执行记录与复跑

- 核验原发布和独立 DOI，共保存 8 条支持性响应及 4 条访问阻塞。ScienceBase 直接链接返回 403，用发布者 DOI 登记替代。GBIF 简介页返回 403，用正式指南替代。两条候选页面返回 404，未据此推断资源不可获取。
- 回放第 91 条映射的一处前后值、5 个真实发布边界和 8 个合成用例。报告出现在场、事件内明确未检出、未调查、覆盖未知、未报告、目标范围不符、模型预测和评测资产得到不同状态。没有获取数据载荷，未验证实际空值编码或事件级未检出。

[review.json](review.json) 保存原映射、科学证据状态和案例。[source_receipts.json](source_receipts.json) 保存来源回执及响应哈希。[proposed_edits.json](proposed_edits.json) 保存候选前后值及未改节点的基线字段。[verification.json](verification.json) 保存结构复跑。提案尚未应用，G2 维持开放。

从含固定基线的 Git 仓库根目录运行。

```sh
python -B 02_taxonomy/science_review/g2_batch23/verify.py | cmp - 02_taxonomy/science_review/g2_batch23/verification.json
```
