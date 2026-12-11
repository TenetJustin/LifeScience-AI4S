# 12.03 监督学习数据与标签质量要求

以 `2bbf0e9ba65d545adc734f1064cc51f0829a7aea` 为基线，建议验收 **12.03 监督学习数据与标签质量研究**。本批比较临床影像分割、生态地表和站点日观测，以及通用科研评测的标签。继承专业质量指标和泄漏风险，逐条保存标注对象、来源、噪声、适用权限、评审和独立测试条件。 [标签规则](label_policy.json) · [11.02 专业指标](../specialty_quality_metrics_next/README.md) · [12.09 泄漏与污染](../ai_leakage_research_next/README.md)

| 类型 | 标注对象、出处与主要噪声 | 正式独立测试需保留 |
| --- | --- | --- |
| 临床影像分割元数据 | 用影像实例、帧、空间参照、分割编号和发行版绑定来源。DICOM 区分 `MANUAL`、`SEMIAUTOMATIC` 和 `AUTOMATIC`；记录软件辅助、实际空间采样与审核过程。共用坐标参照仍需确认位置与所需几何对应。 | 用事先定义的参考标准、标注者独立性、初标差异及后续裁决支持标签。按已核的病例和影像谱系做分组；跨机构泛化另设独立站点和覆盖计划。 [DICOM 分割对象](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_A.51.html#sect_A.51.1) · [算法类型](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.20.4.html) |
| 生态地表与站点日观测 | Map 标签保留网格或区域支撑、观测时间、图例和发行版。站点日保留变量、日期、来源版、单位及 QA 标志。缺值、测定波动、时空错配和图例歧义按原性质登记。 | 地表参照须有独立人员或测量来源、训练样本不重叠、时空对应、图例同口径和使用权证据。站点预测按目标任务预先定义空间和时间窗，并核对可用时点。ESA 原报告的参照样本不公开，NOAA 空 QA 标志只说明没有触发其源校验标记。 [WorldCover 验证报告 V2.0](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf) · [NOAA GHCN-Daily 3.35](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) |
| 通用科研评测 | 题项、问题版本、评分规程、源材料族与答案支持出处独立登记。改写、同一来源多版本、推断题与不同可接受答案须在评测前明确。模型生成结果若用于弱标签，保留模型来源和审核状态。 | 题项和评分规程先固定，保存标签人员的角色、可接受答案和盲复核记录。按来源族和改写谱系划分，核对跨集合重复、拟合与调参分区及模型的前置数据曝光。不能确定曝光时仍待证。 [NIST AI RMF 1.0 MEASURE 1.3、2.1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) · [分组交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) |

数据登记时保留缺失、疑似、冲突、复核及裁决状态。未解决标签不进入监督目标。弱标签可以按事先登记的训练用途和许可独立审查，正式测试使用可核的独立参照。观察或测量标签保存观测方法和质量标记。人工标注记录原始独立评阅、噪声来源和可回查的裁决。任务分别预登记适用人口或地域、可纳入样本、每层最小复核量、一致性统计和目标阈值。任何合成通过均只产生范围内的候选审查状态。

九份官方公开原证或题录回执为 HTTP 200。CLAIM 2024 的 DOI 和题名通过 Crossref 与 NCBI 元数据核到。出版方页面 403、PubMed 网页 203 分别登记，未用取得的题录替代具体指南条款。30 项合成复验通过，并离线重跑继承的 12 项泄漏检查。一致性例保留 3 个计划标注单位，2 个有独立双标，分别为 1 个一致和 1 个分歧，另 1 个待补第二条标注。观测到的合成比例为 1/2，只用于说明分母和未知状态。 [原证回执](source_receipts.json) · [合成复验](verification.json)

```bash
python -B 11_validation/audit_reports/supervised_label_quality_next/verify.py | diff -u 11_validation/audit_reports/supervised_label_quality_next/verification.json -
```

实际标签授权、生产范围、任务阈值与真实独立测试仍需核验。本次未读取患者或栅格载荷，未运行训练或真实评测。G2、G3 保持开放。
