# 证据登记与引用

- 证据注册表保存稳定 ID、来源 URL、文件路径、获取时刻、SHA-256、字节数和支持范围。网络采集日志另记 HTTP、curl 返回码和内容判定。
- 引用格式为 `证据 ID / 源内定位 / 原始版本（如有）`。定位示例包括表号、XML DescriptorUI 与 TreeNumber、OWL IRI、文章 ID 和页面标题。未公布发行版的网页使用访问快照时间。
- 原始 HTML、PDF、XML、OWL、JSON 按字节保存。HTML 页面可能含脚本，以文本方式审阅。发布条款和再分发许可分别按官方说明判断。
- 服务商历史快照、官方书目记录、官方代码表、第三方线索承担不同证据作用。失败尝试的状态与原因保留在采集日志和资料清单中。
- 采集命令为 `python3 09_scripts/collectors/fetch.py --run RUN_ID`。完整材料与缺口见 [资料清单](../01_research/classification_standards/SOURCES.json)。

国标两份修改单是官方网页原图块重建的完整页面。登记中的 derived_from 会列出预览 HTML 和原始 WebP。图像 SHA-256 对应重建页，原始图块具有独立摘要。

## GitHub 存储及复核

[存储清单](storage_manifest.json)逐项登记公开仓库外置的第三方原始快照、复制件和部分用户资料。原证据注册表保持 ID、版本、来源及原始字节哈希。每项另有迁移时已核验的 Cloud 工作区位置及发布方定位。Cloud 留存位置依赖工作区访问，来源站重新获取的内容也可能变化，恢复时以登记 SHA-256 为准。

公开仓库内保存研究表、结构结果、源证据索引和派生审查结果。两张大型标准化 JSONL 表以 gzip 存储，解压内容保留逐字节校验。运行 `python3 09_scripts/validators/verify.py --repository` 可核验 Git 仓库的全部结构和可用原件，报告另列外置原件。完整原件复核先从获准访问的镜像恢复材料并校验字节，再运行普通验收。

## M1 补充证据

本轮原始来源定位、实际响应、哈希与失败回执见 [M1 补充注册表](m1/source_observations.json)。Phase 05 V0.2 继承来源见 [证据锚点](../01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02/evidence_anchors_v0.2.csv)。

## Phase 05 专业研究

新的原始资料定位、访问回执及证据支持边界见 [Phase 05 专业证据](phase_05_specialist/)。

## 自治治理与科学审查接收

[审查评论登记及公开原证复查](governance/) 保存 M1 控制基线、SCI-01/02 审查来源、Phase 08-A 试点元数据及已执行复查。

## G2 首批科学裁决

[首批公开证据](g2_batch1/) 保存逐项裁决直接复查的题录、摘要、官网和规范回执。


## 并行专项首批

[医学药学回执](../01_research/phase_05/specialist_batch2/evidence_receipts.json) · [资产和试点回执](../11_validation/asset_review_batch2/source_receipts.json) · [人用与兽用范围的 FDA 回执](g2_batch2/pharmacology_sources.json)

## 并行专项续批

[医学药学原证和段落定位](../01_research/phase_05/specialist_batch3/evidence_receipts.json) · [WorldCover 官方元数据与响应头](../11_validation/asset_pilot_precheck/live_receipts.json) · [组织与细胞动态原证](g2_batch3/tissue_sources.json)

## 交付路线复核

[国家标准与 OECD 原证复核](../11_validation/audit_reports/authority_acceptance_next/verification.json) · [WorldCover 官方参照与四腔心脏版本回执](../11_validation/asset_pilot_precheck_next/source_receipts.json) · [Phase 05 第四批原证](../01_research/phase_05/specialist_batch4/evidence_receipts.json) · [Phase 04 继承范围和补充方法来源](../11_validation/audit_reports/phase04_recovery_next/evidence.json)

[S09 与映射 197 原证](../02_taxonomy/science_review/g2_batch4/source_receipts.json)保存组织评价与患者结局的来源及定位。

## 自动接续启动批次

[基金委与中图法原证](../11_validation/audit_reports/authority_acceptance_next2/verification.json) · [生物医学知识组织原证](../11_validation/audit_reports/kos_acceptance/verification.json) · [通用属性复验](../11_validation/audit_reports/metadata_acceptance_next/recheck_receipt.json) · [第五批医学候选原证](../01_research/phase_05/specialist_batch5/evidence_receipts.json)

[S16 与映射原证](../02_taxonomy/science_review/g2_batch5/source_receipts.json) · [Phase 04 标准覆盖原证](../11_validation/audit_reports/phase04_acceptance_next/scope_gap_matrix.json)

[Elsevier 官方 ASJC 数字表、Clarivate 与 OpenAlex 复检](../11_validation/audit_reports/indexing_classification_next/verification.json) · [ASJC 采集日志](../12_logs/codex_execution/acquisition/phase01-scopus-table-20261211.json) · [试点替代参照](../11_validation/asset_reference_fallback/README.md)

## 首次自治接续

[科学范围原证](../11_validation/audit_reports/discipline_scope_next/verification.json) · [机构设置原证](../11_validation/audit_reports/institutional_classification_next/verification.json) · [文献关联测试与原证](../11_validation/audit_reports/metadata_relations_next/README.md) · [Agent 评测版本与位置](../11_validation/audit_reports/phase04_agent_methods_next/evaluation_records.json) · [第六批临床原证](../01_research/phase_05/specialist_batch6/evidence_receipts.json) · [One Health 原证与资产身份](../02_taxonomy/science_review/g2_batch6/source_receipts.json)

[14 套权威体系及机构案例综合比较](../11_validation/audit_reports/classification_comparison_next/comparison.json) · [39 份留存原件核验](../11_validation/audit_reports/classification_comparison_next/verification.json)

[六条设计原则及反例](../11_validation/audit_reports/classification_principles_next/principles.json) · [复跑回执](../11_validation/audit_reports/classification_principles_next/verification.json)

## G2 关键路径续批

[森林经营和生态边界](../02_taxonomy/science_review/g2_batch7/source_receipts.json) · [两项资产身份原证](../11_validation/audit_reports/g2_asset_identity_next/source_receipts.json) · [临床候选发布原证](../11_validation/audit_reports/g2_type_intake_batch7/source_receipts.json) · [第七批临床范围原证](../01_research/phase_05/specialist_batch7/evidence_receipts.json)

[国标两支原图对照](../11_validation/audit_reports/authority_coverage_next/README.md) · [科学知识图谱与推理原证](../11_validation/audit_reports/phase04_knowledge_methods_next/knowledge_evidence.json) · [实体与活动原证](../11_validation/audit_reports/metadata_entity_relations_next/source_receipts.json)

[五项科学评测版本与定位](../11_validation/audit_reports/phase04_benchmark_next/benchmark_evidence.json) · [实体与活动修订复验](../11_validation/audit_reports/metadata_entity_relations_next/verification_revision.json)

## 候选范围与质量属性续批

[研究范围补丁](../02_taxonomy/science_review/candidate_scope_batch8/overlay.json) · [HEST 与 TreeOfLife-10M 发布原证](../11_validation/audit_reports/g2_asset_identity_batch8/source_receipts.json) · [质量属性官方来源](../11_validation/audit_reports/quality_attribute_design_next/source_receipts.json) · [运行级绑定来源](../11_validation/audit_reports/run_bindings_next/source_receipts.json) · [临床图文模型原证](../11_validation/audit_reports/phase04_model_cards_next/model_evidence.json)

[S06 生命周期和器官疾病原证](../02_taxonomy/science_review/g2_batch8/source_receipts.json) · [Phase 05 第八批范围原证](../01_research/phase_05/specialist_batch8/evidence_receipts.json) · [第九批范围原证](../01_research/phase_05/specialist_batch9/evidence_receipts.json)

## 科学仿真与数据适用性属性

[科学过程仿真原证](../11_validation/audit_reports/phase04_scientific_simulation_next/simulation_evidence.json) · [训练适用性标准和原证](../11_validation/audit_reports/ai_training_attribute_design_next/source_receipts.json) · [访问与许可属性原证](../11_validation/audit_reports/access_policy_design_next/source_receipts.json)

[综合病历与组件来源](../02_taxonomy/science_review/g2_batch9/source_receipts.json) · [GEDI 与 SPRINT 发布证据](../11_validation/audit_reports/g2_asset_identity_batch9/source_receipts.json) · [第十批生态候选原证](../01_research/phase_05/specialist_batch10/evidence_receipts.json) · [第十一批临床候选原证](../01_research/phase_05/specialist_batch11/evidence_receipts.json) · [运行级数据绑定集成复验](../11_validation/audit_reports/run_bindings_integration_next/verification.json)

## 实体标识与文件质量

[临床与生态多模态原证](../11_validation/audit_reports/phase04_multimodal_next/multimodal_evidence.json) · [权威科学实体标识](../11_validation/audit_reports/scientific_identity_design_next/identity_sources.json) · [机器字典与 Schema 复验](../11_validation/audit_reports/machine_dictionary_release_next/verification.json) · [文件完整性原始规范](../11_validation/audit_reports/file_integrity_design_next/source_receipts.json)

[S05 诊断与队列原证](../02_taxonomy/science_review/g2_batch10/source_receipts.json) · [RAM 与 TRY 发布证据](../11_validation/audit_reports/g2_asset_identity_batch10/source_receipts.json) · [第十二批农业候选原证](../01_research/phase_05/specialist_batch12/evidence_receipts.json) · [第十三批临床候选原证](../01_research/phase_05/specialist_batch13/evidence_receipts.json)

## 质量机制与候选映射复核

[缺失异常重复原证](../11_validation/audit_reports/record_quality_design_next/source_receipts.json) · [版本及增量原证](../11_validation/audit_reports/release_delta_design_next/source_receipts.json) · [撤回及更正原证](../11_validation/audit_reports/withdrawal_correction_design_next/source_receipts.json) · [模型与需求映射原证](../11_validation/audit_reports/phase04_mapping_next/mapping_matrix.json) · [S04 跨动物比较原证](../02_taxonomy/science_review/g2_batch11/source_receipts.json) · [GeoLifeCLEF 与 USDA SR Legacy 发布证据](../11_validation/audit_reports/g2_asset_identity_batch11/source_receipts.json)

[第十四批农业候选原证](../01_research/phase_05/specialist_batch14/evidence_receipts.json) · [第十五批宏生态候选原证](../01_research/phase_05/specialist_batch15/evidence_receipts.json)

## 真实性、参照证据与综合分类

[来源可信度规范及案例](../11_validation/audit_reports/source_authenticity_next/source_receipts.json) · [实测、估计和预测证据](../11_validation/audit_reports/measurement_evidence_next/source_receipts.json) · [质量报告依据](../11_validation/audit_reports/quality_reporting_next/source_receipts.json) · [传统规范覆盖补证](../11_validation/audit_reports/phase04_coverage_gap_next/coverage_checks.json) · [S13 知识表示与相关范围](../02_taxonomy/science_review/g2_batch12/source_receipts.json) · [FAOSTAT 与 EltonTraits 发布证据](../11_validation/audit_reports/g2_asset_identity_batch12/source_receipts.json)

[第十六批农业候选原证](../01_research/phase_05/specialist_batch16/evidence_receipts.json) · [第十七批形态分类候选原证](../01_research/phase_05/specialist_batch17/evidence_receipts.json)

## 批次偏差、合规与四腔队列发行

[批次及系统偏差研究原证](../11_validation/audit_reports/batch_bias_research_next/source_receipts.json) · [训练和再分发法律原典](../11_validation/audit_reports/training_rights_research_next/rights_evidence.json) · [开放与受控访问官方来源](../11_validation/audit_reports/access_governance_design_next/source_receipts.json) · [合规检查表原证](../11_validation/audit_reports/compliance_checklist_next/source_receipts.json)

[S10 整胚与器官图谱来源](../02_taxonomy/science_review/g2_batch13/source_receipts.json) · [四腔心脏原数据和软件 DOI 回执](../11_validation/audit_reports/g2_asset_identity_batch13/source_receipts.json) · [第十八批科研方法候选](../01_research/phase_05/specialist_batch18/evidence_receipts.json) · [第十九批辅助类研判](../01_research/phase_05/specialist_batch19/evidence_receipts.json)

## 专业质量、法律原典及物候边界

[质量评价方法原证](../11_validation/audit_reports/quality_methods_research_next/source_receipts.json) · [专业指标规范与产品原证](../11_validation/audit_reports/specialty_quality_metrics_next/source_receipts.json) · [临床隐私法规原典及版本](../11_validation/audit_reports/clinical_privacy_law_next/law_evidence.json) · [泄漏与污染原证](../11_validation/audit_reports/ai_leakage_research_next/source_receipts.json)

[物候与器官发育来源](../02_taxonomy/science_review/g2_batch14/source_receipts.json) · [GBIF 与 Retraction Watch 发布证据](../11_validation/audit_reports/g2_asset_identity_batch14/source_receipts.json) · [第二十批科研方法候选](../01_research/phase_05/specialist_batch20/evidence_receipts.json) · [第二十一批食品领域研判](../01_research/phase_05/specialist_batch21/evidence_receipts.json)

## 样本类型复判、标签与分区

[组成实测与健康证据关系的来源](../11_validation/audit_reports/g2_type_intake_next/source_receipts.json) · [标签质量原证](../11_validation/audit_reports/supervised_label_quality_next/source_receipts.json) · [多模态配对原证](../11_validation/audit_reports/multimodal_alignment_next/alignment_evidence.json) · [划分原则原证](../11_validation/audit_reports/split_design_next/source_receipts.json)

[S15 作物状态与农业统计原证](../02_taxonomy/science_review/g2_batch15/source_receipts.json) · [AnimalTraits 和 FRA 发布证据](../11_validation/audit_reports/g2_asset_identity_batch15/source_receipts.json) · [第二十二批科研方法候选](../01_research/phase_05/specialist_batch22/evidence_receipts.json) · [第二十三批食品领域候选](../01_research/phase_05/specialist_batch23/evidence_receipts.json)

## 加工及证据溯源、候选重叠复核

[加工溯源规范](../11_validation/audit_reports/processing_lineage_next/source_receipts.json) · [加工流程原证](../11_validation/audit_reports/ai_ready_workflow_next/source_receipts.json) · [知识图谱及检索组织原证](../11_validation/audit_reports/scientific_retrieval_organization_next/retrieval_organization.json) · [候选数据类型重叠原证](../11_validation/audit_reports/g2_type_overlap_next/source_receipts.json)

[S03 候选与研究原证](../02_taxonomy/science_review/g2_batch16/source_receipts.json) · [HRS-HCAP 和城市树木发布证据](../11_validation/audit_reports/g2_asset_identity_batch16/source_receipts.json) · [第二十四批科研方法候选](../01_research/phase_05/specialist_batch24/evidence_receipts.json) · [第二十五批领域复核](../01_research/phase_05/specialist_batch25/evidence_receipts.json)

## 时序、数据任务匹配与版本更正

[代表领域数据要求原证](../11_validation/audit_reports/domain_ai_ready_requirements_next/source_receipts.json) · [时间、仿真及阶段转移证据](../11_validation/audit_reports/dynamic_data_research_next/source_receipts.json) · [模型需求匹配的官方元数据与原证](../11_validation/audit_reports/ai_task_resource_matching_next/matching_cases.json) · [第 224 条真实边界案例](../02_taxonomy/science_review/g2_batch17/source_receipts.json) · [HRS-HCAP 早期版本与更正](../11_validation/audit_reports/g2_asset_identity_batch17/source_receipts.json)

[第二十六批科研方法原证](../01_research/phase_05/specialist_batch26/evidence_receipts.json) · [第二十七批自然观察和统计](../01_research/phase_05/specialist_batch27/evidence_receipts.json)

## 基础语料、生成数据与独立资产边界

[基础模型语料组织原证](../11_validation/audit_reports/foundation_corpus_organization_next/source_receipts.json) · [天气生成、情景与引证评估原证](../11_validation/audit_reports/generative_science_data_next/generation_data_evidence.json) · [科研 Agent 只读记录原证](../11_validation/audit_reports/scientific_agent_data_next/source_receipts.json) · [既有案例的证据缺口](../11_validation/audit_reports/ai_ready_gap_register_next/registered_gaps.json)

[第 225 条文献语料边界](../02_taxonomy/science_review/g2_batch18/source_receipts.json) · [OpenBiodiv 与 KnowWhereGraph 发行证据](../11_validation/audit_reports/g2_asset_identity_batch18/source_receipts.json) · [第二十八批科研方法](../01_research/phase_05/specialist_batch28/evidence_receipts.json) · [第二十九批专业范围](../01_research/phase_05/specialist_batch29/evidence_receipts.json)

## 科学数据基础设施和知识关系

[国内外基础设施原证](../01_research/infrastructure_cases/phase13_case_study/source_receipts.json) · [科研人员检索行为与原证](../11_validation/audit_reports/researcher_data_discovery_next/discovery_workflow.json) · [AI 研发工作流原证](../11_validation/audit_reports/ai_developer_data_workflow_next/source_receipts.json) · [科学关系的七项规范](../11_validation/audit_reports/scientific_entity_relationship_next/source_receipts.json) · [跨模态关联机制原证](../11_validation/audit_reports/cross_domain_modal_linkage_next/relation_design.json)

[第 226 条综合知识的版本与边界](../02_taxonomy/science_review/g2_batch19/source_receipts.json) · [三条辅助映射待证账](../02_taxonomy/science_review/auxiliary_mapping_review_next/gap_ledger.json) · [S2ORC 和 BioASQ 发行证据](../11_validation/audit_reports/g2_asset_identity_batch19/source_receipts.json) · [第三十批食品与方法](../01_research/phase_05/specialist_batch30/evidence_receipts.json) · [第三十一批人体观察与计量](../01_research/phase_05/specialist_batch31/evidence_receipts.json)

## 目录、资产管理及 R01 候选重审

[统一目录六项规范](../11_validation/audit_reports/unified_data_catalog_next/source_receipts.json) · [资产治理来源](../11_validation/audit_reports/scientific_asset_management_next/source_receipts.json) · [科研 Agent 只读机制规范](../11_validation/audit_reports/scientific_agent_access_next/read_only_access_design.json) · [目录 API 契约原证](../11_validation/audit_reports/catalog_query_contract_next/source_receipts.json)

[R01 历史原证与候选边界](../02_taxonomy/science_review/g2_batch20/evidence_index.json) · [IPBES 精确版本与分发回执](../11_validation/audit_reports/g2_asset_identity_batch20/source_receipts.json) · [第三十二批包装与筛查](../01_research/phase_05/specialist_batch32/evidence_receipts.json) · [第三十三批自然动物与营养观察](../01_research/phase_05/specialist_batch33/evidence_receipts.json)

## 目录原型与景观生态边界

[目录原型的合成快照](../10_prototype/dataset_catalog/catalog.fixture.json) · [独立浏览器功能实测](../11_validation/audit_reports/dataset_catalog_prototype_next/verification.json) · [景观与空间生态学的官方原证](../02_taxonomy/science_review/g2_batch21/source_receipts.json) · [第三十四批误差和队列范围](../01_research/phase_05/specialist_batch34/evidence_receipts.json) · [第三十五批动物营养观察范围](../01_research/phase_05/specialist_batch35/evidence_receipts.json)

## 拓扑、字段语义和报告结构

[三份分类快照拓扑](../11_validation/audit_reports/taxonomy_topology_audit_next/verification.json) · [字段与单位规范证据](../11_validation/audit_reports/field_schema_audit_next/source_receipts.json) · [事实与推断抽查](../11_validation/audit_reports/fact_inference_review_next/fact_audit.json) · [修复任务原证绑定](../11_validation/audit_reports/repair_intake_next/verification.json) · [报告大纲与需求落点](../13_deliverables/report/REPORT_OUTLINE.md)

[第 99 条保护范围原证](../02_taxonomy/science_review/g2_batch22/source_receipts.json) · [FLII 和森林栅格发行回执](../11_validation/audit_reports/g2_asset_identity_batch21/source_receipts.json) · [第三十六批计量与知识图谱](../01_research/phase_05/specialist_batch36/evidence_receipts.json) · [第三十七批自然植物观测](../01_research/phase_05/specialist_batch37/evidence_receipts.json)

## 精确数量校验、发行标识和设计决策

[单位修复的独立黑盒记录](../11_validation/audit_reports/quantity_semantic_recheck_next/verification.json) · [发行和原始链接抽查](../11_validation/audit_reports/dataset_identity_review_next/source_receipts.json) · [内部关键设计决定](../13_deliverables/report/design_decisions/index.json)

[第 91 条自然动物调查原证](../02_taxonomy/science_review/g2_batch23/source_receipts.json) · [第三十八批普通物性与食品观察](../01_research/phase_05/specialist_batch38/evidence_receipts.json) · [第三十九批自然植物视野和野外表型](../01_research/phase_05/specialist_batch39/evidence_receipts.json)

## 过程证据、字段论证与用途权利

[Codex 固定执行日志及工具索引](../12_logs/process_review/codex_operations/verification.json) · [GPT 研究与原证线索](../12_logs/process_review/gpt_and_leads/verification.json) · [校验与纠错复跑](../12_logs/process_review/quality_and_corrections/replay_receipt.json) · [字段证据抽查](../11_validation/audit_reports/field_claim_review_next/verification.json) · [同版分发权利原证](../11_validation/audit_reports/rights_scope_independent_next/source_receipts.json)

[第 90 条群落与互作原证](../02_taxonomy/science_review/g2_batch24/source_receipts.json) · [第四十批水文与同叶自然观测](../01_research/phase_05/specialist_batch40/evidence_receipts.json) · [第四十一批正常观察与表皮计数](../01_research/phase_05/specialist_batch41/evidence_receipts.json)

## 候选定义、人机职责及交付对应

[698 条定义结构审查及抽样原证](../11_validation/audit_reports/dreq_definition_completeness_next/verification.json) · [分类设计与结构提取过程](../12_logs/process_review/taxonomy_and_extraction/replay_receipt.json) · [人机职责及历史授权](../12_logs/process_review/human_ai_responsibility/verification.json) · [三项招聘要求及证据映射](../13_deliverables/report/requirements_traceability/README.md)

[第 96 条生物与环境关系原证](../02_taxonomy/science_review/g2_batch25/source_receipts.json) · [BioTIME 和 DoPI 精确发行](../11_validation/audit_reports/g2_asset_identity_batch22/source_receipts.json) · [第四十二批拒计证据](../01_research/phase_05/specialist_batch42/evidence_receipts.json) · [第四十三批器官图谱及重复观察](../01_research/phase_05/specialist_batch43/evidence_receipts.json)

## 自然恢复、专业观察与交付证据

[本轮证据索引及回执哈希](governance/autonomous_batch21.json) · [第 100 条生态恢复原证](../02_taxonomy/science_review/g2_batch26/source_receipts.json) · [第四十四批自然观察与化石范围](../01_research/phase_05/specialist_batch44/evidence_receipts.json) · [第四十五批自然成熟与组织状态](../01_research/phase_05/specialist_batch45/evidence_receipts.json)

[交互入口浏览器实测](../13_deliverables/interactive/verification.json) · [交付文件打开性](../11_validation/audit_reports/release_openability_next/verification.json) · [七项离线命令执行](../13_deliverables/machine_readable/acquisition_guidance/offline_execution.json) · [同输入质量对照](../12_logs/process_review/impact_and_summary/replay_receipt.json) · [面试追问原证](../13_deliverables/interview/verification.json)

## 种群趋势、资料索引与引用修订

[本轮证据索引及回执哈希](governance/autonomous_batch22.json) · [第 89 条种群动态原证](../02_taxonomy/science_review/g2_batch27/source_receipts.json) · [Salish 与 OISST 独立发行原证](../11_validation/audit_reports/g2_asset_identity_batch23/source_receipts.json) · [第 46 批范围原证](../01_research/phase_05/specialist_batch46/evidence_receipts.json) · [第 47 批范围原证](../01_research/phase_05/specialist_batch47/evidence_receipts.json)

[参考资料、原件和日志索引](../13_deliverables/report/evidence_and_logs/index.json) · [内部报告一致性基线](../11_validation/audit_reports/report_consistency_next/verification.json) · [三类引用修订复核](../11_validation/audit_reports/report_consistency_next/correction_recheck.json) · [AI 科研发展原证与范围](../11_validation/audit_reports/phase04_development_next/evidence.json)

## 物种清查、虚拟器官方法与模拟质询

[本轮证据索引及回执哈希](governance/autonomous_batch23.json) · [第 84 条清查与性状参考原证](../02_taxonomy/science_review/g2_batch28/source_receipts.json) · [UKBMS 分发与版本原证](../11_validation/audit_reports/g2_asset_identity_batch24/source_receipts.json) · [第 48 批范围原证](../01_research/phase_05/specialist_batch48/evidence_receipts.json) · [第 49 批范围原证](../01_research/phase_05/specialist_batch49/evidence_receipts.json)

[虚拟器官模型研究原证](../11_validation/audit_reports/phase04_virtual_organs_next/evidence.json) · [模拟质询独立意见](../13_deliverables/interview/mock_panel/reviewer.json) · [模拟质询复验](../13_deliverables/interview/mock_panel/verification.json)

## 科学关卡复评、古生态发行和机器交付预检

[本轮证据索引及回执哈希](governance/autonomous_batch24.json) · [G2 及后续关卡复评](../11_validation/audit_reports/governance/g2_readiness_next/verification.json) · [第 85 条古生物范围原证](../02_taxonomy/science_review/g2_batch29/source_receipts.json) · [WCVP 与 GWDD 精确发行](../11_validation/audit_reports/g2_asset_identity_batch25/source_receipts.json)

[第 50 批范围原证](../01_research/phase_05/specialist_batch50/evidence_receipts.json) · [第 51 批范围原证](../01_research/phase_05/specialist_batch51/evidence_receipts.json) · [科研文献证据核审](../11_validation/audit_reports/phase04_agent_evidence_next/evidence.json) · [机器可读成果预检](../13_deliverables/machine_readable/research_package_preflight/verification.json)

## 相邻生态范围、独立发行与同级标准

[本轮证据索引及回执哈希](governance/autonomous_batch25.json) · [第 82、83 条边界原证](../02_taxonomy/science_review/g2_batch30/source_receipts.json) · [生态交付联合复核](../02_taxonomy/science_review/ecology_release_boundaries_next/verification.json) · [古生态组件与合集](../11_validation/audit_reports/g2_asset_identity_batch26/source_receipts.json)

[第 52 批范围原证](../01_research/phase_05/specialist_batch52/evidence_receipts.json) · [第 53 批范围原证](../01_research/phase_05/specialist_batch53/evidence_receipts.json) · [同级依据复查](../11_validation/audit_reports/sibling_criteria_next/verification.json) · [模型数据角色复查](../11_validation/audit_reports/phase04_model_data_role_next/replay_receipt.json)

## 观测单位、证据缺口和祖先范围

[本轮证据索引及回执哈希](governance/autonomous_batch26.json) · [第 95 条水生生态原证](../02_taxonomy/science_review/g2_batch31/source_receipts.json) · [第 27 批形态档案发行证据](../11_validation/audit_reports/g2_asset_identity_batch27/source_receipts.json) · [第 54 批范围原证](../01_research/phase_05/specialist_batch54/evidence_receipts.json) · [第 55 批范围原证](../01_research/phase_05/specialist_batch55/evidence_receipts.json)

[候选类型重叠复核](../11_validation/audit_reports/g2_type_observation_overlap_next/verification.json) · [负结果和推断边界](../11_validation/audit_reports/phase05_negative_evidence_next/README.md) · [父子包含关系复核](../11_validation/audit_reports/parent_child_scope_next/README.md)

## 分类体系出版证据、名称沿革和编码前置研究

[本轮证据索引及回执哈希](governance/autonomous_batch27.json) · [权威来源原证和访问回执](../11_validation/audit_reports/authority_source_acceptance_next/source_observations.json) · [别名与历史词形核对](../11_validation/audit_reports/taxonomy_alias_acceptance_next/verification.json) · [编码文档及定位](../11_validation/audit_reports/classification_notation_research_next/source_receipts.json) · [编码原文复跑](../11_validation/audit_reports/classification_notation_research_next/source_replay.json)

[第 101 条生态范围原证](../02_taxonomy/science_review/g2_batch32/source_receipts.json) · [第 28 批精确发行原证](../11_validation/audit_reports/g2_asset_identity_batch28/source_receipts.json) · [第 56 批范围原证](../01_research/phase_05/specialist_batch56/evidence_receipts.json) · [第 57 批范围原证](../01_research/phase_05/specialist_batch57/evidence_receipts.json)

## 历史词形、术语证据与派生结果边界

[本轮证据索引及回执哈希](governance/autonomous_batch28.json) · [历史词形索引](../02_taxonomy/science_review/historical_name_index_next/verification.json) · [术语证据复核](../11_validation/audit_reports/term_relation_evidence_next/README.md) · [模拟与预测输出](../11_validation/audit_reports/phase05_predicted_role_next/verification.json)

[第 97 条声光观测原证](../02_taxonomy/science_review/g2_batch33/source_receipts.json) · [第 29 批物理环境发行](../11_validation/audit_reports/g2_asset_identity_batch29/source_receipts.json) · [第 58 批范围原证](../01_research/phase_05/specialist_batch58/evidence_receipts.json) · [第 59 批范围原证](../01_research/phase_05/specialist_batch59/evidence_receipts.json)

## 文献与数据发行关系、配对和检索预检

[本轮证据索引及回执哈希](governance/autonomous_batch29.json) · [文献和发行关系复核](../11_validation/audit_reports/phase05_evidence_roles_next/verification.json) · [配对数据范围](../11_validation/audit_reports/phase05_pairing_scope_next/README.md) · [科研检索预检](../11_validation/audit_reports/research_search_preflight_next/README.md)

[第 62 条个体运动原证](../02_taxonomy/science_review/g2_batch34/source_receipts.json) · [第 30 批发行与权利原证](../11_validation/audit_reports/g2_asset_identity_batch30/source_receipts.json) · [第 60 批范围原证](../01_research/phase_05/specialist_batch60/evidence_receipts.json) · [第 61 批范围原证](../01_research/phase_05/specialist_batch61/evidence_receipts.json)

## 专业方向、供给证据与训练筛选

[本轮证据索引及回执哈希](governance/autonomous_batch30.json) · [专业方向官方原证](../11_validation/audit_reports/traditional_emerging_coverage_next/source_receipts.json) · [供给缺口](../11_validation/audit_reports/phase05_supply_gap_next/evidence.json) · [训练筛选预检](../11_validation/audit_reports/training_selection_preflight_next/verification.json)

[第 136 条医疗服务原证](../02_taxonomy/science_review/g2_batch35/source_receipts.json) · [第 31 批组件和许可原证](../11_validation/audit_reports/g2_asset_identity_batch31/source_receipts.json) · [第 62 批范围原证](../01_research/phase_05/specialist_batch62/evidence_receipts.json) · [第 63 批范围原证](../01_research/phase_05/specialist_batch63/evidence_receipts.json)

## 映射条件联合回放、实验测量和知识关联

[本轮证据索引及回执哈希](governance/autonomous_batch31.json) · [映射联合回执](../02_taxonomy/science_review/mapping_scope_preview_next/verification.json) · [测量范围复跑](../11_validation/audit_reports/phase05_measurement_scope_next/verification.json) · [知识关联预检](../11_validation/audit_reports/knowledge_linkage_preflight_next/verification.json)

[第 151 条疾病统计原证](../02_taxonomy/science_review/g2_batch36/source_receipts.json) · [第 32 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch32/source_receipts.json) · [第 64 批范围原证](../01_research/phase_05/specialist_batch64/evidence_receipts.json) · [第 65 批范围原证](../01_research/phase_05/specialist_batch65/evidence_receipts.json)

## 候选类型、自然变化及科学节点质询

[本轮证据索引及回执哈希](governance/autonomous_batch32.json) · [类型复判原证](../11_validation/audit_reports/phase05_scope_adjudication_next/source_receipts.json) · [自然变化范围](../11_validation/audit_reports/phase05_natural_response_next/verification.json) · [节点独立质询](../11_validation/audit_reports/node_science_preflight_next/verification.json)

[第 121 条原证](../02_taxonomy/science_review/g2_batch37/source_receipts.json) · [第 33 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch33/source_receipts.json) · [第 66 批范围原证](../01_research/phase_05/specialist_batch66/evidence_receipts.json) · [第 67 批范围原证](../01_research/phase_05/specialist_batch67/evidence_receipts.json)

## 并行复验、候选设计与专业元数据

[本轮证据索引及回执哈希](governance/autonomous_batch33.json) · [实际计时原始记录](../12_logs/process_review/parallel_replay_measurement/timing_record.json) · [依赖保护回归](../12_logs/process_review/parallel_replay_measurement/replay_guard_regression.json) · [设计验证预检](../11_validation/audit_reports/phase05_design_validation_scope_next/verification.json) · [专业标准预检](../11_validation/audit_reports/professional_metadata_standards_next/verification.json)

[第 62 条直接群体动作原证](../02_taxonomy/science_review/g2_batch38/source_receipts.json) · [第 34 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch34/source_receipts.json) · [第 68 批范围原证](../01_research/phase_05/specialist_batch68/evidence_receipts.json) · [第 69 批范围原证](../01_research/phase_05/specialist_batch69/evidence_receipts.json)

## 双轨联动范围、AI 需求与专业属性

[本轮证据索引及回执哈希](governance/autonomous_batch34.json) · [联动范围回执](../02_taxonomy/science_review/linked_scope_reconciliation_next/verification.json) · [WHO 地址及标识](../02_taxonomy/science_review/linked_scope_reconciliation_next/who_receipts.json) · [AI 需求缺口](../11_validation/audit_reports/phase04_gap_evidence_next/verification.json) · [专业属性候选](../11_validation/audit_reports/professional_metadata_profiles_next/verification.json)

[第 95 条交换及过程原证](../02_taxonomy/science_review/g2_batch39/source_receipts.json) · [第 35 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch35/source_receipts.json) · [第 70 批范围原证](../01_research/phase_05/specialist_batch70/evidence_receipts.json) · [第 71 批范围原证](../01_research/phase_05/specialist_batch71/evidence_receipts.json)

## 一级字段候选、模型说明和统计发行

[本轮证据索引及回执哈希](governance/autonomous_batch35.json) · [一级字段候选预览](../02_taxonomy/science_review/first_level_scope_projection_next/verification.json) · [医学边界原证](../02_taxonomy/science_review/health_top_level_boundaries_next/source_receipts.json) · [生态范围复核](../11_validation/audit_reports/ecology_top_level_boundaries_next/verification.json) · [模型公开证据](../11_validation/audit_reports/phase04_model_transparency_next/verification.json)

[生理与行为原证](../02_taxonomy/science_review/g2_batch40/source_receipts.json) · [第 36 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch36/source_receipts.json) · [第 72 批范围原证](../01_research/phase_05/specialist_batch72/evidence_receipts.json) · [第 73 批范围原证](../01_research/phase_05/specialist_batch73/evidence_receipts.json)

## 一级候选扩充、模型输入输出与统计分发

[本轮证据索引及回执哈希](governance/autonomous_batch36.json) · [一级范围回放](../02_taxonomy/science_review/first_level_scope_extension_next/verification.json) · [辅助及比较范围原证](../02_taxonomy/science_review/composite_and_organism_boundaries_next/source_receipts.json) · [方法学边界](../11_validation/audit_reports/methods_top_level_boundaries_next/verification.json) · [模型输入输出](../11_validation/audit_reports/phase04_model_io_audit_next/verification.json)

[生产范围原证](../02_taxonomy/science_review/g2_batch41/source_receipts.json) · [第 37 批发行原证](../11_validation/audit_reports/g2_asset_identity_batch37/source_receipts.json) · [第 74 批范围原证](../01_research/phase_05/specialist_batch74/evidence_receipts.json) · [第 75 批范围原证](../01_research/phase_05/specialist_batch75/evidence_receipts.json)

## 一级范围续审、模型关系与档案版本

[本轮证据索引及回执哈希](governance/autonomous_batch37.json) · [一级范围回放](../02_taxonomy/science_review/first_level_scope_third_review_next/verification.json) · [分子与药学原证](../02_taxonomy/science_review/molecular_and_therapeutic_boundaries_next/source_receipts.json) · [食品范围](../11_validation/audit_reports/food_top_level_boundaries_next/verification.json) · [模型问题连接](../11_validation/audit_reports/phase04_model_problem_links_next/verification.json)

[发育与组织原证](../02_taxonomy/science_review/g2_batch42/source_receipts.json) · [第 38 批档案原证](../11_validation/audit_reports/g2_asset_identity_batch38/source_receipts.json) · [第 76 批范围原证](../01_research/phase_05/specialist_batch76/evidence_receipts.json) · [第 77 批范围原证](../01_research/phase_05/specialist_batch77/evidence_receipts.json)

## 一级边界、模型字段与档案版本

[本轮证据索引及回执哈希](governance/autonomous_batch38.json) · [一级范围回放](../02_taxonomy/science_review/first_level_scope_fourth_review_next/verification.json) · [自然免疫和群落原证](../02_taxonomy/science_review/immunity_and_microecology_boundaries_next/source_receipts.json) · [自然家系](../11_validation/audit_reports/heredity_top_level_boundaries_next/verification.json) · [模型字段](../11_validation/audit_reports/phase04_safe_role_crosswalk_next/verification.json)

[工程排除边界原证](../02_taxonomy/science_review/g2_batch43/source_receipts.json) · [第 39 批档案原证](../11_validation/audit_reports/g2_asset_identity_batch39/source_receipts.json) · [第 78 批范围原证](../01_research/phase_05/specialist_batch78/evidence_receipts.json) · [第 79 批范围原证](../01_research/phase_05/specialist_batch79/evidence_receipts.json)

## 二级映射、同级科学范围及宏观验证

[本轮证据索引](governance/autonomous_batch39.json) · [景观映射原证](../02_taxonomy/science_review/g2_batch44/source_receipts.json) · [跨疾病映射原证](../02_taxonomy/science_review/cross_disease_marker_boundary_next/source_receipts.json) · [食品同级原证](../11_validation/audit_reports/sibling_scope_axes_next/official_source_receipts.json) · [宏观模型回执](../11_validation/audit_reports/phase04_macro_validation_next/verification.json) · [水体版本原证](../11_validation/audit_reports/g2_asset_identity_batch40/source_receipts.json)

[第 80 批范围原证](../01_research/phase_05/specialist_batch80/evidence_receipts.json) · [第 81 批范围原证](../01_research/phase_05/specialist_batch81/evidence_receipts.json) · [全部专业范围复算](../11_validation/audit_reports/g2_scope_coverage_batch81.json)

## 原始争议追踪、专业分类参照及文献评估

[本轮证据索引](governance/autonomous_batch40.json) · [争议追踪表](../02_taxonomy/science_review/phase03_issue_trace_next/ledger.json) · [新增专业入口](../11_validation/audit_reports/traditional_emerging_scope_extension_next/authority_receipt.json) · [评测编目原证](../02_taxonomy/science_review/g2_batch45/source_receipts.json) · [文献评估](../11_validation/audit_reports/phase04_literature_agent_validation_next/verification.json) · [食品成分发行](../11_validation/audit_reports/g2_asset_identity_batch41/source_receipts.json)

[第 82 批范围原证](../01_research/phase_05/specialist_batch82/evidence_receipts.json) · [第 83 批范围原证](../01_research/phase_05/specialist_batch83/evidence_receipts.json) · [专业范围复算](../11_validation/audit_reports/g2_scope_coverage_batch83.json)

## 农业映射、食品可持续性及外部评估

[本轮证据索引](governance/autonomous_batch41.json) · [重点映射追加回执](../02_taxonomy/science_review/phase03_issue_trace_extension_next/verification.json) · [园艺生理原证](../02_taxonomy/science_review/horticulture_physiology_boundary_next/source_receipts.json) · [农业系统原证](../02_taxonomy/science_review/g2_batch46/source_receipts.json) · [食品损失和浪费原证](../11_validation/audit_reports/food_sustainability_scope_next/source_receipts.json) · [外部评估](../11_validation/audit_reports/phase04_independent_benchmark_validation_next/verification.json) · [档案与许可](../11_validation/audit_reports/g2_asset_identity_batch42/source_receipts.json)

[第 84 批范围原证](../01_research/phase_05/specialist_batch84/evidence_receipts.json) · [第 85 批范围原证](../01_research/phase_05/specialist_batch85/evidence_receipts.json) · [专业范围复算](../11_validation/audit_reports/g2_scope_coverage_batch85.json)

## 构象、生态修复与园艺同级证据

[本轮证据索引](governance/autonomous_batch42.json) · [重点映射追加回执](../02_taxonomy/science_review/phase03_issue_trace_followup_next/verification.json) · [构象来源](../02_taxonomy/science_review/biopolymer_dynamics_boundary_next/source_receipts.json) · [生态修复来源](../02_taxonomy/science_review/g2_batch47/source_receipts.json) · [园艺同级来源](../11_validation/audit_reports/horticulture_peer_ranges_next/source_receipts.json) · [独立验证](../11_validation/audit_reports/phase04_model_validation_independence_next/verification.json) · [物性标准](../11_validation/audit_reports/g2_asset_identity_batch43/source_receipts.json)

[第 86 批范围原证](../01_research/phase_05/specialist_batch86/evidence_receipts.json) · [第 87 批范围原证](../01_research/phase_05/specialist_batch87/evidence_receipts.json) · [专业范围复算](../11_validation/audit_reports/g2_scope_coverage_batch87.json)

## 二级群、LCC 原表、动物临床范围和年鉴版本

[本轮证据索引](governance/autonomous_batch43.json) · [二级节点复跑](../11_validation/audit_reports/phase03_level_two_acceptance_next/verification.json) · [LCC 原表回执](../01_research/classification_standards/lcc_qk_source_alignment_next/source_receipts.json) · [动物临床来源](../02_taxonomy/science_review/g2_batch48/source_receipts.json) · [模型资料回执](../11_validation/audit_reports/phase04_selected_benchmark_sources_next/verification.json) · [年鉴版本](../11_validation/audit_reports/g2_asset_identity_batch44/source_receipts.json)

[第 88 批原证](../01_research/phase_05/specialist_batch88/evidence_receipts.json) · [第 89 批原证](../01_research/phase_05/specialist_batch89/evidence_receipts.json) · [范围复算](../11_validation/audit_reports/g2_scope_coverage_batch89.json)

## 二级开放边界、降水评测及 ERA5 版本

[本轮证据索引](governance/autonomous_batch44.json) · [二级追踪回执](../02_taxonomy/science_review/level_two_open_boundary_trace_next/verification.json) · [植物观察原证](../02_taxonomy/science_review/plant_observation_scope_next/source_receipts.json) · [森林来源](../02_taxonomy/science_review/g2_batch49/source_receipts.json) · [综合辅助来源](../11_validation/audit_reports/auxiliary_cross_track_scope_closure_next/source_receipts.json) · [降水评测核验](../11_validation/audit_reports/phase04_selection_metric_boundary_next/verification.json) · [气象发行原证](../11_validation/audit_reports/g2_asset_identity_batch45/source_receipts.json)

[第 90 批原证](../01_research/phase_05/specialist_batch90/evidence_receipts.json) · [第 91 批原证](../01_research/phase_05/specialist_batch91/evidence_receipts.json) · [范围复算](../11_validation/audit_reports/g2_scope_coverage_batch91.json)

## 二级范围、空间划分及独立发行

[本轮证据索引](governance/autonomous_batch45.json) · [二级追踪回执](../02_taxonomy/science_review/level_two_open_boundary_followup_next/verification.json) · [器官结果原证](../02_taxonomy/science_review/organ_endpoint_and_disease_scope_next/source_receipts.json) · [作物观察来源](../02_taxonomy/science_review/g2_batch50/source_receipts.json) · [治理标准与测评](../11_validation/audit_reports/level_two_methods_governance_next/source_receipts.json) · [空间划分](../11_validation/audit_reports/phase04_spatial_split_evidence_next/verification.json) · [NEON 发行](../11_validation/audit_reports/g2_asset_identity_batch46/source_receipts.json)

[第 92 批原证](../01_research/phase_05/specialist_batch92/evidence_receipts.json) · [第 93 批原证](../01_research/phase_05/specialist_batch93/evidence_receipts.json) · [范围复算](../11_validation/audit_reports/g2_scope_coverage_batch93.json)

## 二级科学边界、外部评测及权利冲突

[本轮证据索引](governance/autonomous_batch46.json) · [二级追踪](../02_taxonomy/science_review/level_two_open_boundary_third_pass_next/verification.json) · [动物比较](../02_taxonomy/science_review/animal_comparative_scope_next/source_receipts.json) · [植物器官](../02_taxonomy/science_review/g2_batch51/source_receipts.json) · [农业系统](../11_validation/audit_reports/level_two_agricultural_systems_next/source_receipts.json) · [外部评测](../11_validation/audit_reports/phase04_candidate_method_coverage_next/verification.json) · [LoveDA 权利](../11_validation/audit_reports/g2_asset_identity_batch47/source_receipts.json)

[第 94 批原证](../01_research/phase_05/specialist_batch94/evidence_receipts.json) · [第 95 批原证](../01_research/phase_05/specialist_batch95/evidence_receipts.json) · [范围复算](../11_validation/audit_reports/g2_scope_coverage_batch95.json)

## 生命阶段、二级路径迁移与土壤模型评测

[本轮证据索引](governance/autonomous_batch47.json) · [二级追踪](../02_taxonomy/science_review/level_two_open_boundary_fourth_pass_next/verification.json) · [生命阶段](../02_taxonomy/science_review/life_stage_outcome_scope_next/source_receipts.json) · [排除对照](../11_validation/audit_reports/level_two_a12_04_next/source_receipts.json) · [历史迁移](../02_taxonomy/science_review/g2_batch52/source_receipts.json) · [土壤预测](../11_validation/audit_reports/phase04_scope_records_next/verification.json) · [固定人口报告](../11_validation/audit_reports/g2_asset_identity_batch48/source_receipts.json)

[第 96 批原证](../01_research/phase_05/specialist_batch96/evidence_receipts.json) · [第 97 批原证](../01_research/phase_05/specialist_batch97/evidence_receipts.json) · [复算](../11_validation/audit_reports/g2_scope_coverage_batch97.json)

## 二级排除、规模精度与固定发布

[本轮索引](governance/autonomous_batch48.json) · [二级直接排除](../02_taxonomy/science_review/level_two_exclusion_trace_next/verification.json) · [题录原证](../02_taxonomy/science_review/g2_batch53/source_receipts.json) · [规模约束](../11_validation/audit_reports/quantity_scale_precision_next/verification.json) · [效率复算](../11_validation/audit_reports/retrospective_efficiency_audit_next/verification.json) · [固定模型卡](../11_validation/audit_reports/phase04_fixed_model_card_next/verification.json) · [TRY 档案](../11_validation/audit_reports/g2_asset_identity_batch49/source_receipts.json)

[第 98 批原证](../01_research/phase_05/specialist_batch98/evidence_receipts.json) · [第 99 批原证](../01_research/phase_05/specialist_batch99/evidence_receipts.json) · [跨批复算](../11_validation/audit_reports/g2_scope_coverage_batch99.json)

## 专业补证引用链、宏观群落与 G2 复核

[本轮索引](governance/autonomous_batch49.json) · [G2 复评](../11_validation/audit_reports/governance/g2_scientific_readiness_current/verification.json) · [宏观鸟类原证](../02_taxonomy/science_review/g2_batch54/source_receipts.json) · [覆盖预核](../11_validation/audit_reports/discipline_coverage_boundary_next/verification.json) · [引用链](../11_validation/audit_reports/g2_scope_receipt_integrity_next/verification.json) · [洪水评测](../11_validation/audit_reports/phase04_external_role_next/verification.json) · [评测发行原证](../11_validation/audit_reports/g2_asset_identity_batch50/source_receipts.json)

[第 100 批](../01_research/phase_05/specialist_batch100/evidence_receipts.json) · [第 101 批](../01_research/phase_05/specialist_batch101/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch101.json) · [待核队列](../11_validation/audit_reports/g2_scope_receipt_integrity_next/unresolved_queue.jsonl)

## 畜牧水环境、福利与阶段依赖

[本轮索引](governance/autonomous_batch50.json) · [水环境原证](../02_taxonomy/science_review/g2_batch55/source_receipts.json) · [福利范围](../11_validation/audit_reports/discipline_welfare_scope_next/verification.json) · [用水统计发行](../11_validation/audit_reports/g2_asset_identity_batch51/source_receipts.json) · [Dynamic World 对照](../11_validation/audit_reports/phase04_reference_roles_next/verification.json) · [依赖复跑](../11_validation/audit_reports/governance/delivery_dependency_audit_next/verification.json)

[第 102 批](../01_research/phase_05/specialist_batch102/evidence_receipts.json) · [第 103 批](../01_research/phase_05/specialist_batch103/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch103.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch103.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch103.jsonl)

## 畜牧环境双轨预演、用地范围与实测参照

[本轮索引](governance/autonomous_batch51.json) · [候选预演](../02_taxonomy/science_review/livestock_environment_overlay_next/verification.json) · [水环境反例](../02_taxonomy/science_review/g2_batch56/source_receipts.json) · [同级范围](../11_validation/audit_reports/discipline_sibling_scope_next/verification.json) · [福利档案](../11_validation/audit_reports/g2_asset_identity_batch52/source_receipts.json) · [实测参照](../11_validation/audit_reports/phase04_measured_reference_next/verification.json)

[第 104 批](../01_research/phase_05/specialist_batch104/evidence_receipts.json) · [第 105 批](../01_research/phase_05/specialist_batch105/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch105.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch105.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch105.jsonl)

## 签核回归、畜牧受体水与森林指标

[本轮索引](governance/autonomous_batch52.json) · [签核回归](../11_validation/audit_reports/governance/gate_approval_validation_next/verification.json) · [受体水正面原证](../02_taxonomy/science_review/g2_batch57/source_receipts.json) · [森林范围](../11_validation/audit_reports/discipline_forest_environment_next/verification.json) · [鸟类发行](../11_validation/audit_reports/g2_asset_identity_batch53/source_receipts.json) · [FLUXCOM](../11_validation/audit_reports/phase04_release_independent_next/verification.json)

[第 106 批](../01_research/phase_05/specialist_batch106/evidence_receipts.json) · [第 107 批](../01_research/phase_05/specialist_batch107/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch107.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch107.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch107.jsonl)

## 事件级观测、森林结构及再分析验证

[本轮索引](governance/autonomous_batch53.json) · [类型预核原证](../11_validation/audit_reports/g2_macro_type_admission_screen_next/source_receipts.json) · [森林结构原证](../02_taxonomy/science_review/g2_batch58/source_receipts.json) · [宏观统计](../11_validation/audit_reports/discipline_production_flow_next/verification.json) · [Dryad 发行](../11_validation/audit_reports/g2_asset_identity_batch54/source_receipts.json) · [GLORYS12](../11_validation/audit_reports/phase04_source_validation_boundaries_next/verification.json)

[第 108 批](../01_research/phase_05/specialist_batch108/evidence_receipts.json) · [第 109 批](../01_research/phase_05/specialist_batch109/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch109.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch109.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch109.jsonl)

## 事件计数、淡水状态与 NEON 版本

[本轮索引](governance/autonomous_batch54.json) · [事件元数据](../11_validation/audit_reports/g2_event_count_matrix_scope_next/source_receipts.json) · [群落邻域](../02_taxonomy/science_review/g2_batch59/source_receipts.json) · [湖泊及水压力](../11_validation/audit_reports/discipline_observation_axes_next/verification.json) · [NEON 发行原证](../11_validation/audit_reports/g2_asset_identity_batch55/source_receipts.json) · [GLEAM](../11_validation/audit_reports/phase04_observed_uncertainty_next/verification.json)

[第 110 批](../01_research/phase_05/specialist_batch110/evidence_receipts.json) · [第 111 批](../01_research/phase_05/specialist_batch111/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch111.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch111.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch111.jsonl)

## 丰度矩阵发布、湿地状况与发行许可

[本轮索引](governance/autonomous_batch55.json) · [蝶类矩阵原证](../02_taxonomy/science_review/g2_batch60/source_receipts.json) · [湿地范围](../11_validation/audit_reports/discipline_extent_condition_next/verification.json) · [降水评测](../11_validation/audit_reports/phase04_evaluation_scope_next/verification.json) · [INBO 许可](../11_validation/audit_reports/g2_asset_identity_batch56/source_receipts.json) · [复用证据回放](../11_validation/audit_reports/release_license_scope_next/verification.json)

[第 112 批](../01_research/phase_05/specialist_batch112/evidence_receipts.json) · [第 113 批](../01_research/phase_05/specialist_batch113/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch113.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch113.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch113.jsonl)

## 丰度矩阵分析单位、权威细粒度对应与历史检索

[本轮索引](governance/autonomous_batch56.json) · [蝶类矩阵与作者稿原证](../02_taxonomy/science_review/g2_batch61/source_receipts.json) · [FoR–FORD](../11_validation/audit_reports/authority_mapping_granularity_next/verification.json) · [历史浏览器回放](../11_validation/audit_reports/explorer_history_preview_next/verification.json) · [评测参照](../11_validation/audit_reports/phase04_reference_overlap_next/verification.json) · [四腔心脏发行](../11_validation/audit_reports/g2_asset_identity_batch57/source_receipts.json)

[第 114 批](../01_research/phase_05/specialist_batch114/evidence_receipts.json) · [第 115 批](../01_research/phase_05/specialist_batch115/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch115.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch115.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch115.jsonl)

## 食品组成、调查状态及验证数据

[本轮索引](governance/autonomous_batch57.json) · [食品发行和指南](../11_validation/audit_reports/g2_food_composition_release_next/source_receipts.json) · [鸟类调查指南](../02_taxonomy/science_review/g2_batch62/source_receipts.json) · [六位分类](../11_validation/audit_reports/authority_mapping_constraints_next/verification.json) · [模型评测单位](../11_validation/audit_reports/phase04_validation_unit_next/verification.json) · [WorldCover 报告身份](../11_validation/audit_reports/g2_asset_identity_batch58/source_receipts.json)

[第 116 批](../01_research/phase_05/specialist_batch116/evidence_receipts.json) · [第 117 批](../01_research/phase_05/specialist_batch117/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch117.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch117.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch117.jsonl)

## 六位权威字段、物候状态与评价分母

[本轮索引](governance/autonomous_batch58.json) · [字段导入原表](../11_validation/audit_reports/authority_field_import_next/source_receipts.json) · [权威规格独立复核](../11_validation/audit_reports/authority_import_independent_next/verification.json) · [物候原证](../02_taxonomy/science_review/g2_batch63/source_receipts.json) · [地表水评测](../11_validation/audit_reports/phase04_evaluation_denominator_next/verification.json) · [WorldCover 引用与角色](../11_validation/audit_reports/g2_asset_identity_batch59/source_receipts.json)

[第 118 批](../01_research/phase_05/specialist_batch118/evidence_receipts.json) · [第 119 批](../01_research/phase_05/specialist_batch119/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch119.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch119.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch119.jsonl)

## 直接观测送审、端点词形及物候参照

[本轮索引](governance/autonomous_batch59.json) · [送审材料](../11_validation/audit_reports/g2_observation_review_docket_next/docket.json) · [物候反证](../02_taxonomy/science_review/g2_batch64/source_receipts.json) · [端点原证](../11_validation/audit_reports/authority_endpoint_drift_next/verification.json) · [地面相机评测](../11_validation/audit_reports/phase04_reference_scope_next/verification.json) · [物候发行](../11_validation/audit_reports/g2_asset_identity_batch60/source_receipts.json)

[第 120 批](../01_research/phase_05/specialist_batch120/evidence_receipts.json) · [第 121 批](../01_research/phase_05/specialist_batch121/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch121.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch121.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch121.jsonl)

## 观测候选独立审查、发行登记与仓库回归

[本轮索引](governance/autonomous_batch60.json) · [ABS 仓库校验](../11_validation/audit_reports/authority_field_repository_gate_next/verification.json) · [计数原证](../02_taxonomy/science_review/g2_batch65/source_receipts.json) · [物候双轨复核](../11_validation/audit_reports/phenology_dual_track_independent_next/verification.json) · [独立参照](../11_validation/audit_reports/phase04_independent_observation_next/verification.json) · [Zenodo 发行元数据](../11_validation/audit_reports/g2_asset_identity_batch61/source_receipts.json)

[第 122 批](../01_research/phase_05/specialist_batch122/evidence_receipts.json) · [第 123 批](../01_research/phase_05/specialist_batch123/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch123.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch123.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch123.jsonl)

## 直接观测未决原证及历史评测发行

[本轮索引](governance/autonomous_batch61.json) · [未决证据表](../11_validation/audit_reports/g2_observation_open_evidence_next/requirements.json) · [INBO 同版原证](../02_taxonomy/science_review/g2_batch66/source_receipts.json) · [物候字段复跑](../11_validation/audit_reports/phenology_observation_value_scope_next/verification.json) · [BBS 历史发行](../11_validation/audit_reports/phase04_historical_binding_next/verification.json) · [EDI 档案](../11_validation/audit_reports/g2_asset_identity_batch62/source_receipts.json)

[第 124 批](../01_research/phase_05/specialist_batch124/evidence_receipts.json) · [第 125 批](../01_research/phase_05/specialist_batch125/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch125.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch125.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch125.jsonl)

## 编码逻辑验收、路线事件和固定发布

[本轮索引](governance/autonomous_batch62.json) · [06.01 文证](../11_validation/audit_reports/classification_notation_research_acceptance_next/source_receipts.json) · [路线计数证据](../02_taxonomy/science_review/g2_batch67/source_receipts.json) · [物候字典复跑](../11_validation/audit_reports/phenology_release_semantics_next/verification.json) · [SMAP 评价](../11_validation/audit_reports/phase04_validation_claims_next/verification.json) · [Dryad 组件](../11_validation/audit_reports/g2_asset_identity_batch63/source_receipts.json)

[第 126 批](../01_research/phase_05/specialist_batch126/evidence_receipts.json) · [第 127 批](../01_research/phase_05/specialist_batch127/evidence_receipts.json) · [累计范围](../11_validation/audit_reports/g2_scope_coverage_batch127.json) · [引用复验](../11_validation/audit_reports/g2_scope_receipt_batch127.json) · [待核队列](../11_validation/audit_reports/g2_scope_queue_batch127.jsonl)
