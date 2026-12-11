# Phase 04.14 · JRC 地表水制品的评测分母与缺测边界

固定基线 0bc80a715e31709b5e26daa6e50b83fb62ab3d00。承接项目对 JRC Global Surface Water 资产版本的研究，本轮补核历史验证分母与现行产品元数据。使用此制品评估模型时，需要保留遥感观测、作者控制点与模型或分类衍生产品的不同角色。公开材料未核得控制点均来自原位直接实测。Phase 04.14 建议维持部分完成。 [既有版本核查](../g2_asset_identity_batch40/README.md) · [Pekel 等正式论文](https://www.nature.com/articles/nature20584)

| 评估对象 | 分母、缺测或权重的原证 |
| --- | --- |
| 原研究总体描述 | JRC FAQ 报告原研究用了 3,066,102 景 Landsat 光学输入影像和超过 40,000 个用于验证的控制点。控制点精确总数未核。FAQ 总结假水体低于 1%、水面遗漏低于 5%，这两个数适用于该历史评估的概述，不能套到每个传感器或类别。 [JRC FAQ](https://global-surface-water.appspot.com/faq) |
| 实际 Landsat 8 季节性分母 | Nature 扩展表 1 的 commission 面板列 671 个正确水样和 10 个首行样本，合计 681，准确率 98.53%。omission 面板列 1,151 个正确水样和 336 个首行样本，合计 1,487，准确率 77.40%。永久性层和整体层各有自己的分母，六个表格比率均按已刊有效位数重算。原表两个面板首行均印 “Misclassified as land #”，照录并保留口径提示。面板归属以出版者标题为准。 [扩展表 1](https://www.nature.com/articles/nature20584/tables/1) |
| 长期像元频次 | JRC 指南按相同历月合计水体探测次数 WD 和有效观测次数 VO，先算月比值，再对月比值求平均，以缓解干季有效观测更多导致的偏差。合成例中两个月分别为 9/10 和 1/2，月频率平均为 0.70，把两个分母直接相加会得到约 0.8333。该公式用于长期像元出现频次，不作为历史验证总体统计的权重。 [JRC 指南第 3 页](https://storage.googleapis.com/water-world/downloads_ancillary/DataUsersGuidev2024_v.5.pdf) |
| 三种计数及掩膜 | v1.4 元数据把 detections、valid_obs、total_obs 分别定义为水体探测、有效观测和可用景次，三者不能替代。目录会掩膜从未检出水的区域，且 occurrence 的像元掩膜值与其自身数值相同。遇到掩膜或有效观测为零时，没有证据支持将其补为干地或将掩膜当成独立权重。只有确证有效观测且零检出时，才可记为该观测条件下未检出水。 [v1.4 元数据目录](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_Metadata) · [制品目录](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater) |
| 版本适用性 | 制作方标明 1984–2015 为原历史验证期，后续扩展未接受同一验证。未取得逐点标签、历史面板抽样权重或独立现场参考记录，无法定量转移历史指标到新增年度或自定义评测人群。 [JRC 发行说明](https://global-surface-water.appspot.com/download) |

## 复跑

evidence.json 保存九项来源回执、Landsat 8 扩展表影像的人工转录和可按面板复算的分母。出版图像只包含数值表。机器复跑验证文件哈希与表图链接，并从人工转录复算六行；再次检查转录应直接查看出版表图，首次机械 OCR 的失真结果未采用。16 个测试在 fixtures.json。source_snapshot_replay.json 保存九个实际快照哈希和 18 项原文断言。只读取正式文档、出版数值表及元数据，未获取遥感载荷、训练模型、代码、地点或控制样本记录。

    python 11_validation/audit_reports/phase04_evaluation_denominator_next/verify.py

附加 --source-cache /tmp 可用匹配哈希的已缓存正式文证复跑。PDF 原文检查依赖 pdftotext。
