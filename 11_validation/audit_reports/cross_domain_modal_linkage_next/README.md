# Phase 13 · 跨学科与跨模态数据关联机制

主计划 13.07 本批继承 13.06 的科学实体、断言及来源区分和 12.05 的实际配对条件。对照 6 项官方规范、22 处定位，将跨领域检索的相关线索与科学关系分开，候选规则保留方向、基数、范围、权利和证据。 [逐关系设计与原证](relation_design.json) · [13.06 实体模型](../scientific_entity_relationship_next/README.md) · [12.05 对齐研究](../multimodal_alignment_next/README.md)

| 关系 | 科学边界 |
| --- | --- |
| 同一样本候选与同一次观测候选 | 样本身份须绑定命名空间、版本和发布者证据。同次观测另需验事件、被测对象及属性、单位与时间窗。实体共享或同名只能先做线索。 [SOSA Sample](https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/#SOSASample) · [Darwin Core](https://dwc.tdwg.org/terms/#dwc:eventID) |
| 时空覆盖与共现 | 空间图块相交或重合只支持几何关系，时间窗口和观测尺度另验。共现需要各记录在有采样依据的同一事件中实际出现。同站点、上级样带和邻近日期皆不足以支持同次共现。 [GeoSPARQL 1.1](https://docs.ogc.org/is/22-047r1/22-047r1.html#sf_relations) · [事件与采样力度](https://dwc.tdwg.org/terms/#dwc:samplingEffort) |
| 加工派生 | 方向从衍生组件指向源组件，保留版本、活动和具体转换依据。实际逻辑关系允许一对多等基数约定。错向、重复及多个候选父项应单独提示。 [PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom) |
| 术语与证据 | 按版本保存词表候选映射，宽窄方向与定义明确。文献关系由陈述指向固定来源中的段落及具体证据方向。概念映射、文章引用、科学支持与模型推断各自登记。 [SKOS 映射关系](https://www.w3.org/TR/2009/REC-skos-reference-20090818/#mapping) · [Web Annotation 原文定位](https://www.w3.org/TR/2017/REC-annotation-model-20170223/#text-quote-selector) |

在公开入口只返回有权展示的字段。关联图基于资料用途控制端点访问、对齐运算、证据展示和派生发行。存在歧义、范围不符或证据不足时，各候选与失败原因分别保存，自动关系不进入实体合并或分类发布。遇到同范围声称相反的来源，保留各自版本证据并提交独立复判。

## 复验及验收

对照 JSON 记录的固定规范版次、获取地址、时间、摘要和具体定位。运行 `python -B 11_validation/audit_reports/cross_domain_modal_linkage_next/check_examples.py -v` 可复查 12 项合成测试，涵盖同名误配、空间覆盖误推身份、观测时窗差异、事件共现、反向派生、术语方向、文献证据、权利未决、正常一对多以及歧义和重复边。 [实际日志](verification.log)

建议按机制设计范围验收 13.07。本轮未取得任何实际数据载荷、执行资产配对、建立实体等价关系或改动正式分类和 Schema。实际配对质量、生产实现及手工核准留待获准试点验证。
