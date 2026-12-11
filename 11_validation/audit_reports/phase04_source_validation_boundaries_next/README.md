# Phase 04.15 · GLORYS12 的再分析、独立参照与评测粒度

固定基线 db7de5532c463cc47d5a8c5e5722845a694636cd。以 Lellouche 等 2021 年正式论文和 Copernicus 海洋服务现行 GLORYS12V1 目录为例，明确现成环境制品能为 AI 研究提供哪些参考，哪些评测条件仍需另行补证。Phase 04.15 建议维持部分完成。 [正式论文](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.698876/full) · [官方产品目录](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description)

| 声明对象 | 已核范围与边界 |
| --- | --- |
| 再分析和实测 | 论文明确卫星测高海面高度异常、卫星海表温度、海冰浓度、原位温盐剖面进入同化。官方制品是带同化约束的历史估计，其格点值具有不同于实测值的生成过程。论文另区分背景场与观测之差和同化分析场与观测之差。 [论文系统说明与一般评估](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.698876/full) |
| 未同化外部参照 | 论文图 9A–B 以未同化的 15 m 漂流器流速，在对应时刻取得模型结果并对 2003–2016 年作定性比较。图 9C–D 的 900 m 对照来自 Argo 浮标在停驻深度漂移所估计的流速。该变量角色区别于纳入同化的 Argo 温盐剖面。原文支持按变量、来源、深度和时段记录，尚不能判断两个 Argo 数据流逐成员互斥。 [论文图 9](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2021.698876/full) |
| 嵌套指标 | GLORYS12 论文整体详细评估期为 1993–2016。官方 QUID 1.7 第 8 页列 1993–2016 已同化海面高度分析的 RMSD 5.5 cm。这个指标支持该变量、参照和分析口径，不能外推到 15 m 流速、900 m 流速、独立全量验证或业务预报技巧。如果将该格点制品用作训练参考，原文没有给出同化观测与测试样本的逐条重用核查。 [Copernicus 质量说明第 7–9 页](https://documentation.marine.copernicus.eu/QUID/CMEMS-GLO-QUID-001-030.pdf) |
| 产品与文档版次 | 产品 ID GLOBAL_MULTIYEAR_PHY_001_030、系统标签 GLORYS12V1，数据集 DOI 10.48670/moi-00021，其登记版本字段为空。现行质量文档 CMEMS-GLO-QUID-001-030 第 1.7 版，修改记录日期 2026-06-26。该文档第 9 页说明 2019 年初由 ERA-Interim 转为 ERA5。原文历史评估结果不能自动覆盖该日期之后的延伸记录。现行条目和原论文没有核到可比对的完整版本或逐文件哈希。 [数据集 DOI 登记](https://api.datacite.org/dois/10.48670/moi-00021) · [Copernicus 质量说明](https://documentation.marine.copernicus.eu/QUID/CMEMS-GLO-QUID-001-030.pdf) |

## 可复跑材料

evidence.json 记录五个公开来源回执和产品、报告、论文标识。fixtures.json 保存 15 项范围和角色断言。verification.json 是普通复跑结果，source_snapshot_replay.json 保存五个源文件哈希与 23 个文档断言的实际复跑。

    python 11_validation/audit_reports/phase04_source_validation_boundaries_next/verify.py

添加 --source-cache /tmp 可核对与证据哈希相同的公开文档，读取 PDF 原文需 Poppler 的 pdftotext。没有下载科学资料、模型、代码或位置记录，也未独立验证预报技巧。
