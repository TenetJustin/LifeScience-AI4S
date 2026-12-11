# 07.13 数据集与实体、实验、模型关系复核

基线为 `a43124bd50640c6975553c278853c1aa532300f5`。建议把 **07.13 标记为部分完成**。三类关系均有可用设计与结构验证，实验端点同一性、模型产出与计算活动的绑定，以及模型实际训练或评测的输入角色仍有可复现缺口。 [主计划](../../../MASTER_PLAN.md) · [机器可读逐类关系规则](relation_rules.json)

| 关系族 | 可继承规则 | 需补条件 |
| --- | --- | --- |
| 科学实体 | 目录主题采用数据集指向科学实体的 `about_entity`。样本或标本另保留对象角色。出现记录保留所观察的分类单元、事件及同一调查范围下的检测陈述。 | 归属、术语映射和实际取样须对应具体来源。仅读到一个分类单元时，无法据此确认有个体样本。 [Darwin Core 术语](https://dwc.tdwg.org/terms/) · [已复核的 GBIF 出现记录](https://api.gbif.org/v1/occurrence/1195119796) |
| 实验 | 用 `measured_in` 保存测量陈述及实验、样本或采样事件情境。具体数据文件的生成可用 `generated_by` 指向负责测量或获取的 provenance 活动。保存测定、输入角色、输出及版本。 | 现有校验器接收语境指向另一项实验的直接实验边。对明确指向单项测定的边，需要绑定实验端点和语境，跨实验角色需另有证据。 [ISA Abstract Model §1.1.3](https://isa-specs.readthedocs.io/en/latest/isamodel.html#assay) · [PROV-O 的生成关系](https://www.w3.org/TR/prov-o/#wasGeneratedBy) |
| 模型 | `predicts` 记录具模型情境的预测关系，`generated_by` 保存实际生成活动。训练、评测和普通计算各自绑定输入角色，明确具体数据版本、范围、模型与运行。 | 两条边独立通过时可能引用不同模型。 `ai_uses` 可登记用途与适用依据，缺少逐输入、逐运行的结构化角色引用。 [PROV-O 的限定使用及角色](https://www.w3.org/TR/prov-o/#qualifiedUsage) · [MLflow 数据输入文档](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.data.html#mlflow-data) |

五个官方端点均取得 HTTP 200。GBIF 回核 `taxonKey`、`eventID`、`occurrenceStatus` 和 `datasetKey`，与仓库 eBird 剖面的两个端点及检测范围一致。Darwin Core、ISA、PROV-O 与 MLflow 回执分别保留引用片段和字节摘要。MLflow 发布地址滚动，引用边界以本次取证快照为准。 [原证回执](source_receipts.json)

原 Schema 与 M1 候选 Schema 各复验 12 项。24 项均重现既定诊断，内含两个版本合计 14 项正确拒绝、4 项结构接受、2 项用途记录和 4 项缺口复现。错误方向、把模型挂为样本、把样本挂为模型、缺测定语境、预测冒用实测类型与活动缺输出这类情况已被拦截。两种仍无诊断的缺口分别是直接测定边指向实验甲而语境引用实验乙，以及预测陈述引用模型甲而声称产生预测数据的活动输入只记录了模型乙。由此确认当前 Schema 的已通过形态仍需独立关系证据。实验和模型案例均为合成输入。 [保存结果](verification.json)

在仓库根目录离线重放，使用现有 Phase 07-A、M1 的 Python 依赖。

```bash
python -B 11_validation/audit_reports/metadata_entity_relations_next/verify.py | diff -u 11_validation/audit_reports/metadata_entity_relations_next/verification.json -
```

本批交付为关系设计补充与行为审计。当前实现和原研究基线原样留存，G2 和 G3 继续开放。
