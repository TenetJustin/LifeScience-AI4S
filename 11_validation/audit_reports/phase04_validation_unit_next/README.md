# Phase 04.14 · Daymet 的站点日验证与格点估计分母

固定基线 cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e。Thornton 等，Scientific Data 8:190，2021-07-23，DOI 10.1038/s41597-021-00973-0。本例可证报告的期段平均误差变化为零时，日尺度误差和验证用途仍可能不同。Phase 04.14 维持部分完成。 [正式论文](https://www.nature.com/articles/s41597-021-00973-0) · [期刊登记](https://api.crossref.org/works/10.1038/s41597-021-00973-0)

| 用途与单位 | 核验结果 |
| --- | --- |
| 输入、留出与产品 | 主要输入来自 GHCN-Daily 站点日观测，直接交叉验证只涉及日最低温、日最高温和日总降水。ORNL 站点验证手册说明同一日期附近站构成样本，每次留出一个观测。论文图 5 每年按全部站点日汇总日 MAE。实际产品是 1 km 格点日估计，短波辐射、水汽压和雪水当量各有派生支撑，昼长另有计算。因此站点日 MAE 无法直接验证全部格点日、全部派生量、整站留出或时空组独立外推。 [ORNL 交叉验证手册 §4](https://data.ornldaac.earthdata.nasa.gov/public/daymet/Daymet_xval_V4R1/comp/Daymet_xval_V4R1.pdf) · [论文图 5](https://www.nature.com/articles/s41597-021-00973-0#Fig5) |
| 日尺度与期段尺度 | 表 3 中 2015 年整日调整相对未调整的日 MAE 变化为 −8.3990%，期段 MAE 变化为 0.0000%，偏差变化为 +4.5455%。另一个按比例调整的方案分别为 −19.0945%、+2.6515%、+14.7727%。零值是原表报告精度下的期段变化，不能用来认定日尺度无变化、偏差相等或估计量逐条相等。 [论文表 3](https://www.nature.com/articles/s41597-021-00973-0/tables/4) |
| 分母与样本资格 | 同一表两种方法的 Mean Total nstns 分别为 20,476 和 20,467。表 1 的 2015 年降水为 6,877,546 个站点日，来自另一张输入可得性表，未证与表 3 的逐成员条件相同。表 1 另有 2017 年最高温字段 1,63,5940 的非常规分组，保留原字符串，无需代入本案例。 [论文表 1](https://www.nature.com/articles/s41597-021-00973-0/tables/2) · [论文表 3](https://www.nature.com/articles/s41597-021-00973-0/tables/4) |
| 额外格点评估 | 论文使用雷达与站点融合 ST4 对照格点降水发生时间，评价时间调整是否改善日累计的起算口径。该论文的这项实证不能代替每个网格日的降水量误差验证，也不能证明没有地面输入资料的共源。 [论文技术验证与图 3](https://www.nature.com/articles/s41597-021-00973-0#Sec15-section) |
| 数据资产与版次 | 历史论文站点验证档为 ORNL 1850（V4）。现有 R1 站点档为 ORNL 2132，R1 格点制品为 ORNL 2129，两份登记的版本标签均为 4.1。官方手册指出 R1 修订了 2020 和 2021，以新输入站点资料生成这两年文件。原文的 40 年 V4 历史比较列于其原期段，无法用来推断修订后年份的验证成绩。 [历史站点档](https://api.datacite.org/dois/10.3334/ORNLDAAC/1850) · [R1 站点档](https://api.datacite.org/dois/10.3334/ORNLDAAC/2132) · [R1 格点档](https://api.datacite.org/dois/10.3334/ORNLDAAC/2129) · [ORNL 格点手册](https://daac.ornl.gov/DAYMET/guides/Daymet_Daily_V4R1.html) |

## 复跑材料

evidence.json 保存 9 项成功文档、1 次 DOI 候选 404，以及各版次、评测分母和文档观察值。fixtures.json 保存 17 项断言。source_snapshot_replay.json 保存十份回执哈希与 25 项原文断言的实际核验。来源包括两份 ORNL 手册和两张出版表的独立网页，均只用于文证。

    python 11_validation/audit_reports/phase04_validation_unit_next/verify.py

若有与 evidence.json 匹配的缓存，加 --source-cache /tmp 可核原文。依赖 Python 3、Git 和 Poppler 的 pdftotext。实际未获取站点数据、位置、格点载荷、模型或代码，未复算论文的误差统计。
