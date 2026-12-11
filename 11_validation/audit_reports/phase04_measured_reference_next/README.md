# Phase 04.14 · 近地面 PM2.5 的实测参照、遥感代理和模型估计

固定基线 e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef。Di 等研究问的是如何由监测站记录及空间和气象输入估计没有直接观测的日均近地面 PM2.5。正式文章为 Environment International 130:104909，DOI 10.1016/j.envint.2019.104909。本轮核读 NIH 存档的作者手稿 PMC7063579／NIHMS1568559。Crossref 记录卷期日期 2019-09，手稿即时引文及 Europe PMC 索引日期 2019-07-01，各自按来源保存。 [期刊登记](https://api.crossref.org/works/10.1016/j.envint.2019.104909) · [作者手稿](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/)

| 科学问题与数据要求 | 原证范围 |
| --- | --- |
| 训练目标和验证参照 | 来自 AQS 等网络的站点观测，作者得到或计算 24 小时平均质量浓度，以 μg/m³ 记录。研究合计 2,156 个监测站、2000–2015 年，各站运行覆盖和频率不同。AQS 官方说明其为环境空气监测资料存档并含质控信息。以站点日为测量单元，研究合计站数不能直接当作全部评测日数。 [Monitoring data](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S9) · [EPA AQS](https://www.epa.gov/aqs) |
| 卫星与仿真输入 | 卫星气溶胶光学厚度量化垂直气柱，近地面质量浓度为另一观测量。大气化学输送模型的输出为仿真输入。研究还使用监测来源的滞后特征，因此“来自监测”可能同时出现在数据输入与测量目标两种角色。 [Satellite data](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S10) · [Chemical transport model](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S12) · [Ensemble model](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S16) |
| 推断与派生 | 主要结果为每日 1 km 网格估计。100 m 产物为进一步降尺度的模型产物。日均站点参照、1 km 估计和 100 m 衍生估计需要不同标识与单位说明，已读原文没有证实 100 m 产品具有同尺度的独立直接实测验证。 [Model prediction](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S18) |
| 按站点留出与分层性能 | 作者将全部监测站分为 10 折，按折对剩余站点进行预测。表 1 的整体日值 R² 为 0.860、RMSE 为 2.786 μg/m³，另报空间 R² 0.894 和时间 R² 0.847。表 3 显示秋季组 R² 0.901、冬季组 0.825。后两项是时间类别分层结果，所在季节整体留出未经证实。性能按实测站点而得，原文没有直接证明无站区域或连续地理区块的相同准确度。 [模型预测及交叉验证](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S18) · [表 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#T1) · [表 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#T3) |

## 待证

论文描述了相邻站点滞后特征和站点级留出。本次读取的公开正文不足以逐折复核特征来源是否重算、是否排除了留出站对输入的贡献。该限制不构成对实际数据泄漏的判定。独立执行者复测、具体档案发行中的逐记录训练或测试成员、100 m 产品独立验证也待证。Phase 04.14 建议维持部分完成。 [Ensemble model](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S16) · [Model prediction](https://pmc.ncbi.nlm.nih.gov/articles/PMC7063579/#S18)

## 离线复核

evidence.json 保存四项取得的公开来源及三项获取失败的实际回执。可复跑原文指标、参考资料身份和结论边界。fixtures.json 保存 15 个范围断言，verification.json 保存结果，source_snapshot_replay.json 保存对 4 份哈希及 22 个原文断言的实际回放。

    python 11_validation/audit_reports/phase04_measured_reference_next/verify.py

若持有与 evidence.json 哈希匹配的来源缓存，添加 --source-cache /tmp 可回放原文。依赖 Python 3 和含基线对象的 Git 工作树。没有下载数据、代码、模型、位置记录或科学载荷，也没有重跑作者模型。
