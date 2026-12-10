# Phase 12 · 多模态配对与科学实体对齐

主计划 12.05 的独立研究继承 04.07、04.14 和 04.15，补充检查级影像和报告、历史条件、生态图块、计量、弱参照和独立证据的对齐要求。核验 7 项公开正式规范、22 处原文定位。 [证据与结构化规则](alignment_evidence.json)

| 对齐对象 | 核查条件 | 明确保留的失败或未决 |
| --- | --- | --- |
| 医学影像与文本 | DICOM Study Instance UID 标识检查，Frame of Reference UID 描述空间框架。经来源证实的一份报告可联系多幅同次图像，一对多关系有明确方向。既往影像另记观察时间和当前任务的条件角色。 | 同患者多次检查不能自动作为同时测量。像素级关系另检框架、变换和有效区域。重复边保存但不增加配对计数，竞争指向全部保留待审。 [DICOM Study Module](https://dicom.nema.org/medical/dicom/2025e/output/chtml/part03/sect_C.7.2.html) · [Frame of Reference](https://dicom.nema.org/medical/dicom/2025e/output/chtml/part03/sect_C.7.4.html) |
| 生态多传感器图块 | 区分 STAC 项目足迹、原生栅格形状、坐标和变换，以及各传感器现象窗口。通过有证版本限定配对区域、采样单位和用于标签的参考年。 | 同一包围框不能推出像素对应、林分与单株一致或同时采集。容差、聚合和坐标变换须各自限定，缺少条件时保留未匹配。 [STAC Item 1.1](https://github.com/radiantearth/stac-spec/blob/v1.1.0/item-spec/item-spec.md) · [Projection 2.0](https://github.com/stac-extensions/projection/blob/v2.0.0/README.md) |
| 身份、版本和单位 | 每条保留原生命名空间、实体键、发行版和源映射证据。记录量纲、实际被测属性、原单位、转换版本及复验条件。 | 同名标识与资源级版本关系不足以建立记录级身份。同量纲、同字符串或同数值不足以确认同一被测属性。 [DataCite 4.7 RelationType](https://schema.datacite.org/meta/kernel-4.7/include/datacite-relationType-v4.xsd) · [UCUM 2.2](https://ucum.org/ucum) |
| 弱参照、缺失及来源重复 | 区分真配对、来源衍生标签、独立参照与模型参考。独立证据数根据源、版本、可定位范围与已证衍生关系核对。 | 受限、未测、缺标、不适用和实际有效阴性分别保存。镜像保留获取路径，重刊或同源派生不能自动增加独立证据。 [PROV-O 派生与替代标识](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom) |

## 试点留证与复验

沿用 P12-T05–08 的测试规范，按左/右记录及组件固定配对表，记录适用科学单位、来源身份、时空窗、变换版本、证据和缺失理由。先按适用对象设置对齐条件，再留出独立对象或采样组作为复核依据。每类报告匹配、错配、歧义、缺证及不适用分母。主计划未固定的距离、时间和重采样阈值依实际试点预先声明。 [Phase 12 原规范](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

从 JSON 的来源索引逐项获取正式规范，对照版本、实际回执、摘要和原始定位。执行 `python -B 11_validation/audit_reports/multimodal_alignment_next/check_examples.py -v` 可重跑 14 个确定性用例。覆盖错版、相同患者但不同检查、历史顺序、时窗越界、缺坐标变换、同量纲误配、关系基数、假缺失、弱参照和重复证据。用例全部通过。 [实际运行日志](verification.log)

**建议按独立研究范围验收 12.05。** 已形成可回查的方法研究和可复跑的合成对齐反例。实际临床及生态载荷、独立样本对照、阈值有效性和真实覆盖均未核验，保留在获准试点和后续阶段。
