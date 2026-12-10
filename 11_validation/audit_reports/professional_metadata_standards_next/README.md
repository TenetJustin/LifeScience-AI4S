# 07.03 专业数据类型元数据标准预审

固定 Git 基线 `ba6d353547d67dd23fc73e53667c8ff580265b0b`。核对五项正式标准的已保存版本、字段语义和适用对象，逐项对照 M1 `0.2.0-m1` 数据集 Schema 及 `0.1.0` 的伴随记录。13 项关系中有 2 项字段值同义对应（`exact`）、9 项带条件的部分对应（`partial`）、2 项仅用于解释适用边界（`context`）。建议 07.03 部分完成，G2 保持开放。[字段矩阵](field_matching.json) · [独立回执](verification.json)

| 固定标准 | 单位、必填及候选约束 |
| --- | --- |
| TDWG Darwin Core List of Terms 2026-10-13，`occurrenceStatus` 词条 2026-05-26 | 调查事件、出现记录、检测状态和分类身份分别拥有自己的粒度及来源。TDWG 词汇不声明所有交换场景的全局必填。`detected` / `notDetected` 是保留的源字面，候选关系层使用 `detected` / `not_detected`。候选结构要求显式出现状态同时有 `sampling_event_id`，专业审查另核调查范围、努力和可报告类群。没有记录不能补成本地的未检出。 [TDWG List of Terms](https://dwc.tdwg.org/list/) · [`occurrenceStatus`](https://dwc.tdwg.org/terms/#dwc:occurrenceStatus) |
| EML 2.2.0 | 根的 `packageId` 和 `system` 在固定 XSD 为元数据包必填。本地 `source.record_key` 可存来源记录键，默认非必填且没有同语义的必填系统命名空间。`title`、`creator` 按资源基类定义；本地 `title` 必填，`agents` 非全局必填。覆盖及方法依 XSD 模块和资源层级，候选可分别记录数据集范围与溯源活动。 [固定发行 XSD](https://raw.githubusercontent.com/NCEAS/eml/RELEASE_EML_2_2_0/xsd/eml.xsd) · [Dataset 模块](https://eml.ecoinformatics.org/schema/eml-dataset_xsd.html) |
| HL7 FHIR R4 4.0.1 | `Observation.value[x]` 与 `dataAbsentReason` 分别说明实际结果和原因。`DiagnosticReport.result` 引用该报告下的观察；`Encounter.period` 为就诊起止。留存段落证实其语义，资源基数、条件及具体剖面未独立复核。这里用作公开汇总的粒度反例。NHS 的护理事件、CDC/NHIS 的家庭回答及 ONS 的人群率各有计量单位。项目的 `observation_unit` 说明文字不能取代必需的统计分母或人群口径，FHIR 这组字段也不能视作完整的聚合统计剖面。 [Observation 词条](https://hl7.org/fhir/R4/observation-definitions.html) · [DiagnosticReport 词条](https://hl7.org/fhir/R4/diagnosticreport-definitions.html) · [Encounter 词条](https://hl7.org/fhir/R4/encounter-definitions.html) · [公开汇总原证](../../../02_taxonomy/science_review/g2_batch35/README.md) |
| DataCite 4.7 | DOI 引证涉及明确注册对象。`PublicationYear` 在 XSD 为必填，`Version` 可选。候选 `/version/publication_year` 与 `/version/label` 在锁定同一注册对象和源字段时可逐值对应；本地允许两字段为空缺。记录键、概念 DOI 和发布 DOI 分开。 [4.7 正式发布](https://schema.datacite.org/meta/kernel-4.7/) · [固定 XSD](https://schema.datacite.org/meta/kernel-4.7/metadata.xsd) |
| W3C DCAT 3 2024-08-22 Recommendation | 目录、数据集、分发与访问服务分别登记，必填约束由应用剖面承担。候选中 `distributions[].kind` 与 `url` 结合，才有可解释的入口类型。入口是落地页、直取文件或 API 具有不同意义；授权或访问观察分别核验。 [DCAT 3 正式版](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) |

## 实际复跑与候选缺口

逐行回查留存的官方字段定义、官方 URL 及响应 SHA-256，并解析候选 Schema 的固定 JSON Pointer，记录直接必填及本地 enum。实际运行 9 个合成正负案例，覆盖同一发布 DOI 和出版年、缺年、本地 EML 包键、概念 DOI 误代指定发行、聚合人群分母缺乏专用字段、落地页冒充下载、DwC 明确事件与本地枚举。对于只含观测单位文字的通用记录，Schema 可通过；直接写入未建模的 `population_denominator` 会被当前严格对象拒绝。这项结果定位了专业字段缺口，当前映射仍是候选。机器字典复核和公开统计复核这两份既有报告均重新运行并逐字节相同。[原标准登记](../../../01_research/phase_07a/phase07a_v0.1.0/metadata_standards_registry.json) · [候选 Schema](../../../01_research/phase_07a/m1/dataset.schema.json) · [实测细节](verification.json)

正式范围仍需完整的专业类型剖面、字段级必填和转换约束、真实发行实例及独立审查。本轮只使用本地已存回执，未重新取规范原件或数据载荷，也未运行完整外部 XSD 或正式发布校验。[通用机器字典复核](../machine_dictionary_release_next/README.md)

## 复跑

从仓库根目录执行。需要 Python 3.9 或以上、`jsonschema` 及 `referencing`，并可读取固定 Git 对象。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/professional_metadata_standards_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

[复跑脚本](verify.py) · [字段矩阵及适用版本](field_matching.json) · [独立回执](verification.json)
