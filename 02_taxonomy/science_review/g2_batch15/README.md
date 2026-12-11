# G2 复判 · 栽植物候与农业生产统计

固定基线 `2bbf0e9ba65d545adc734f1064cc51f0829a7aea`。S15 关注植物栽培背景与研究产出的区别。本批复核第 160 条，与第 52 条的自然物候尺度保留参见，不调整 S14 的节点字段。6 项候选修订待主线评审。 [候选前后值](proposed_edits.json) · [逐项裁决](review.json)

| 原始发布 | 科学范围 |
| --- | --- |
| USDA Crop Progress，2026 年 7 月 27 日 | 第 1 页报告选定州的玉米吐丝进度。NASS 对阶段进度的说明指向种植面积，发布对象为农业生产进展，支持 A08.01.02 / E04.02.01.01。 [固定期次](https://esmis.nal.usda.gov/publication/crop-progress/2026-07-27) · [统计定义](https://www.nass.usda.gov/publications/national-crop-progress/terms-and-definitions) |
| USDA Crop Production 2024 Summary | 2025 年 1 月 10 日发布，表中明确有农业生产范围的玉米收获面积、单产及产量。该结果也支持 A08.01.02 / E04.02.01.01。 [固定期次](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) |
| NPS 观赏樱树盛开记录 | 实际开花比例和达峰日期属于生物物候。栽植历史提供场景信息，页面未交付农业产量、园艺品质或管理结果。A 轨可候选 A05.01.02，E 轨所需逐株尺度未证，固定数据版本也待核。 [官方物候页](https://www.nps.gov/subjects/cherryblossom/bloom-watch.htm) · [栽植历史](https://www.nps.gov/subjects/cherryblossom/history-of-the-cherry-trees.htm) |
| National Cherry Blossom Festival 日程 | 组织者公布的是节庆时段，另行引向 Bloom Watch。人类活动表缺实际观测的生物阶段。 [主办者日期](https://nationalcherryblossomfestival.org/) |

同一个开花词可能描述不同的统计对象。面积比例、花朵比例、单株事件与节庆时间分别登记。第 160 条保持条件同范围，第 52 条保留已有较宽候选。两项均禁止自动转换。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch15/verify.py | cmp - 02_taxonomy/science_review/g2_batch15/verification.json`。已取得并核查公开统计报告和网页作为来源依据，未下载底层观测数据。复跑包括四项原证、两个合成反例和六项旧新字段。G2 开放。 [来源回执](source_receipts.json) · [实际验证](verification.json)
