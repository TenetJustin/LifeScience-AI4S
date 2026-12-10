# Phase 04 · 科学数据体系对 AI 需求的覆盖缺口

针对主计划 04.15，用固定版本的五项公开官方规范比较可表达的数据属性及其证据边界。DataCite 对应资源登记，DCAT 对应目录与分发，PROV-O 对应活动及实体谱系，BIDS 提供一个专业领域剖面，Croissant 提供数据记录和机器学习拆分表达。继承 Phase 01 对国标学科代码和 OECD FORD 的原证核验，它们能够支撑分类和统计，具体资产和字段证据需要相应资产规范。 [Phase 01 权威条款复核](../authority_acceptance_next/README.md)

| 复核事项 | 研究结果 |
| --- | --- |
| 版本与实际文件 | 资源标识、分发、直接下载和文件摘要有规范表达。采用 DOI 或访问页的记录仍需核验具体文件与实际取得结果。 |
| 单元、粒度和配对 | 专业对象和会话定义、记录键与字段来源有公开表达。科学单元、同一时空对齐和配对基数依各专业与实际样本验证。 |
| 原始、派生及参考材料 | 专业规范和活动谱系可区分来源及派生。数据成因、模型输出和独立比较真值还需分别核实。 |
| 评测独立性 | 拆分结构可以表达。拆分成员、组键、发布时间截点、重复检查和判定需保留实际记录。 |
| 用途和质量 | 许可、访问权及政策有属性可存。训练、评测与再分发按具体分发判断。未测、实测零与有效阴性仍按科学语义和专业数据字典区分。 |
| 活动溯源 | 活动和其输入输出有通用关系。工程验证需将实际输入版本、工具版本和输出摘要绑定到可重跑记录。 |

现有 M1 数据集 Schema 可保存成因、质量、不确定性、AI 用途的证据等级与访问政策引用。已解析八个 JSON Pointer。现有 `ai_uses.context` 是文本，成员清单、独立性数据和实测结论需继续沿实际用例连接。 [M1 Schema](../../../01_research/phase_07a/m1/dataset.schema.json)

**验收建议为部分完成。** 本次完成八类缺口的逐项对照及反例定义，识别可直接复用的标准能力和需要实测的项目条件。专业标准对照只有 BIDS 一个采样剖面，尚未覆盖主计划的其余科研方向和所有代表性范式，也没有实际发布的缺失率。04.12–04.14 继续分别验收，正式任务状态和关卡由主线决定。 [逐项矩阵与取证记录](scope_gap_matrix.json)

## 复核方法

逐项下载矩阵 `primary_sources` 的 `official_url`，本次五项均返回 HTTP 200。按矩阵所列 `locator_kind` 在 XSD 元素名或 HTML ID 定位原规范条款，并对照 `bytes`、`sha256`。官方页面发生更新时保留新响应和日期。以基线提交读取项目 Schema，再解析 `project_schema_check.resolved_pointers`。矩阵中的拒绝例是拟验证的可重复条件，本轮未宣称执行真实资产测试。

[DataCite 4.6 XSD](https://schema.datacite.org/meta/kernel-4.6/metadata.xsd) · [DCAT 3](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) · [PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/) · [BIDS 1.10.1](https://bids-specification.readthedocs.io/en/v1.10.1/common-principles.html) · [Croissant 1.0](https://docs.mlcommons.org/croissant/docs/croissant-spec.html)
