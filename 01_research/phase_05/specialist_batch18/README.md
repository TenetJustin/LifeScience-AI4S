# Phase 05 第18批 · 计量、统计和数据治理

研究基线为 `763ad1a7f47398a0f6e035f47cd6ad86e6fc9dd7`。按该版候选注册表，实际覆盖研究方法域 A10 的十项。保留十个原始 DREQ、原类型处置状态和候选身份，补充观测单位、评价单位、必要上下文、收录与排除、AI 用途和每条建议的证据限制。每项均与第 2–17 批按 ID 排重。

## 逐项边界

| DREQ | 核验结果 |
| --- | --- |
| 0518 | 以证书版本和参考属性为单位区分认证、非认证和有效期。保留参考实体角色。 [NIST SRM 1515，第 1 页](https://tsapps.nist.gov/srmext/certificates/1515.pdf) |
| 0519 | 比对项目、参与机构对被测量的报告、比对参考值及等效度各有记录范围。ILAC 目录支持能力验证的认可用途。 [CIPM MRA-G-11 第 14–16 页](https://www.bipm.org/documents/20126/43742162/CIPM-MRA-G-11.pdf/9fe6fb9a-500c-9995-2911-342f8126226c) · [ILAC P9 发布列表](https://ilac.org/publications-and-resources/ilac-policy-series/) |
| 0524 | 区分合成场景、独立重复及聚合性能估计。保存参考参数的角色与有限重复的 Monte Carlo 标准误。 [ADEMP，§3.2、§5.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492164/) |
| 0544 | 评测泄漏记录以实体键、分组键或有依据的近邻命中为单位，并标明信息可用时间、目标泛化人群和分割版本。 [scikit-learn，数据泄漏](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) · [分组交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) |
| 0547 | 预测与参考结果相联后支持校准评测。独立错误记录需可定位的判断与参考依据。区分分箱校准和受判别能力影响的汇总分数。 [scikit-learn，概率校准](https://scikit-learn.org/stable/modules/calibration.html) |
| 0558 | 记录版本化词表概念和关系，标出直接上下位与传递闭包的差异。 [SKOS §4、§8.6.6](https://www.w3.org/TR/skos-reference/) |
| 0559 | 跨词表映射以端点对、版本、关系类型和审查依据为单位。会议本体实例区分可信范围和审查者一致性。 [SKOS §10](https://www.w3.org/TR/skos-reference/#mapping) · [OAEI 2024 会议本体分轨](https://oaei.ontologymatching.org/2024/conference/index.html) |
| 0561 | 目录记录、分发记录和数据服务各按所用模型标记。XSD 支持字段合法性检查，跨标准字段意义需独立证明。 [DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) · [DataCite 4.6 属性文档](https://datacite-metadata-schema.readthedocs.io/en/4.6/) · [官方 XSD](https://schema.datacite.org/meta/kernel-4.6/metadata.xsd) |
| 0563 | 互操作性测试的输入图、所用形状图、预期结果与实际报告分别保留。 [W3C SHACL 测试套件](https://w3c.github.io/data-shapes/data-shapes-test-suite/) · [SHACL §3.6](https://www.w3.org/TR/shacl/#validation-report) |
| 0565 | 治理评估逐项记录指标、适用性、自动证据和人工判读。自动检查范围以可判定的指标为界。 [RDA FAIR Data Maturity Model](https://zenodo.org/records/3909563) · [F-UJI 评估说明](https://github.com/pangaea-data-publisher/fuji) |

## 文件与复验

- [adjudications.psv](adjudications.psv) 是逐项主表，`source_anchor_ids` 引用 [evidence_receipts.json](evidence_receipts.json) 的证据锚。该文件记录 16 份已读取来源及 23 条本次逐字核对的定位，包括请求 URL、实际 URL、UTC 获取时间、发布版次、响应字节数和 SHA-256。
- [retrieval_notes.json](retrieval_notes.json) 是另外十次访问的执行日志。NIST 两个路径为 HTTP 200 的不可用提示，BIPM 旧路径返回 404，ILAC P9 正文直链超时。其他响应作为候选替代或入口记录。ILAC 的证据范围为可读发布列表。
- [verification.json](verification.json) 是 [verify.py](verify.py) 的确定性输出。它核验基线候选注册表、DREQ 保留和排重、候选状态、收录范围字段及来源引用。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch18/verify.py`。如需核对原响应，以来源 URL 保存各项为 `SOURCE_ID.fetch` 后加上 `--source-cache 原文件目录`。网页最新版可能变化，哈希不同须重新记录版本和读取时间。PDF 按页码查证，网页按章节及邻近短句查证。
- 核验范围为证书与分类属性、标准、统计方法及公开治理文档。证据锚用于候选边界，真实科研载荷、实验操作和正式类型准入均未纳入本批。G2 保持待审。
