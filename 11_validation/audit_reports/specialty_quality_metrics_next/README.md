# 11.02 专业数据质量指标设计

以 `1d87e1c3a84fa445e55499f7152a46edf616451e` 为基线，建议验收主计划 **11.02 的首批专业质量指标设计**。该批次覆盖四种具体数据类型、五项指标。每项分别记录度量单位、分母、原证、合规规则和待实测条件。后续专业数据类型按各自目录和试点补充。 [主计划](../../../MASTER_PLAN.md) · [指标注册表](metric_registry.json) · [Phase 11 质量规则](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

| 类型与指标 | 度量和边界 |
| --- | --- |
| 临床 CT 图像头部，像素间距字段合规 | 每个传统单帧、多行多列 CT 实例为一个单位。分母为清单中按剖面适用的预定实例，分子为具有有限正值、按行列顺序解释并规范为 mm 的 `Pixel Spacing (0028,0030)` 实例。已证的单行或单列另记排除，缺头部或未核的解释保持待证。该项检验空间元数据，不能证明标定或诊断标注的正确性。 [DICOM PS3.3 2026e Image Plane](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.2.html) · [像素间距顺序及数值](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_10.7.html#sect_10.7.1.3) |
| WorldCover v200 遥感 Map 图层，类别码合规 | 以固定网格的预定像元为单位。只有依据同版掩码查实的 NoData 可从分母排除，表 3 的 11 个整数类码进入分子。InputQuality 另报质量语义，不接受为类别或独立真值。 [产品手册 V2.0 §3.3 表 3](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf) |
| WorldCover v200 遥感 Map 图层，独立参照一致率 | 以地图和参照的计划配对为单位。仅纳入可授权、可证明独立及训练不重叠、时空和图例相符的参照，分子为双方类码一致的配对。分别报告各层计划数、可评数、权利或独立性待证及不合格原因。ESA 报告的参照样本不公开。固定分片仍缺可用参照，已发表的全球或洲级统计不赋给该分片。真实验收先预登记抽样、权重、最小分层样本及目标阈值。 [验证报告 V2.0 §§2.1.1–2.1.2](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf) · [固定分片复核](../../asset_pilot_precheck_next/README.md) |
| NOAA GHCN-Daily TMAX 站点时序，日值完整和质量状态 | 固定发行、序列、站点和日期窗，以站点日为单位。完成唯一日值、源单位十分之一摄氏度及源 QFLAG 检查的日计入分子。预期日由外部采样计划登记，`-9999`、无记录或缺标志留作未评。有效 0 值和闰日保留。QFLAG 有标记的日对本清洁度剖面单列，本机输出不推断实际温度误差。 [NOAA GHCN-Daily 3.35 格式](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) |
| 文献证据，可回查的原始支持覆盖率 | 以每条计划用作正面科学支持的断言为单位。验证确切文献 DOI、原文定位、确实支持的范围及截止日已知编辑状态。撤稿可供历史审查但不计正面支持，缺原文定位、未查编辑状态或版本错配分别报告。Crossmark 只提供可核的更新线索，空记录仍须查直接原源。 [Crossref 更新登记](https://www.crossref.org/documentation/register-maintain-records/maintaining-your-metadata/registering-updates/) · [Crossmark](https://www.crossref.org/documentation/crossmark/) |

确定规则型的 100% 目标仅用于所选范围的硬约束或正面证据完整性。一致率和清洁日值比例均保留待结合用途设定的实际阈值。报告先列计划数、证实排除数、可评单位、已知失败、未知及不合格数。可评子集比例与计划分母、覆盖范围一起发布。无可评项时比例缺省。分层不完整时保留未达标或待实测状态。

八个官方端点 HTTP 200。留存一条早期验证报告候选路径 HTTP 404，并通过官方入口查到正确的报告。28 项合成用例和另一个分层覆盖复验通过。用例检查头部字段次序、明确 NoData、错误类型、非独立或错时相参照、时序缺失与重复日、QA 标记、错 DOI 和过期编辑状态。未读取真实图像、遥感载荷、站点载荷或受控数据，也未实测任何真实精度。 [访问与原证回执](source_receipts.json) · [复验回执](verification.json)

```bash
python -B 11_validation/audit_reports/specialty_quality_metrics_next/verify.py | diff -u 11_validation/audit_reports/specialty_quality_metrics_next/verification.json -
```

试点实测和用途准入继续按对应任务验证，G2、G3 保持开放。
