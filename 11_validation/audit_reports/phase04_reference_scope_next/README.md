# Phase 04.14 · HP-LSP 相机参照的样本分母与独立性

固定基线 f9b63038907b83980ac9e41fffe893c5195e274a。Tran 等，Scientific Data 10:691，2023-10-11，DOI 10.1038/s41597-023-02605-1。承接项目对物候研究中观测对象与像元尺度的区分，补核另一套已经实际匹配相机场景和遥感像元的制品。Phase 04.14 建议维持部分完成。 [先前物候研究](../phase05_natural_response_next/README.md) · [正式论文](https://www.nature.com/articles/s41597-023-02605-1)

| 评测问题 | 已核原证与适用范围 |
| --- | --- |
| 实体与版次 | ORNL DAAC 登记 10.3334/ORNLDAAC/2248，HP-LSP 制品版本 1。官方用户指南修订日为 2023-09-27，输入的 HLS 遥感资料为 v1.4，PhenoCam 相机观测集合为 v2.0，均与派生制品版本分开。该 DOI 的 DataCite 元数据同时列 Issued 2023-01-01 和 publicationYear 2025，论文发表于 2023 年。保留这些字段，未从年份差异推断制品重新发布。 [DataCite 登记](https://api.datacite.org/dois/10.3334/ornldaac/2248) · [ORNL DAAC 指南](https://data.ornldaac.earthdata.nasa.gov/public/global_vegetation/Landsat8_Sentinel2_Phenocam/comp/Landsat8_Sentinel2_Phenocam.pdf) |
| 直接观察与派生参照 | 近地面相机直接记录可见光冠层信号。验证指标实际使用单独定义的相机关注区域（ROI）所导出的 GCC 时间序列及物候日期。HP-LSP 是融合的 30 m 合成指数序列及四阶段日期。论文说验证 ROI 由作者手动独立定义，区别于用于融合的相机网格；这一点证明参考区域区分，整站、区域或年份无共同样本及逐个植物事件现场金标准仍待证。 [Technical Validation](https://www.nature.com/articles/s41597-023-02605-1#Sec10-section) |
| 地图适用范围与配对分母 | 78 区域是制品范围。2019 和 2020 年的验证使用 125 个 HLS 像元，匹配 146 个 PhenoCam 站点中的 116 个，每个匹配站点可对应一或两个像元。作者报告其余 30 个站点难以匹配，或位于制品区域外，仅参与融合。125、116 和 78 各自为不同实体的数量，每年每阶段的有效记录精确总数未核。 [Technical Validation](https://www.nature.com/articles/s41597-023-02605-1#Sec10-section) · [图 5](https://www.nature.com/articles/s41597-023-02605-1/figures/5) |
| 指标外推 | 作者报告 2019–2020 四个阶段的匹配比较，R² ≥ 0.95、MAD ≤ 5 天、RMSE ≤ 8 天、MSB ≤ 2 天。该结果属于参照和产品在选定像元的日期对照，不表示任意新地区、新年份、植被类别、未匹配站点或独立于原相机网络的误差。 [图 5 与技术验证](https://www.nature.com/articles/s41597-023-02605-1/figures/5) |

公用说明页的一个常见路径返回 HTTP 404，改用 DataCite 指向的官方 ORNL 指南。制品的逐文件身份以及图 5 的逐记录配对数未获取；本次只核出版和发布文证。

## 复跑

evidence.json 保存 6 项回执，包括 5 项成功文档和 1 次错误访问。fixtures.json 的 15 项测试覆盖候选版本、配对单位、按站点或年份留出、指标范围和年份口径。source_snapshot_replay.json 保存六项实际来源哈希和 22 项文档断言。

    python 11_validation/audit_reports/phase04_reference_scope_next/verify.py

用 --source-cache /tmp 校验匹配证据哈希的来源快照。复跑需 Python 3、Git，PDF 原文检查另需 pdftotext。未下载相机影像、遥感制品、位置记录、代码或模型。
