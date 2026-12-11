# Phase 12｜AI-ready 数据建设研究

研究稿 0.1 · 2026-12-10 · 对应 12.01–12.16。以 [Phase 08-A](phase-08a.md) 的真实发布记录界定可能的输入，以 [Phase 11](phase-11.md) 的逐用途准入为前置，以 [Phase 14](phase-14.md) 的预注册场景为下游。此处的 manifest 是研究附件。待主 Codex 明确正式类型、字段及发布接口后再做适配。

## 1. 先定义任务，再判断数据是否可用

对于每个任务，先冻结预测对象、输入可获得时点、参照标签、允许的读写用途、目标泛化总体和评测环境。适用性分为 `candidate`（仅题录）、`qualified_for_task`（按该任务、派生版本和用途通过）、`blocked`（硬要求未满足）。同一资产可以对目录检索开放，对训练待审。任务适用性与科学主分类、文件格式分别记录。

| 研究需求 | 最小可用样本和约束 | 划分与实际评估 |
| --- | --- | --- |
| 基础模型预训练 | 描述来源、语种或模态、采样和去重策略，记录原始与派生 ID、授权、采样权重。公开评测语料按版本列入排查清单 | 对所有可访问预训练语料检查精确及近重复，记录未知覆盖。外部模型无训练清单时保留污染风险和独立验证结果 |
| 监督学习与生成建模 | 标签须标出采集方法、标注者、判读协议与不确定性。同对象的重复测量、原图与裁块绑定。生成的图像、缺失补值、计算结果有独立证据类型 | 按设计泛化对象分组。生成质量只与独立的真实参照比较。训练集内的合成及增强样本继承父本组和用途限制 |
| 多模态与动态系统 | 确定样本、时间窗、空间粒度、单位、时钟与坐标系。仿真另存场景、参数版本、随机种子和求解器。观测、仿真和预测在评测中分层 | 按重复轨迹、站点、完整场景或未见时段分组。预测截断前后保留所需间隔，按时间戳验证标签成熟 |
| 知识图谱与 RAG | 每条边或文本段保存证据 ID、版本、范围、指针和权利。实体 ID 与名称同义词分开；推断边有方法与置信度 | 固定证据快照、索引和询问时点。证据库允许含协议已授权的答题原始材料，隔离评测题、标答、样例解答、私有工作记录与超出时间截断的来源 |
| 科研 Agent | 简单只读工作流记录工具版本、允许的操作、输入和输出的溯源、错误及人工复核。工具响应中的事实和推测都有来源类型 | 按研究任务或工作流族分组。以来源回查、权限正确、可复跑及缺证时弃答验收。实验例使用植物表型、生态公开题录等资料 |

目前可用性判断限于题录。P08A-01 可作为植物多模态表型研究候选。P08A-02 的图像级标签及部分图像的像素掩码应分别验证适用样本。P08A-03 可用于重复样地观测的时空划分设计，当前使用权限以已核定的版本与用途为准。优先登记供给缺口，包括同个体多尺度配对键、跨站可比标签、真实零值及未测状态、独立泛化组和可审计的对照/阴性结果。记录不足证据和拟补材料，真实稀缺性另用 Phase 09 的资源普查验证。 [试点案例](pilot-cases.json) · [P12-E07](https://zenodo.org/records/20759414)

## 2. 加工流程与交付接口

1. **登记与冻结。** 固定源资源 ID、发布版本、对象清单、许可及条款版本、资产/子集/用途决定、抓取时点、方法、字节数和 SHA-256。发布者提供的 MD5 等原样保存为比对值；实测 SHA-256 仅在读取对应字节后填写。保存可信目录指针，采用最小获授权载荷。待定对象只进入候选目录。
2. **无损登记与校准。** 为原始文件、观测和标签建立独立 ID。量值保存 `raw_value/raw_unit` 与转换后的 `value/unit`、规则与版本；日期保存源时区/精度并归一时间。原始像素、标签及元数据通过内容摘要和指针追溯。多尺度图像使用与文件版本相符的 OME-Zarr 轴和尺度约定；生态事件与出现记录可使用 Darwin Core 的 eventID、parentEventID、occurrenceID。源文件采用其他格式时保留原生输入与转换核验。
3. **生成关联和分组。** 导入显式样本键、父样本以及重复采集、派生和重复指纹等边，导出关系表和入组审计。运行下节匹配规则。需要估计统计参数的转换（词表、标准化、缺失填补、特征选择、批次校正、可学习配准等）留到划分之后。跨集合关联和未确认记录留待复核。
4. **划分、拟合与固定。** 先划分，由训练样本独立拟合每项转换后分别应用；交叉验证的每折重新拟合。测试标答由保管人独立保存。冻结训练/验证/测试清单、任务定义、输入特征权限、脚本提交、环境、种子和输出摘要。发现泄漏须废弃受影响结果，修复后另发版本并用预先留出的测试评估。
5. **输出与退出。** 输出数据说明、许可/用途决定记录、记录级追溯、对齐覆盖、分组及泄漏报告、隔离与未解析样本表。派生资产带源版本和生成活动，撤回时可由数据、索引、训练快照到发布版本追溯影响；源更新触发重新核验再生成，既有版本以可审计方式退役。 [P12-E01](https://scikit-learn.org/1.9/common_pitfalls.html#data-leakage) · [P12-E04](https://www.w3.org/TR/2013/REC-prov-o-20130430/#description-starting-point-terms) · [P12-E06](https://www.microsoft.com/en-us/research/publication/datasheets-for-datasets/)

建议交接键如下。每次运行另外保存 `run_id, code_sha, config_sha256, started_at, operator, intended_action, result, errors, counts, artifact_hashes`。

| 产物 | 关键字段及对接 |
| --- | --- |
| `inputs` | `asset_id, release_id, file_id, native_uri, file_sha256, bytes, evidence_ids, access_policy_id`。对接 Phase 07-A `dataset.distributions`、`version` 和 `access_policy_ids`，许可条件留在 access policy 及逐用途决定 |
| `observations` | `record_id, asset_id, release_id, file_id, scope_id, parent_id, native_sample_id, time, frame_id, measure_kind, label_kind, field_pointer`。五类常见状态为已测、未测、无法核验、不适用、冲突，按 Phase 07-A 适配，缺值另有检测下限和质量原因 |
| `alignment`、`splits` | 关联表保存 `left_id, right_id, scope_id, time_delta, transform_id, key_evidence_id, status`，划分表保存 `record_id, component_id, split, purpose, policy_version`。充当内部审计附件 |
| `lineage` 和证据 | `input_ids, output_ids, activity_id, software, run_id, evidence_ids` 映射 provenance 的 inputs/outputs。字段级证据对接 `evidence.target`、`state`、`basis`、`sources`；科学边对接 `relationship.epistemic_type`。资源级对外引用可用 DataCite `IsDerivedFrom` |
| 数据说明 | 粒度、用途、内容构成、覆盖、排除条件、权利与维护者。对接 `dataset.content`、`quality`、`uncertainty`、`ai_uses`；仅凭候选用途无法生成可训练声明 |

[Phase 07-A 研究与 Schema](../phase_07a/README.md) · [P12-E05](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/relatedidentifier/#b-relationtype)

## 3. 多模态、时序与划分

**对齐。** 在统一资产版本下优先使用原生 ID 明示的对应表。独立命名空间只有在官方映射或可验证的采样登记支持时才联结。检查样本粒度（株/叶/小区）、时区、时间精度、位置、坐标轴顺序、单位、变换方向、标签版本。已知一对多保留父子与作用范围，无法证明的一对一、跨尺度或跨时点配对标记冲突或待核。按采集时钟与研究任务预注册最大时间差和空间残差。实时预测的对齐只允许取可在查询时获得的输入。报告 `accepted/eligible`、`ambiguous/eligible`、`unmatched/eligible`、`excluded/total`，同时按模态组合、站点/批次与时间报告分母；未知分母标缺证。正式阈值由试点前批准，缺足够校准对照时保留缺证状态，单个数值无需适用于所有设备。

**分组。** 先列出需要隔离的单位，再将共享这些单位、父样本、重复观测、精确哈希或经确认近重复的记录连成分量。强制同分量同集合，分组键缺失则隔离。使用按组 70/15/15 作为设计起点，记录实际按组及记录数量，切分在类别/站点等稀有分层不足时报告。面向新站点时把站点完整留出，面向未来时使用时间截止和任务相关间隔，把跨边界分量隔离；两种泛化声明分开。可接受的最小有效独立组和置信区间由任务与 Phase 14 协议确定，组数不足时缩减任务或开展描述性验证。稳定且非泄漏的共享模板数据（例如只含单位转换定义）可以列明为允许共享的例外。

| 候选 | 对齐方案 | 目标划分 |
| --- | --- | --- |
| P08A-01 IoT4Lettuce | 冻结 20759414 的文件清单。核查株和小区的原生映射、RGB/点云/光谱与参照值的采集时刻。处理级营养成分保持处理级，株级测量保持株级。预览题录支持设计，键、标定和覆盖率待实测 | 全周期按株或独立处理单元分组；共享小区或采集建立相关性时提高分组层级。若所有对象来自同一设施，只能提出内部留组评估 |
| P08A-02 PRMI | 通过发布者文件表核对图像到标签和掩码关系。无掩码为缺标；增强图像与裁块继承原图，保存像素坐标和单位 | 已知原生站点与采样管时，按目标使用站点或站点×管分组；跨站评测只在独立站点和目标标签充足时报告 |
| P08A-03 NEON | 核查原生 plot、subplot、sampling date、测量定义与值域，记清监测事件、出现记录、覆盖度和缺测 | 对新站点采用站点留出。预测同站未来则按时段与空间分组，单独报告两种任务 |

[P12-E02](https://scikit-learn.org/1.9/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) · [P12-E03](https://doi.org/10.1111/ecog.02881) · [P12-E08](https://ngff.openmicroscopy.org/0.5/) · [P12-E09](https://dwc.tdwg.org/terms/)

## 4. 测试规范

检查先读取 Phase 11 的目的确定记录，验收逐条列输入、检测范围、分母、不适用理由、证据及失败样本的内部指针。检查认定为硬阻断时，下游动作保持阻断。经复核的误报以规则版本和证据留档。

| ID | 输入与施测 | 预期结果及应存证据 |
| --- | --- | --- |
| P12-T01 | 对受测用途输入有证据且适用条件已核实的 `allow`；另注未决、拒绝、条件未核实或仍待重新签核 | 仅前者可进入载荷加工。留用途 ID、决定版本、证据号 |
| P12-T02 | 扫描逐用途强制分组键、精确指纹及冻结关联边；故意把同一组或增强衍生放两边 | 组/指纹/派生跨集合均为 0。保留分量统计及重叠明细 |
| P12-T03 | 用局部抽样与可追溯近重复边做盲审，阈值先在训练/校准范围冻结。图像按预注册指纹方法复核裁剪和缩放等，文献按标准化文本片段查补 | 确认的跨集合近重复为 0，未解决候选单独报告，算法版本、阈值、召回抽查及未知覆盖均作为证据 |
| P12-T04 | 对每个拟合步骤验证 `fit_record_ids ⊆ training_ids`；对时间任务检查各输入可用时间、训练结束到测试起点的清洗空窗和标签可用时间 | 训练外拟合 0，时间穿越 0。保留运行日志和时间字段来源 |
| P12-T05 | 注入匹配键缺失、跨对象、超时间窗、坐标转换缺版本、重复一对一。另用已知对照和错配估计对齐准确度 | 错配为 0 才可出样本。阈值用于已知对照，报告接受、冲突、未匹配及排除率和复核依据 |
| P12-T06 | 检查标签生成时间、来源和评估语料相关性。对 RAG/Agent 用不可用证据、评测解答、未来文档和跨权限版本构成负对照 | 目标或其可推演副本不能位于模型输入。保留证据快照和答案库隔离审计，未知预训练覆盖加注 |
| P12-T07 | 以冻结输入、代码和配置重跑一份受控样本；核对记录数、原始文件摘要、单位或坐标变换校验及派生对应 | 确定性产出摘要一致；预声明数值容差的输出另记比较项。撤回模拟应标明受影响产物和后续操作 |
| P12-T08 | 分层统计类别、缺标、模态和时间/站点覆盖，核对独立组数、纳入及排除分母；评估一次独立外推 | 覆盖不足记 `insufficient`，失败时保留按任务退回依据。样本重复计数不计为覆盖 |

相似度搜索可能漏检，接触范围仅包含已知训练来源。测试集命中扫描针对泄漏排查，调参不得依据测试结果。外部基础模型训练清单拿不到时，记录污染风险与可独立验证的结论范围。 [P12-E10](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)

[合成夹具与可执行检查](phase12-fixtures.json) · [检查程序](run_phase12_checks.py) · [本轮运行结果](phase12-fixture-results.json)。实际运行覆盖 T01、T02、T04 和 T05 的基础字段及断言，使用手工构造的植物表型示意记录。真实载荷抓取、像素配准、近重复算法校准、正式加工、外部独立评测及训练按上游输入和授权另行执行。

## 5. 原始依据定位

| 证据 ID | 起草时查阅的版本及定位 | 可支持的范围 |
| --- | --- | --- |
| P12-E01 | scikit-learn 1.9.1 User Guide，§12.2 `Data leakage` [原文](https://scikit-learn.org/1.9/common_pitfalls.html#data-leakage) | 分割先于数据依赖处理、只拟合训练 |
| P12-E02 | scikit-learn 1.9.1 User Guide，§3.1.2.4 `Cross-validation iterators for grouped data` [原文](https://scikit-learn.org/1.9/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) | 观测分组、有界独立性与组交叉验证 |
| P12-E03 | Roberts 等，Ecography 40:913–929，2017，Introduction 和 Box 3 [作者论文](https://www.biom.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf) | 时空、层级等依赖下的区块验证及插值与外推 |
| P12-E04 | W3C Recommendation，2013-04-30，§3.1 Entity、Activity 与 Agent [原文](https://www.w3.org/TR/2013/REC-prov-o-20130430/#description-starting-point-terms) | 加工输入输出和活动责任 |
| P12-E05 | DataCite Schema 4.7，12.b RelationType [原文](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/relatedidentifier/#b-relationtype) | 资源级派生和版本关系 |
| P12-E06 | Gebru 等，ACM 64(12):86–92，2021，Datasheets for Datasets [论文](https://www.microsoft.com/en-us/research/publication/datasheets-for-datasets/) | 数据说明的组成、用途、发放与维护 |
| P12-E07 | Zenodo，IoT4Lettuce v1，`Description`、`Files`、`Rights` [发布记录](https://zenodo.org/records/20759414) | 模态和记录粒度、容器与发布者许可声明 |
| P12-E08 | OME-Zarr 0.5，§2.1、2.3、2.4、2.6 [规范](https://ngff.openmicroscopy.org/0.5/) | 轴、尺度与平移、多尺度图像和标签元数据。跨设备配准另需原生校准证据 |
| P12-E09 | TDWG Darwin Core，`eventID`、`parentEventID`、`occurrenceID` [术语表](https://dwc.tdwg.org/terms/) | 生态事件层级、出现记录和适用关系 |
| P12-E10 | NIST AI 600-1（2024），MS-2.9-002 与 MS-2.10-001 [原文](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=39) | 预训练来源、质量声明、权限和模型输出风险的记录 |

数值和测试门槛均为项目研究草案。详见 [证据记录](evidence-and-execution.md)。
