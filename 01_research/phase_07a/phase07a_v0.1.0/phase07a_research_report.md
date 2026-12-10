# LifeScience-AI4S Phase 07-A 独立研究报告

2026 年 12 月 10 日 · 通用资产与证据规范 v0.1.0

本阶段建立了一套独立于 A/E 分类树的科学数据资产规范。核验了 22 套权威标准，形成 87 条字段映射、392 个字典路径和 55 处受控枚举。使用 4 组真实资源构建了 6 条资产记录和 207 条正式样例的字段级证据。离线验证通过 35 个用例，其中 7 个应通过，28 个应被拒绝。

## 研究输入和版本核验

Phase 05 V0.2 压缩包以只读方式检查了 ZIP 完整性、条目散列和候选需求 ID。累计注册表有 698 行、698 个唯一 ID。附件中的研究说明、脚本及分类判断作为参考资料读取，执行授权来自当前任务。选取 DREQ-0168、DREQ-0216、DREQ-0237、DREQ-0240、DREQ-0128 的观测单位、科学上下文和 AI 候选用途作为测试设计输入。所选行、候选 ID 及包和 CSV 的 SHA-256 均随交付保存。 [validation_cases.json](validation_cases.json)

标准核验直接读取制订机构官网、固定版本文件、维护者发布 API 或原始论文。注册表保留请求及最终地址、UTC 获取时间、HTTP 响应码、内容 SHA-256、证据摘录和定位。动态入口与版本文档的时间口径分别保存。标准原有字段定义和基数登记于注册表，项目转换和信息损失登记于字段映射。 [metadata_standards_registry.json](metadata_standards_registry.json) · [standard_field_mapping.csv](standard_field_mapping.csv)

| 标准 | 本阶段采用的基准 | 建设用途及边界 |
| --- | --- | --- |
| FAIR | 2016 原始论文 | F、A、I、R 原则用于验收可发现、可访问、可互操作、可复用。认证访问符合相应原则条件，权利以具体许可或协议为准。 [原始论文](https://www.nature.com/articles/sdata201618) |
| DataCite | 4.7，2026-03-03 | 六个强制顶级属性为 Identifier、Creator、Title、Publisher、PublicationYear、ResourceType。版本、许可及关联按实际填报和版本处理。 [4.7 发布页](https://schema.datacite.org/meta/kernel-4.7/) · [XSD](https://schema.datacite.org/meta/kernel-4.7/metadata.xsd) |
| DCAT | W3C Recommendation 3，2024-08-22 | 数据集、分发、数据服务、编目记录和数据系列分开。资产访问入口、下载入口、访问权利及许可证分别映射。 [W3C 规范](https://www.w3.org/TR/vocab-dcat-3/) |
| PROV | PROV-DM、PROV-O，2013-04-30 | Entity、Activity、Agent 与 Usage、Generation、Derivation、Association 说明数据血缘。科学关系另有其自己的证据与上下文。 [PROV-DM](https://www.w3.org/TR/prov-dm/) · [PROV-O](https://www.w3.org/TR/prov-o/) |
| Bioschemas | Dataset 1.0-RELEASE | Schema.org Dataset 的生物资源发布剖面。名称、描述和许可各为 Minimum/ONE，标识为 Minimum/MANY，分发为 Recommended/MANY。 [Dataset 1.0-RELEASE](https://bioschemas.org/profiles/Dataset/1.0-RELEASE) |
| ISA | Model/Serialization 1.0，文档发布 v1.1 | Investigation、Study、Assay 加材料、协议、过程与数据文件。ISA-Tab 和 ISA-JSON 的必填及连线依各自规范。 [抽象模型](https://isa-specs.readthedocs.io/en/latest/isamodel.html) · [文档发布](https://github.com/ISA-tools/isa-specs/releases/tag/v1.1) |
| OBI | v2026-11-03 | 表示研究计划过程、assay 及声明的输入输出。引用词项和 OWL 版本，实际实验仍需取证。 [固定发行版](https://github.com/obi-ontology/obi/releases/tag/v2026-11-03) |
| EDAM | 1.25.20260626T1230Z | 分开表达数据类别、文件格式、计算操作和主题。格式词项用于交换，主题可用于检索。 [固定发行版](https://github.com/edamontology/edamontology/releases/tag/1.25.20260626T1230Z) |
| NCBI Taxonomy | 选择 2026-12-01 月度经典 taxdump | TaxId、名称类别、父节点和等级、合并及退役表。已核对归档目录和格式说明。 [归档目录](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_archive/) · [字段说明](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) |
| Gene Ontology | go-basic.obo 文件头 releases/2026-07-26 | 描述功能、过程、细胞组分。GO 术语、基因产物和注释证据分别管理。该日期是本次官方文件头的实测值。 [GO 文件](https://current.geneontology.org/ontology/go-basic.obo) · [官方文档](https://geneontology.org/docs/ontology-documentation/) |
| MeSH | 官方页面标明 2026 文件在生产，同时显示 2027 词汇 | 用于主题、限定词和补充概念检索。UI 作为词项标识，树号作为该年位置。 [NLM MeSH](https://www.nlm.nih.gov/mesh/meshhome.html) · [树结构](https://www.nlm.nih.gov/mesh/intro_trees.html) |
| Uberon | v2026-11-05 | 解剖结构、组成关系及跨物种连接，关联时保留物种及解剖范围。 [固定发行版](https://github.com/obophenotype/uberon/releases/tag/v2026-11-05) |
| Cell Ontology | v2026-11-13 | 引用标准细胞类型。另保留细胞状态、发育时点、样本身份及预测证据。 [固定发行版](https://github.com/obophenotype/cell-ontology/releases/tag/v2026-11-13) |
| MIxS | 7.0.1 | 主检查表、环境扩展、组合类和 LinkML 槽。必填约束、编码及量纲从对应组合读取。 [固定版 LinkML](https://raw.githubusercontent.com/GenomicsStandardsConsortium/mixs/v7.0.1/src/mixs/schema/mixs.yaml) |
| MINSEQE | FGED 无编号检查表快照 | 五组最低信息覆盖研究对象、读段及质量、处理结果、样本映射、实验和处理协议。库提交格式依库规则。 [FGED](https://www.fged.org/projects/minseqe/) |
| MIAME | 2001 原始论文及 FGED 六项清单 | 微阵列原始与归一化数据、样本因素、实验设计、阵列注释及必要协议。 [原始论文](https://www.nature.com/articles/ng1201-365) · [FGED](https://www.fged.org/projects/miame/) |
| REMBI | 2021 论文及 BioImage Archive model 1.5 | 研究、组件、生物样本、标本、图像取得、关联、分析和注释。档案模型的 Required 标记适用于相应实体。 [原始论文](https://www.nature.com/articles/s41592-021-01166-8) · [BIA 模型](https://www.ebi.ac.uk/bioimage-archive/rembi-model-reference/) |
| NWB | nwb-schema 2.11.0 | 神经生理文件、类型、时钟、单位与扩展。文件标识、仓库 ID 和 DOI 保留各自粒度。 [固定版发布](https://github.com/NeurodataWithoutBorders/nwb-schema/releases/tag/2.11.0) · [格式说明](https://nwb-schema.readthedocs.io/en/latest/format.html) |
| BIDS | 稳定文档 1.11.2 | 数据集与 subject/session 组织、模态文件和 sidecar。BIDS 原生验证使用数据集声明的对应版本。 [BIDS 文档](https://bids-specification.readthedocs.io/en/stable/) · [数据集描述](https://bids-specification.readthedocs.io/en/stable/modality-agnostic-files/dataset-description.html) |
| Darwin Core | 术语表 2026-10-13，occurrenceStatus 词条 2026-05-26 | 调查事件、出现记录、鉴定、分类及位置。推荐值 detected、notDetected，旧值需保留原文并核对调查用途。 [版本化术语表](https://dwc.tdwg.org/list/) · [词条](https://dwc.tdwg.org/terms/#dwc:occurrenceStatus) |
| EML | 2.2.0 | 生态数据包、表与列、覆盖、方法、分发及许可。必填依 XML 模块及应用剖面确定。 [发布记录](https://github.com/NCEAS/eml/releases/tag/RELEASE_EML_2_2_0) · [模式](https://eml.ecoinformatics.org/schema/) |
| MIAPPE | 1.2 | 植物表型研究、材料、观测单元、变量与计量尺度。字段和基数按发行清单读取。 [v1.2 清单](https://raw.githubusercontent.com/MIAPPE/MIAPPE/v1.2/MIAPPE_Checklist_Data_Model.tsv) |

映射 CSV 的 direct 表示语义和粒度在指定方向一致，conditional 表示经过条件审核才能使用，partial 表示映射其中一部分，retain_source 表示由来源保留原值。部分映射不能无损回写标准。固定内容优先按发行号或 Git 标签引用。滚动入口以收集时的发布标识、时间和响应体为证。

## 通用资产 Schema

| 文件 | 核心字段与实施范围 |
| --- | --- |
| [dataset.schema.json](dataset.schema.json) | 管理 ID、持久标识及标识粒度，来源、发布者、数据版本和更新，研究对象、观测单元、样本、方法、条件和模态，文件格式、专业标准声明、计量、不确定性、分发、权利引用、AI 用途及独立分类字段。 |
| [access_policy.schema.json](access_policy.schema.json) | 资产、元数据、指定分发三个政策范围。访问制度、实际检查、许可证、协议以及训练、推理、检索、评测、再分发的动作约束有独立字段。 |
| [scientific_entity.schema.json](scientific_entity.schema.json) | 研究实体、文献、样本、实验、抽样事件、模型以及标识和术语版本。材料谱系、实体类型及样本条件可分别记录。 |
| [relationship.schema.json](relationship.schema.json) | 具类型的源与目标、谓词和认知类型、方法和作用范围、已关联的实验/模型/样本/调查节点、单位与不确定性。 |
| [provenance.schema.json](provenance.schema.json) | 活动类型、责任方、输入输出、方法和工具版本、时钟、运行标识及变更记录。仅找到活动输入或输出时允许保全已取得的信息。 |
| [evidence.schema.json](evidence.schema.json) | 目标记录类型、ID 和 JSON Pointer，核验状态、证据基础、原值与规范值、单位和转换、来源和定位、获取与核验时间、冲突裁决。 |

资产自身版本、所用标准版本、术语版本以及项目 Schema 版本各自保留。正式分类字段只含 scheme、code、scheme_version，待发布方提供正式版本后挂载。校验器禁止候选 DREQ 编号进入该字段。阶段样例不含正式 A/E 编码。

受控枚举区分实验观测、计算衍生、人工设计、AI 预测、统计推断和人工知识整理等产生方式。用途采用训练、推理输入、检索索引或评测，与输入、目标、真值或参考材料等角色组合。只有有来源的用途陈述才能进入正式元数据。训练适用性与动作授权有各自证据。

## 字段级证据和发布

1. 记录对象及范围，选择支撑该字段的原始资料。文献 DOI、仓库 accession、发行版或带哈希的快照分别回存。定位可用 JSON Pointer、节、表格单元、行段或 HTTP 回执。
2. 保留实际原值和标准化值。转换单位、名称或枚举时填写可回查的转换依据。原始证据可以含结构化片段，目标使用具体的原子值。
3. 证据基础区分来源声明、实际观察、项目计算、科学推断及设计判断。来源明确报告模型结果时，公开记录的是来源的陈述，关系仍标为模型预测并保存上下文。
4. 内部管理缺失、证据不足、无法获取、冲突、不适用、待核验、已核验共七种状态。冲突保留至少两个来源和处置缘由。后续选择依据时保留旧证据、前后关联及裁决标识。未确认字段留空缺。
5. 正式包只收录已核验字段。本地管理 ID 和 Schema 版本豁免直接来源要求，其余说明、作用范围、角色、标识和权利结论都要有证据。校验器检查指针、值、单位和关联，语义充分性由审查者通过来源逐条核对。

数组证据用真实索引，字典中的星号只作为字段模板。编辑发布包、增删或重排数组时，需一起迁移指针并重跑验证。日期时间带时区。各来源值和字段缺省都不由 AI 推填。

## 科学知识关系

| 关系 | 记录条件 |
| --- | --- |
| 科学关联 associated_with | 保留具体对象、人群、关系建立方法、来源及不确定性。 |
| 因果主张 causes | 关联实验节点，保留干预或识别方法、作用方向和研究范围。当前剖面覆盖有实验上下文的因果主张。因果证据强度由科学审查判断。 |
| 实验测量 measured_in 和现场观察 observed_in | 保留测定、样本、时间和采集上下文。现场检测状态必须指向同一个实际调查事件。 |
| 预测 predicts 和统计推断 inferred_from | 预测关联模型。统计推断记录方法、范围、估计及不确定性。 |
| 人工整理 curated_link 和 about_entity | 记录整理依据和来源范围。外部术语映射保留版本和关系类型。 |
| cites、derived_from、version_of、packaged_in、generated_by | 分别对应文献引用、数据衍生、版本、归包及活动生成。生成关系需与活动输出一致，数据衍生和版本链不能成环。 |

## 真实资源试验

| 资源与 Phase 05 输入 | 实际核验与边界 |
| --- | --- |
| OpenNeuro ds000001 1.0.0，DREQ-0168 | DataCite 注册了版本 DOI。固定标签的 BOLD sidecar 报告 RepetitionTime 为 2 秒，结果仅限定在该 sidecar。仓库声明 BIDS 1.0.0，现行稳定版文档用于研究字段语义。实测仅为 DOI 元数据可读。固定标签的 dataset_description 写 CC0，README 写 PDDL v1.0，冲突在内部保留，正式样例对资产级训练和再分发许可留空。 [DataCite](https://api.datacite.org/dois/10.18112/openneuro.ds000001.v1.0.0) · [固定版描述](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/dataset_description.json) · [固定版 README](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/README) · [BOLD sidecar](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/task-balloonanalogrisktask_bold.json) |
| GBIF 的 EOD – eBird Observation Dataset，DREQ-0216 与 DREQ-0237 | 区分数据集键、DOI、抽样事件 ID 和分类单元键。一条实际检测记录验证了现场观察边。API 总数保留筛选器和时间。CC BY 4.0 限定为 GBIF 对该数据集的声明，档案下载入口仅作分发地址。 [数据集](https://api.gbif.org/v1/dataset/4fa7b334-ce0d-4e88-aaae-2e0c138d049e) · [出现记录](https://api.gbif.org/v1/occurrence/1195119796) · [许可文本](https://creativecommons.org/licenses/by/4.0/legalcode) |
| NEON DP4.00067.001 及 DP4.00200.001，DREQ-0240 | 源说明区分风和 CO₂ 实测输入与通量估算。测试分别保存通量产品、捆绑产品概念和带独立 DOI 的 RELEASE-2026。归包关系仅在产品概念级，测试拦截了将归包替换成计算衍生的记录。独立下载的不可用状态来自仓库说明。 [通量产品](https://data.neonscience.org/api/v0/products/DP4.00067.001) · [捆绑产品](https://data.neonscience.org/api/v0/products/DP4.00200.001) |
| BioStudies E-MTAB-6967，DREQ-0128 | BioStudies 报告小鼠胚胎日龄 6.5 至 8.5 和单细胞观测粒度，登记明示对应文献。Phase 05 指出的 HCA 标签疑点需要独立验证。本次 HCA dcp49 项目端点返回 404，内部记录为无法获取。正式样例仅发布 BioStudies 支持的日龄及论文关联。 [BioStudies](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-6967) · [原始论文 DOI](https://doi.org/10.1038/s41586-019-0933-9) · [HCA 查询端点](https://service.azul.data.humancellatlas.org/index/projects/1defdada-a365-44ad-9b29-443b06bd11d6?catalog=dcp49) |

## 工程复现

六个记录根采用 JSON Schema Draft 2020-12 和本地解析的相对引用。本项目暂用 lifescience-ai4s.invalid 下的逻辑 Schema 标识，运行时从交付目录注册对象。验证使用 Python 3.12、jsonschema 4.26.0 和 referencing 0.37.0。字段字典收录字段的定义、类型、父级必填、枚举和条件约束。 [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12) · [common_metadata_dictionary.json](common_metadata_dictionary.json)

在交付目录执行以下命令重跑用例。结果包含实际诊断、输入散列及交付物交叉一致性。依赖已安装时，执行过程离线完成。

```bash
python validate.py --report validation_report.json
```

验证单独的正式候选包并生成已通过验证的输出。包结构由 profile 和 records 两个顶级字段构成，实例如 validation_cases.json 的 fixtures。

```bash
python validate.py --bundle release_candidate.json --release-output checked_release.json
```

网络获取与语义核对已实际执行。URL、原始定位、最小摘录与散列用于回查。离线验证以已记录的证据为输入，实时复核需要重新请求上游并记录时间。本阶段覆盖通用元数据、证据一致性及实体关系。专业载荷的原生格式验证、训练权利裁决和平台长期访问许可仍需按具体发布处理。 [validation_report.json](validation_report.json) · [decision_log.md](decision_log.md)
