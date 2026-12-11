# Phase 04.14 · eBird 清单留出与 BBS 独立调查的评测单位

固定基线 99b40298684e2d1bf35ca74f30259591c37f5e72。Fink 等，Ecological Applications 30:e02056，2020-01-08，DOI 10.1002/eap.2056。项目已登记近期 BBS 观测和分析制品，本轮核查另一时期的原论文如何使用 eBird 的内部留出与另采 BBS 调查做比较。Phase 04.14 建议维持部分完成。 [正式文章的公开存档](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) · [既有 BBS 发行核查](../g2_asset_identity_batch53/README.md)

| 研究问题与评测参照 | 已核范围 |
| --- | --- |
| 实测单位与产品尺度 | 原研究使用 2004–2016 的 ERD2016 完整观察清单，一个清单为一次调查所报告的动物观察记录。BBS 的公开归档把基础观测描述为鸟类点计数。eBird 论文的发生概率、占据范围与相对丰度为模型估计。论文公开说明与 Cornell 通用下载页可追溯，但本轮未得到该历史 eBird 种群分析的固定档案 DOI 或文件清单。 [论文 Data Availability](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) · [Cornell 公开入口](https://science.ebird.org/use-ebird-data/download-ebird-data-products) |
| eBird 内部验证 | 可纳入约 1,170 万份清单，作者随机留出 10%，按 2.8 km 格点和周建模并验证，每周评测用 25 次空间均衡抽样。该比例和次数不能代替每周独立清单的有效分母。原文支持清单级随机留出，未核为同一站点、观察者、地理组或年份整体留出。 [论文 Evaluation 与图 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) |
| 两种统计的范围 | 论文报告占据范围（AOO）的周中位 AUC 均值 0.82、Kappa 均值 0.40。发生概率在预测已占据域内比较，周中位 AUC 均值 0.72、Kappa 均值 0.28。原文说明两组比较的地理条件和验证样本平衡程度不同。这些数字不能当作同一验证人群下的优劣比较，也不能作为真实丰度误差。 [论文图 2 与结果](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) |
| 外部 BBS 对照 | 作者报告独立采集及分析的 BBS 被用来对照同一物种繁殖季广域趋势。论文给出的 2007–2016 BBS 趋势后验均值为每年 −1.26%，95% 可信区间为每年 −1.7259% 至 −0.7980%。两估计曲线以 2007 年为共同基准，仅支持所报告的趋势对照范围，独立逐点计数验证、全球格点误差及非繁殖季 BBS 对照仍待证。 [论文图 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) |
| 历史版本待证 | 论文引用的 BBS 分析标题写 1966–2015，版本 2.07. 2017，但在结果写 2007–2016 趋势。所取资料未解释引用覆盖和结果窗口的 2016 边界。近年的 USGS 归档 10.5066/P14SNUV4 与 10.5066/P13NU2PR 分别保存 1966–2024 的观测与分析结果，为独立资产标识，不能补作历史分析的精确输入档案。 [BBS 观测登记](https://api.datacite.org/dois/10.5066/P14SNUV4) · [BBS 分析登记](https://api.datacite.org/dois/10.5066/P13NU2PR) |

## 复跑

5 份来源返回 HTTP 200。一条 USGS 通用说明路径返回 403，采用 USGS 签发的 DataCite 档案登记。对一个候选历史 DOI 的 Crossref 查询返回 404，论文所列 ERD2016 作为原标签保留。evidence.json 记录七份回执和各类比较范围。fixtures.json 保存 16 项范围断言，source_snapshot_replay.json 保存七个文档哈希和 22 项原文断言。

    python 11_validation/audit_reports/phase04_independent_observation_next/verify.py

附加 --source-cache /tmp 可对匹配的公开文证缓存重放。未下载清单、站点、资料载荷、代码或模型。未独立重新拟合趋势或派生逐站点误差。
