# LifeScience-AI4S 项目状态

更新于 2026-12-11（北京时间）。Codex 自治负责规划、调度、科研、工程及符合标准的 G2–G5 批准。项目负责人保留重大方向与范围调整、授权撤销及最终验收。仓库同步的分支、提交和验证结果见 Git 历史及 [执行记录](12_logs/codex_execution/github_migration.md)。

| 范围 | 当前状态 |
| --- | --- |
| Phase 00 | 初始化和工具验证完成。 |
| Phase 01 | 学科范围、权威分类及机构案例研究已验收（01.01–01.08）。中图法正式详表、结构化、综合比较及映射继续处理。 [生命科学范围](11_validation/audit_reports/discipline_scope_next/README.md) · [机构案例](11_validation/audit_reports/institutional_classification_next/README.md) · [索引分类](11_validation/audit_reports/indexing_classification_next/README.md) |
| Phase 02 | 120 项对账、评分和权重复算已存三版，四腔心脏 v2 身份待核。 |
| Phase 03 | A/E 重建 V1.0 与独立工程核验已存。节点、关系和源语义的科学签核待定。 |
| Phase 04 | 外置原稿哈希匹配，确认在 §7.3 证据表中断。已补 MLCommons 原始方法证据，历史全文仍待取得。 [来源复核](11_validation/audit_reports/phase04_recovery_next/README.md) |
| Phase 05 V0.2 / Phase 07-A | PR #1 已合入 main，原始交接及版本独立保留。 [Phase 07-A 交接](01_research/phase_07a/README.md) · [Phase 05 V0.2 来源](01_research/phase_07a/upstream/phase05_v0.2/) |
| M1 分类 | 18 项冲突和 23 项重点映射完成提案，产出 A/E 候选树、修订历史及资产压力案例。 [分类修订](02_taxonomy/m1/) |
| M1 元数据 | 修订版 0.2.0-m1 已实施并通过正负例和回归检查。 [Schema 及验证](01_research/phase_07a/m1/) |
| M1 专业需求 | 698 个 DREQ 保留原编号。已提出 31 项逐条审查草案和 13 项语义处置，继续补充逐行专业证据和独立核验。 [候选需求](01_research/phase_05/m1/) |

**整体进度口径**　按主计划任务的完成登记计算。当前为 43.4%（111/256），自动执行启动时为 12.1%（31/256）。有候选成果或通过部分验收的任务继续在阶段状态记录。逐次答复报告百分比、分子和分母。 [任务追踪](TASK_TRACKER.json)

**招聘答题交付 E-DEMO-0.2**　前两题正文统一采用 E。完成 20 类 40 个真实发行的 E 标签和具体获取索引。内部保留 80 条 A/E 路径、310/332 节点字典及 698 个历史候选的索引审计。 [E 提交版](13_deliverables/recruitment_e_v02/README.md) · [验证结果](13_deliverables/recruitment_e_v02/verification.json) · [历史 0.1](13_deliverables/recruitment_ae/README.md) · [标注研究审核稿](08_governance/proposals/LIFESCIENCE_AI_ANNOTATION_REVIEW.md)

**关卡**　G1 已批准 A/E 双轨。G2 尚未通过，G3–G5 仍开放。新交接入库、工程核验和关卡批准各自记录。

| 文件 | 用途 |
| --- | --- |
| [MASTER_PLAN.md](MASTER_PLAN.md) | 阶段目标、任务编号、依赖和关卡 |
| [AGENTS.md](AGENTS.md) | 主 Agent 的统一执行和验证约定 |
| [DECISIONS.md](DECISIONS.md) | 按时间累积的项目决策及生效范围 |
| [TASK_TRACKER.json](TASK_TRACKER.json) | 逐项状态、证据和后续交接队列 |
| [PROJECT_STATUS.md](PROJECT_STATUS.md) | 当前全局状态、下一项交接和阻塞 |
| [交付路线图](08_governance/DELIVERY_ROADMAP.md) | 阶段流程图、剩余小任务和可并行工作 |

后续从原始来源分支和提交定位接收材料，保留源版本、审查版和合并后的状态。未批准的节点定义和语义变更继续按候选记录。 [问题注册表](11_validation/issue_registry.json) · [证据存储清单](07_evidence/storage_manifest.json)

## M1 关卡与交接

继承主线提交 5a992b93b68ff128e45ea21f2fa84ceb911510ef。工程检查已通过。独立科学审查待完成，G2 继续开放。重点回查同级边界、权威映射外延、未定跨动物映射和四腔队列版本。工作在独立分支提交审查，正式编码前继续使用版本化研究路径。 [M1 独立复核](11_validation/audit_reports/m1/README.md) · [未解决问题](11_validation/audit_reports/m1/open_review_items.json) · [执行记录](12_logs/codex_execution/m1/EXECUTION.md)

## Phase 05 专业研究深化

从 M1 已审查分支隔离继续。698 个 DREQ 均有逐项撰写的观测单位、定义、上下文和类型提案，含原规则生成的 490 项。249 项有重点原证解释，其余 449 项已定位支持范围，等待更细的专业证据复核。独立科学验收待定，G2 开放。 [研究登记](01_research/phase_05/specialist/) · [科学复核](11_validation/audit_reports/phase_05_specialist/) · [取证与执行](12_logs/codex_execution/phase_05_specialist/EXECUTION.md)


## 自治治理启动与当前关键路径

- 已直接复读《生命科学数据集研究方案》的近期记录。PR #2 的 8 条 SCI-01/02 研究评论已固化定位及摘要。已建立 22 个一级节点纳排、83 个模板定义的候选修订层。227 条原映射及一条新增候选均保留历史和科学状态。
- PR #3 的 Phase 08-A、11、12、14 研究设计已接收至本轮集成分支。Phase 12 的 17 个与 Phase 14 的 12 个合成用例均复跑通过。已复查 OpenNeuro 同版许可声明，继续保留逐用途判定。
- 先推进 G2 核心科学范围、压力资产身份及 Phase 05 类型准入，同时推进试点准备。跨动物综合映射和四腔队列 v2 仍待证。G2–G5 当前开放。 [关卡复评](11_validation/audit_reports/governance/gate_checkpoint.json) · [关键路径](08_governance/CRITICAL_PATH.md) · [证据登记](07_evidence/governance/)


## G2 首批科学裁决

8 项科学和资产边界已提交逐项裁决，含放射生物学范围、AnimalTraits 和 HEST 的近邻反例、三个真实资产候选路径及四腔心脏 v2 继续待证。完成分类停止细分规则，按已核验产出补登 16 项既有交付的任务状态。G2 仍开放。下一批按共同证据范围集中进行医学药学准入复核，同时推进真实资产身份复查。 [科学裁决与任务对账](11_validation/audit_reports/g2_batch1/)


## 并行专项首批结果

三条线共用固定基线、按批次独立提交。专项一核验 22 项医学与药学候选，20 项取得更明确的原证范围，2 项保留缺口。原先 449 项待补重点范围证据中，还剩 429 项待做此级别的补证，正式类型准入待独立科学验收。专项二确认四腔心脏原论文的 DOI 及登记关系，原称 v2 仍待证。完成 WorldCover 固定分片的许可及访问定位，暂存 NEON 同版许可差异和访问 403。主任务复判 12 条 A13/E03.04 候选映射的人用、兽用及通用边界。G2、G3 保持开放。 [批次复核](11_validation/audit_reports/g2_batch2/README.md)

## 并行专项续批结果

本批复核 17 项医学与药学候选，其中 15 项取得可定位的范围证据，2 项继续待补，剩余 414 项待做此级别补证。WorldCover v200 固定分片完成 13 项在线预检和离线重放，另有 7 项单元测试通过。实际文件内容和独立参照仍待验证。主线用 4 项案例复判 2 条组织与细胞动态候选映射，保留原处置状态。A/E 双轨延续，G2、G3 开放。 [批次审计](11_validation/audit_reports/g2_batch3/README.md)

## 交付路线与本轮验收

本轮正式验收 01.02 和 01.05。复核留存原件、两份修改单重建结果及 OECD FORD 表 2.2 的全部 48 个代码，01.09–01.11 仍按既有范围继续。WorldCover 验证报告明确所用参照样本不会公开，固定分片仍缺经核验的独立参照。质量专项补验了派生文件谱系的错版、哈希和循环等 9 项合成用例。 [交付路线及逐项清单](08_governance/DELIVERY_ROADMAP.md) · [权威标准复核](11_validation/audit_reports/authority_acceptance_next/README.md) · [独立参照预检](11_validation/asset_pilot_precheck_next/README.md) · [溯源用例](11_validation/quality_preflight_next/README.md)

Phase 05 第四批为 6 项临床候选补齐范围证据，剩余待做同级别补证的 408 项。DREQ-0303 提议将实测时序和区间统计分别登记。保留原 DREQ ID、旧药学待证项，以及正式准入状态。 [第四批逐项复核](01_research/phase_05/specialist_batch4/README.md)

G2 专项复核 S09 与映射 197，确认候选树已保留独立工程细胞路径的迁移记录。五项案例支持区分组织整体、单独发布的功能结果与患者结局，映射仍需绑定实际独立数据发布。 [边界复判](02_taxonomy/science_review/g2_batch4/README.md)

## 自动接续启动

自治目标已激活，后台调度已保存，实际触发以后台运行回执为准。启动批次验收 01.03、01.04、01.07 与 07.04。07.04 的通用属性验收包括两版 Schema 的 32 个新增合成正负例，07.14 的同版字段约束继续复核。Phase 05 第五批补齐 6 项临床候选范围证据，余 402 项，正式准入另行判定。 [后台接续](08_governance/AUTONOMOUS_EXECUTION.md) · [通用属性](11_validation/audit_reports/metadata_acceptance_next/README.md) · [第五批补证](01_research/phase_05/specialist_batch5/README.md)

从 GitHub 全新检出启动批次，验证器返回 `pass_with_external_evidence` 并复算 35/256。另提交三项后续结果。G2 复判区分同一细胞直接观察、阶段采样与计算推断，两个待证的独立发布仍留缺口。04.15 已完成五项标准与八类需求缺口复核。07.14 补齐 M1 分类字段增量字典，并验证候选字段仅可用于内部记录。后两项按部分完成跟踪。 [续跑回执](11_validation/audit_reports/automation_launch/checkpoint.json) · [G2 复判](02_taxonomy/science_review/g2_batch5/README.md) · [Phase 04 缺口](11_validation/audit_reports/phase04_acceptance_next/README.md) · [分类字段字典](01_research/phase_07a/m1/field_dictionary_update/README.md)

## 首次免操作接续

北京时间 00:16:31，自治目标自动触发新一轮，无需用户再次输入。该轮验收 01.01、01.08 和 07.12。04.13 的科研 Agent 样本完成局部复核，其他研究范式的训练与评测边界继续验收。Phase 05 第六批新增 8 项原证范围说明，余 394 项，正式准入待审。 [接续回执](11_validation/audit_reports/automation_launch/checkpoint.json) · [文献关联回归](11_validation/audit_reports/metadata_relations_next/README.md) · [Agent 评测证据](11_validation/audit_reports/phase04_agent_methods_next/README.md) · [第六批临床证据](01_research/phase_05/specialist_batch6/README.md)

One Health 边界复判依据三项公开原证和三项合成反例，支持城市树冠与人群健康结局资产的公共卫生候选主路径，并保留跨领域标签。两个同名 Zenodo 登记确认为接收稿，底层结果的独立发布和许可仍待核。G2 保持开放。 [One Health 复判](02_taxonomy/science_review/g2_batch6/README.md)

01.12 在八项前置已验收后完成。综合比较覆盖 14 套体系及机构案例，39 份留存原件字节与哈希复核通过。采集、深层标准化、语义映射和正式分类基线按各自任务继续。 [分类体系比较](11_validation/audit_reports/classification_comparison_next/README.md)

01.13 在综合比较验收后完成。六条可借鉴原则逐项绑定权威来源和反例，12 项案例核对通过。Phase 01 仍有 01.09 至 01.11 三项待验收。 [设计原则复核](11_validation/audit_reports/classification_principles_next/README.md)

## G2 关键路径续批

G2 复核林木生产、森林碳通量和生物量密度的主归边界。本轮定位四腔心脏原论文发行和 PMC 日库存，历史 v2 及具体语料子集仍待确认。PTB-XL 1.0.3 支持同记录波形和声明组合，OAI 的实际发行和跨模态对齐仍待核。正式类型及资产准入为零。 [G2 增量检查](11_validation/audit_reports/g2_type_intake_batch7/g2_readiness.json)

Phase 05 第七批解释 9 项临床候选范围，按原始 ID 跨批次复算后，原 449 项待补证中累计 64 项已补，剩余 385 项。05.02 与 05.11 登记为部分完成。 [逐项说明](01_research/phase_05/specialist_batch7/README.md) · [跨批次去重核验](11_validation/audit_reports/g2_type_intake_batch7/scope_coverage_batch7.json)

04.10 科学知识图谱与推理模型和 04.11 科学模型评测研究通过验收，原证与合成例分别归档。07.13 登记为部分完成。M1 已能检测测定关系中的显式实验冲突及部分已声明的预测模型冲突，训练和评测的运行级输入绑定仍待建模。国标林学、水产学已增补 67 个深层代码与 67 条父子边，中图法正式详表仍待合法获取，01.09–01.11 保持开放。 [知识图谱与推理](11_validation/audit_reports/phase04_knowledge_methods_next/README.md) · [基准评测](11_validation/audit_reports/phase04_benchmark_next/README.md) · [实体和活动关联修订](11_validation/audit_reports/metadata_entity_relations_next/REVISION.md) · [权威分类来源增补](11_validation/audit_reports/authority_coverage_next/README.md)

## 候选范围与质量属性续批

07.07 的数据质量与可信度属性设计通过验收。两版 Schema 的 12 个合成检查通过，实际资产的专业指标和阈值继续核验。07.13 增加区分训练、评测和推断的运行级绑定草案，19 项合成测试通过。共同 Schema 集成和真实运行证据仍待核。04.12 补齐 BiomedCLIP 的版本化资料，剩余范式仍按部分完成追踪。 [质量属性](11_validation/audit_reports/quality_attribute_design_next/README.md) · [运行绑定](11_validation/audit_reports/run_bindings_next/README.md) · [模型资料](11_validation/audit_reports/phase04_model_cards_next/README.md)

据原证复判编制六个 A/E 节点的候选范围补丁，保留更改前字段、原树及三个条件映射。资产侧分别核对 HEST 观察库、独立 HEST-Benchmark 和 TreeOfLife-10M 固定公开记录，实际数据或评分访问及逐项许可仍待证。G2 保持开放。 [节点范围补丁](02_taxonomy/science_review/candidate_scope_batch8/README.md) · [压力案例身份](11_validation/audit_reports/g2_asset_identity_batch8/README.md)

复核年龄资格和主要科学结局的区别后，已可预览 S06 的九项候选改动。四条跨轨映射保持条件关系。Phase 05 第八、九批合计完成 14 项重点范围补证，待补由 385 降至 371。A07 尚余一项直接证据缺口，保留待证。正式类型及资产准入为零。 [S06 前后值与案例](02_taxonomy/science_review/g2_batch8/README.md) · [农业林草渔业补证](01_research/phase_05/specialist_batch8/README.md) · [医学药学补证](01_research/phase_05/specialist_batch9/README.md) · [跨批次覆盖](11_validation/audit_reports/g2_scope_coverage_batch9.json)

## AI 适用性、访问权和仿真研究

04.08 完成科学世界模型与过程仿真研究。07.06 与 07.09 的共同训练适用性、访问权限及合规属性设计验收，26 项新合成检查通过。真实资产训练许可、数据获取、实际模型运行和 G2、G3 继续依各自标准判定。 [科学过程仿真](11_validation/audit_reports/phase04_scientific_simulation_next/README.md) · [训练适用性](11_validation/audit_reports/ai_training_attribute_design_next/README.md) · [权限及合规属性](11_validation/audit_reports/access_policy_design_next/README.md)

07.13 的科学实体、实验与模型关联规则已通过设计范围验收。运行绑定现可从 M1 候选入口选用，原 19 项草案测试及新增 23 项集成测试通过。正式标准发布、真实运行、来源验证和动作授权继续依各自任务审查。 [可选运行绑定及验收说明](11_validation/audit_reports/run_bindings_integration_next/README.md)

S18 复查综合病历母包、ICU 组件和独立急诊发行，形成六项候选预览。另核清 GEDI 2/2.1 的发布身份，以及 SPRINT 高龄分析与 BioLINCC 母包的关系，具体载荷和使用权保持待证。Phase 05 第十、十一批新增 17 项范围证据，待补由 371 降至 354，正式类型准入另行判定。 [S18 复判](02_taxonomy/science_review/g2_batch9/README.md) · [压力案例资产身份](11_validation/audit_reports/g2_asset_identity_batch9/README.md) · [逐项补证去重复核](11_validation/audit_reports/g2_scope_coverage_batch11.json)

## 实体基础、字典与文件完整性

04.07 多模态模型研究、07.11 科学实体标识、07.15 通用机器字典与 Schema、11.10 文件完整性机制共四项通过各自范围的验收。实体标识覆盖四类真实来源与十项规则检查。M1 从现有字典及同版增量可生成 419 条有效字段路径，跨文件引用均已核验。完整性机制在相同字节数错文件、缺摘要和错发行等合成场景分别给出结果。专业约束、正式发布与真实试点的验证继续按各自任务执行。 [多模态研究](11_validation/audit_reports/phase04_multimodal_next/README.md) · [实体标识](11_validation/audit_reports/scientific_identity_design_next/README.md) · [机器字典](11_validation/audit_reports/machine_dictionary_release_next/README.md) · [文件完整性](11_validation/audit_reports/file_integrity_design_next/README.md)

S05 复判区分有病理证据的退行性病例、病因未定的遗忘型轻度认知障碍及已明确诊断的非退行病例。NACC 量表版本已定位，病例级发布身份仍待查。资产案例 RAM 已定位精确版本和公开文件元数据，TRY 已确认第 7 版发布，相关文件身份和使用权继续待证。 [S05 复判](02_taxonomy/science_review/g2_batch10/README.md) · [压力案例资产身份](11_validation/audit_reports/g2_asset_identity_batch10/README.md)

Phase 05 第十二和十三批新增 14 项范围补证，剩余 340 项。农业案例区分实测小区产量与统计推定产量，临床案例中仍有两项直接证据不足。原 DREQ ID 和候选状态均保留，正式准入另行验收。 [农业补证](01_research/phase_05/specialist_batch12/README.md) · [临床补证](01_research/phase_05/specialist_batch13/README.md) · [去重复核](11_validation/audit_reports/g2_scope_coverage_batch13.json)

## 记录质量、版本追踪与分类候选复核

11.04、11.11、11.12 通过机制设计验收。质量检查区分缺值、超界和合法重复测量。版本更新验证项目据以更新的发行关系、清单与增量结果。撤稿、更正或撤回分别绑定已证实的对象及影响范围。合成复跑与生产部署、通知及真实资产处置分别记录。 [质量检测](11_validation/audit_reports/record_quality_design_next/README.md) · [版本增量](11_validation/audit_reports/release_delta_design_next/README.md) · [撤回更正](11_validation/audit_reports/withdrawal_correction_design_next/README.md)

04.14 首批完成 8 条模型、科学问题及数据需求映射，接通 11 个既有 DREQ 与 4 个试点准备条目，任务部分完成。S04 用 138 个鸟种的原始比较研究发现旧规则排除范围过宽，第 56 条映射继续待论证。四组候选修订及 6 个专业案例已在固定基线联合预览。GeoLifeCLEF 的训练及测试数据身份有三项新定位，榜评文件与逐来源数据许可尚待证。USDA SR Legacy 2018-04 的分发路径、版本和 CC0 有原证，文件字节内容待验。 [模型映射](11_validation/audit_reports/phase04_mapping_next/README.md) · [S04 复判](02_taxonomy/science_review/g2_batch11/README.md) · [双轨预览](02_taxonomy/science_review/combined_scoped_preview/README.md) · [压力案例](11_validation/audit_reports/g2_asset_identity_batch11/README.md)

Phase 05 第十四及十五批新增 17 项范围证据，余 323 项待补。农业研究区分实测与设施设定，森林事件与树木复测分别编目。宏生态研究区分直接观测、未检出和推断关系。DREQ-0425 的牧草成分与实际摄取配对留待后续取证，两批均未产生正式准入。 [农业原证与裁决](01_research/phase_05/specialist_batch14/README.md) · [宏生态原证与裁决](01_research/phase_05/specialist_batch15/README.md) · [跨批去重复核](11_validation/audit_reports/g2_scope_coverage_batch15.json)

## 来源可信度及质量报告

11.03 通过真实性评价标准设计，11.05 完成实测、计算、AI 预测和参考证据的来源对照，11.14 的质量报告可复验固定范围内的缺失、文件、增量版本及生命周期证据。输入不完整或来源未明时必须保留待核状态。04.15 补齐四项规范与实际证据的差异，仍部分完成。 [来源可信度](11_validation/audit_reports/source_authenticity_next/README.md) · [测量与预测原证](11_validation/audit_reports/measurement_evidence_next/README.md) · [质量报告工具](11_validation/audit_reports/quality_reporting_next/README.md) · [04.15 补证](11_validation/audit_reports/phase04_coverage_gap_next/README.md)

S13 用受控术语、目录标准、治理评测研究与树种原生分布复核知识表示的分类边界。第 224 条映射尚待实证，候选预览纳入 9 项修订。FAOSTAT 林业统计总包已定位，原木生产筛选仍无独立发行证据。EltonTraits 数据子项与上级集合采用不同的许可，具体文件未下载和复算。 [S13 科学复判](02_taxonomy/science_review/g2_batch12/README.md) · [分类预览](02_taxonomy/science_review/combined_scoped_preview/verification_through12.json) · [资产身份](11_validation/audit_reports/g2_asset_identity_batch12/README.md)

Phase 05 第十六、十七批新增 6 项重点范围证据，余 317 项。此前有证的 3 项 A08 需求单列复验。两项普通植被观测和一项形态树距离解释仍待原证。本轮正式类型准入为 0。 [A08 逐项范围](01_research/phase_05/specialist_batch16/README.md) · [A06 逐项范围](01_research/phase_05/specialist_batch17/README.md) · [跨批覆盖](11_validation/audit_reports/g2_scope_coverage_batch17.json)

## 批次偏差、按用途合规与四腔队列复核

11.06、11.08、11.09、11.13 通过研究或设计验收。批次偏差研究复查影像设备、站点和算法版，并以合成例检验组别混杂和同一观测单位跨分区。许可研究与访问设计建立了训练、评测及再分发分别核权的证据要求，检查表可标记缺证、过期、范围失配和限制冲突。实际授权、法律适用及生产准入按对应任务另行验证。 [批次偏差](11_validation/audit_reports/batch_bias_research_next/README.md) · [权利研究](11_validation/audit_reports/training_rights_research_next/README.md) · [访问治理](11_validation/audit_reports/access_governance_design_next/README.md) · [合规检查表](11_validation/audit_reports/compliance_checklist_next/README.md)

四腔心脏原数据发行与两项软件发行的派生关系已定位。历史 v2 仍缺正式发行证据。S10 复判区分整胚图谱内的器官标注与独立器官图谱，九项边界修订进入可复跑 A/E 预览，G2 继续开放。 [四腔队列原始发行和派生关系](11_validation/audit_reports/g2_asset_identity_batch13/README.md) · [S10 分类复判](02_taxonomy/science_review/g2_batch13/README.md) · [双轨预览](02_taxonomy/science_review/combined_scoped_preview/verification_through13.json)

Phase 05 第十八、十九批新增 15 项重点范围证据，涉及统计、计量、元数据审计和辅助综合资料。DREQ-0690 的跨域知识图谱仍缺能证明其独立科学边界的实际交付。累计补齐 147 项，余 302 项，正式类型准入为 0。 [科研方法逐项复核](01_research/phase_05/specialist_batch18/README.md) · [辅助类逐项复核](01_research/phase_05/specialist_batch19/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch19.json)

## 专业质量指标、隐私法源与数据泄漏

11.01、11.02、11.07、12.09 通过研究或设计范围验收。Phase 11 的 14 个编号事项均已登记，生产阈值及真实试点继续独立核验。四种数据类型的五项质量指标有明确计量对象与分母，WorldCover 固定分片缺可用的独立参照。临床和人遗法源按不同责任条件复核，新细则的确切网站公布日保留待核。Phase 12 数据泄漏研究复跑训练、评估、来源曝光和时间证据的反例。 [质量评价方法](11_validation/audit_reports/quality_methods_research_next/README.md) · [专业质量指标](11_validation/audit_reports/specialty_quality_metrics_next/README.md) · [隐私及临床法源](11_validation/audit_reports/clinical_privacy_law_next/README.md) · [泄漏与污染研究](11_validation/audit_reports/ai_leakage_research_next/README.md)

S14 用个体整株物候和器官形成的实际研究对照 A/E 边界，三个与 S10 同位的字段保留双方建议与独立合并预览。GBIF Backbone Taxonomy 固定到日期归档，Retraction Watch 的具体提交可查且 CSV 专用许可待核。G2 继续开放。 [S14 裁决](02_taxonomy/science_review/g2_batch14/README.md) · [候选字段对账](02_taxonomy/science_review/combined_scoped_preview/reconciliation_through14.json) · [资产身份](11_validation/audit_reports/g2_asset_identity_batch14/README.md)

Phase 05 第 20、21 批新增 14 项范围证据，包括计量、软件与评测，以及食品组成、感官和科学主张。食品储藏相关两项仍缺同批配对。累计补齐 161 项，余 288 项，正式类型准入为 0。 [科研方法复核](01_research/phase_05/specialist_batch20/README.md) · [食品领域复核](01_research/phase_05/specialist_batch21/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch21.json)

## 标签、配对和划分设计及食品类型复判

12.03、12.05、12.10 通过研究和设计验收。标签按确切对象、出处、时空、复核与独立评测记录。跨模态配对核对同版、同观测单位和匹配方向。划分策略按受试者、站点、时空窗口或来源文献族单列。合成复验通过，真实配对、模型运行及数据切分另有前置。 [监督标签](11_validation/audit_reports/supervised_label_quality_next/README.md) · [多模态对齐](11_validation/audit_reports/multimodal_alignment_next/README.md) · [分区设计](11_validation/audit_reports/split_design_next/README.md)

05.15 部分完成，新增食品组成实测、健康证据关系及配对实测三项权威原证复判。DREQ-0666 达候选独立评审，DREQ-0671 归证据关系，DREQ-0682 缺前后状态的同样本或同批实测。S15 区分作物阶段的面积统计、产量年报和观赏物候事件，已通过双轨候选预览。AnimalTraits v1.0.7 的独立许可验证完成，v1.0.6 仍待证，FRA 2025 的统计子集发行待证。 [类型复判](11_validation/audit_reports/g2_type_intake_next/README.md) · [S15](02_taxonomy/science_review/g2_batch15/README.md) · [分类预览](02_taxonomy/science_review/combined_scoped_preview/verification_through15.json) · [资产身份](11_validation/audit_reports/g2_asset_identity_batch15/README.md)

Phase 05 第 22、23 批新增 11 项范围证据，累计补齐 172 项，余 277 项。已审三项仍缺实际消费暴露与结局、同批多时点品质或包装储藏与品质的配对记录。正式类型准入为 0，G2 保持开放。 [科研方法补证](01_research/phase_05/specialist_batch22/README.md) · [食品领域补证](01_research/phase_05/specialist_batch23/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch23.json)

## 加工溯源、科学检索与类型重叠

12.07、12.11 与 12.13 通过研究和方法验证。科学检索分别记录书目发行、可引用片段、科学陈述和回答依据。九步加工流程联动同版授权、质量、划分和发布前复核，32 项合成检查通过。合成加工由两条源观察得到汇总值，可回查各自的固定版、记录位置、摘要和加工活动。多个生产者、掉包回执、过期输入或无证引用继续待证或拦截。 [科学知识与检索组织](11_validation/audit_reports/scientific_retrieval_organization_next/README.md) · [加工流程](11_validation/audit_reports/ai_ready_workflow_next/README.md) · [加工溯源](11_validation/audit_reports/processing_lineage_next/README.md)

05.13 起步，五对近邻 DREQ 已对照用途、观测单位和证据。复核区分词表内关系与跨方案映射、约束验证与 FAIR 评测、单端实测与实际配对，以及重复性与校准。S03 批次区分细胞状态代理、局部组织和个体功能随访，BLSA 底层版本仍待证。另定位 HRS-HCAP 的两项 2024 年正式数据发行，2022 年论文所用快照仍未绑定。纽约市树木普查的具体版本和许可待核。 [近邻复验](11_validation/audit_reports/g2_type_overlap_next/README.md) · [S03 原证](02_taxonomy/science_review/g2_batch16/README.md) · [双轨候选](02_taxonomy/science_review/combined_scoped_preview/verification_through16.json) · [版本与访问证据](11_validation/audit_reports/g2_asset_identity_batch16/README.md)

Phase 05 第 24、25 批新增 12 项重点范围证据，累计 184 项，剩余 265 项。DREQ-0538 的同一资产跨接口误差和独立验证，以及 DREQ-0209 的生活史与功能性状配对，继续待证。正式类型准入为 0，G2 保持开放。 [计量与科研方法](01_research/phase_05/specialist_batch24/README.md) · [自然动物观察](01_research/phase_05/specialist_batch25/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch25.json)

## 时序、科学数据适配及原研究快照

12.01、12.06 与 12.14 通过研究或机制验证。四类代表性领域记录不同任务的最低证据和待验条件。时间支持、观测尺度、仿真运行及再分析参照分列。资源匹配分别登记目标、粒度、独立参考、分区、载荷和权利，真实支撑度仍在 12.15 待验。05.05 按宏生态时序及生物体生活史的 DREQ 边界登记为部分完成。 [代表领域要求](11_validation/audit_reports/domain_ai_ready_requirements_next/README.md) · [时序与动态产物](11_validation/audit_reports/dynamic_data_research_next/README.md) · [任务及数据匹配](11_validation/audit_reports/ai_task_resource_matching_next/README.md)

HRS 官方说明确认 2022 年患病率论文使用 2016 波次早期发行。2024 年发行调整了编码、填补和抽样权重，其发布时间与正式元数据另存。早期数据的具体发行号、实际文件及授权仍缺直接证据，本轮未独立重算患病率。 [HRS 更正材料](11_validation/audit_reports/g2_asset_identity_batch17/README.md)

第 224 条核对的五项真实边界案例支持区分本体、专题事实图谱、初始仓储及书目索引。其两轨的跨一级、领域间事实关系和按领域拆分的实证未齐，保持部分重叠候选。Phase 05 两批新增 13 项范围证据，累计 197 项，剩余 252 项。两条自然植物观察仍缺实测配对或时空阶段可定位的图谱。正式类型准入为 0，G2 保持开放。 [第 224 条待证条件](02_taxonomy/science_review/g2_batch17/README.md) · [第 26 批](01_research/phase_05/specialist_batch26/README.md) · [第 27 批](01_research/phase_05/specialist_batch27/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch27.json)

## 基础语料、生成科学数据及科研 Agent 记录

12.02、12.04 与 12.08 通过研究和设计验收。基础模型清单按固定发行、来源族、摘要以及用途权利检验分区隔离。科学生成输出、再分析参照和独立观测分开登记，联合物理分布的验证须有不同于单变量边际的证据。科研 Agent 的只读记录区分工作流依据、工具和数据版本、调用记录与引用所支持的科学结论。真实模型、生产工作流及数据准入仍未执行。12.16 将 5 类已知缺证记录为部分完成。 [基础模型语料](11_validation/audit_reports/foundation_corpus_organization_next/README.md) · [生成科学数据](11_validation/audit_reports/generative_science_data_next/README.md) · [科研 Agent 记录](11_validation/audit_reports/scientific_agent_data_next/README.md) · [已登记缺口](11_validation/audit_reports/ai_ready_gap_register_next/README.md)

第 225 条区分书目摘要、开放全文、跨学科语料和独立问答评测，仍为部分重叠候选。四个原始发行支持上述边界差异，尚缺两轨各自覆盖及拆分可恢复性的实证。第 224 条补齐 OpenBiodiv 正式图谱 v0.0.3 及 KnowWhereGraph 种子图 v1 的发行身份。图事实内容及生产图库对应情况仍待证。 [第 225 条](02_taxonomy/science_review/g2_batch18/README.md) · [第 224 条资产发行](11_validation/audit_reports/g2_asset_identity_batch18/README.md)

Phase 05 第 28、29 批共新增 5 项重点范围证据，累计 202 项，余 247 项。新增项涉及文献筛查的回顾对照、自然动植物个体和兽医非感染性测量。历史反馈仍缺单运行事件，生活史与功能及动物实际摄入仍缺对应记录。范围证据、待证案例及基线再核分别保留，正式类型准入为 0。G2 保持开放。 [第 28 批](01_research/phase_05/specialist_batch28/README.md) · [第 29 批](01_research/phase_05/specialist_batch29/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch29.json)

## 科学检索、研发流程及知识关系

13.01、13.02、13.03、13.06、13.07 通过独立研究和设计范围验收。科研目录检索把科学用途、具体发行、观察单位、访问与复用证据分步核查。GBIF 对现有生态案例明示 v1.6，DataCite 的版次字段为空。AI 研发数据筛选把候选分母、用途权利、切分、用于拟合的分区及运行输入分别固定。科学实体设计分开科学观察、文献引证、版本与派生，以及 A/E 概念映射，保留同范围相反结论。实际模型、目录及知识图谱生产验证仍未执行。 [科研人员流程](11_validation/audit_reports/researcher_data_discovery_next/README.md) · [AI 研发流程](11_validation/audit_reports/ai_developer_data_workflow_next/README.md) · [科学实体与关系](11_validation/audit_reports/scientific_entity_relationship_next/README.md)

国内外基础设施对照按服务声明、标准和运行证据记录标识、保存、发现、访问、分发权及公开接口。 [基础设施案例](01_research/infrastructure_cases/phase13_case_study/README.md)

跨学科及模态关系设计明确了同一对象、时空相交和语义关联各自需要的证据。 [关联机制](11_validation/audit_reports/cross_domain_modal_linkage_next/README.md)

第 226 条对照可定位的科学综合知识、专题报告和其他研究资产，保留候选与真实两轨条件。第 225 条补证固定了历史 S2ORC 的发布、覆盖截止及其当时的分发条款。重新实现的当代 API 发布另存。BioASQ 2025 的训练分发匿名重定向至登录。两条映射均未达到科学冻结条件。 [第 226 条条件与原证](02_taxonomy/science_review/g2_batch19/README.md) · [第 225 条资产发行](11_validation/audit_reports/g2_asset_identity_batch19/README.md) · [三条联合对账](02_taxonomy/science_review/auxiliary_mapping_review_next/README.md)

Phase 05 第 30、31 批新增 4 项重点范围证据，累计 206 项，剩余 243 项。苹果同次采收来源的分组品质时序 DREQ-0688 和人体营养定量吸收 DREQ-0152 补齐范围；单果多时点和实际原始人群载荷未验证。跨接口误差、历史逐事件反馈及包装关联仍待证。正式类型准入为 0，历史状态保留。G2 保持开放。 [第 30 批](01_research/phase_05/specialist_batch30/README.md) · [第 31 批](01_research/phase_05/specialist_batch31/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch31.json)

## 目录架构、治理和只读接口

13.04、13.05、13.08 和 13.09 通过架构与接口设计范围验收。共同目录按共享的资产、发行、组件和证据标识汇合 A/E，各自保持分类版本。本轮定出生命周期审查与撤回边界，科研 Agent 的只读范围和缺证弃答，以及检索的固定快照、分面和游标条件。未分类公开题录仍能通过通用元数据查找。真实目录接口、权限和资产治理流程留待获准试点。 [目录架构](11_validation/audit_reports/unified_data_catalog_next/README.md) · [资产管理](11_validation/audit_reports/scientific_asset_management_next/README.md) · [科研 Agent 只读](11_validation/audit_reports/scientific_agent_access_next/README.md) · [查询契约](11_validation/audit_reports/catalog_query_contract_next/README.md)

R01 的事实图谱、科学语料与综合知识判断按直接交付及科学用途区分。在原 89 字段的联合预览上，新增候选合并到 116 个字段，并保留 S13 两条同位限制。原注册表、映射候选及关卡不变。IPBES Nexus 摘要 v5 的精确文件和全文发行关系有可回查来源。尚缺逐判断证据和两轨拆分反例。 [R01 复核](02_taxonomy/science_review/g2_batch20/README.md) · [联合复跑](02_taxonomy/science_review/combined_scoped_preview/verification_with_r01.json) · [IPBES 发行](11_validation/audit_reports/g2_asset_identity_batch20/README.md)

Phase 05 第 32、33 批新增 2 项重点范围证据，累计 208 项，尚有 241 项。食品包装与品质已在普通食品的发表研究中找到同组分时范围，保留原始个体记录与保质期限的待证边界。另一项新证支持按同一犬只核对年龄阶段与步态实测，年龄的代理角色保留。正式准入为 0，G2 仍开放。 [第 32 批](01_research/phase_05/specialist_batch32/README.md) · [第 33 批](01_research/phase_05/specialist_batch33/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch33.json)

## 可运行的目录研究原型

13.10–13.14 达到原型工程验收。页面支持 A/E 分轨浏览、示例索书号检索、未分类公开题录发现、组合属性筛选、快照内证据指针、相关题录、历史发行及本地 JSON 导入导出。实际运行使用明确标记的 7 条合成元数据。13.15 登记为部分完成，已保存代表性交互复跑，真实资产、正式索书号、真实权限和科研用户评价等待试点。 [目录原型](10_prototype/dataset_catalog/README.md) · [独立浏览器核验](11_validation/audit_reports/dataset_catalog_prototype_next/README.md)

第 98 条复核区分景观结构和连通性研究、上游遥感覆盖、物种分布模型及保护用途。记录了实际固定发行和近邻反例，正式节点和映射仍待科学实证。Phase 05 第 34、35 批新增 4 项范围证据，累计 212 项，余 237 项。正式数据类型准入为 0，G2 保持开放。 [空间生态边界](02_taxonomy/science_review/g2_batch21/README.md) · [第 34 批](01_research/phase_05/specialist_batch34/README.md) · [第 35 批](01_research/phase_05/specialist_batch35/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch35.json)

## 拓扑独立核验、修复登记及报告结构

14.08、14.20 与 16.01 通过各项验收。Phase 03 两轨与 M1 候选树共三份快照的根、路径和拓扑复跑未检出循环、孤立和无效路径。M1 的 642 条历史路径均能指到新候选，正式编码仍待核。13 项已知修复工作有实际证据、闭环条件和对应主计划任务，当前未关闭。正式报告章节结构已明确，原招聘问题、内部任务和证据落点可回查，正式正文另行编写。 [拓扑验收](11_validation/audit_reports/taxonomy_topology_audit_next/README.md) · [修复任务](11_validation/audit_reports/repair_intake_next/README.md) · [报告大纲](13_deliverables/report/REPORT_OUTLINE.md)

14.07、14.13、14.15 部分完成。候选标识和继承、现有元数据约束、单位语义及少数实际事实与推断案例已核。两版校验未拦截 11 个量纲、单位和转换负例，已单列修复。正式编码、有量纲的专业字段完整性、实际数据及全库盲审继续留证。 [字段复核](11_validation/audit_reports/field_schema_audit_next/README.md) · [事实与推断](11_validation/audit_reports/fact_inference_review_next/README.md)

第 99 条保留生物多样性保护的条件同范围候选，固定发行的数据对照尚不足作因果评价。已进一步核到 FLII 公开地图服务身份，作者栅格正式发行与可取权仍待证。Phase 05 两批新增 3 项范围证据，累计 215 项，剩余 234 项。正式类型准入为 0，G2 保持开放。 [保护边界](02_taxonomy/science_review/g2_batch22/README.md) · [栅格及来源发行](11_validation/audit_reports/g2_asset_identity_batch21/README.md) · [第 36 批](01_research/phase_05/specialist_batch36/README.md) · [第 37 批](01_research/phase_05/specialist_batch37/README.md) · [去重复核](11_validation/audit_reports/g2_scope_coverage_batch37.json)

## 精确单位校验、资产标识抽查及决策梳理

14.21 部分完成。P14-R13 的研究校验接入 M1 可选入口，覆盖原 11 个量纲、计数、换算和区间漏检，保留默认行为。独立黑盒验证通过 80 项，另补区间单独出现以及已验证证据里的精确小数回查。专业单位、正式发布验证和其他修复事项仍待。14.12 部分完成，分别核对 WorldCover、NEON 与 AnimalTraits 的实际题录标识、分发入口和许可字段。16.15 已将确切项目决策、证据、候选和开放关卡的差异组织为可回查的内部索引。 [单位修复](11_validation/audit_reports/quantity_repair_candidate_next/README.md) · [独立复跑](11_validation/audit_reports/quantity_semantic_recheck_next/README.md) · [标识核验](11_validation/audit_reports/dataset_identity_review_next/README.md) · [设计决策](13_deliverables/report/design_decisions/README.md)

第 91 条的自然物种分布关系保持有条件的同范围候选。实际出现、受调查事件限定的未检出、无调查、覆盖未知和派生预测分别保留。Phase 05 新增 5 项范围证据，累计 220、余 229。正式类型准入为 0，G2 保持开放。 [第 91 条复核](02_taxonomy/science_review/g2_batch23/README.md) · [第 38 批](01_research/phase_05/specialist_batch38/README.md) · [第 39 批](01_research/phase_05/specialist_batch39/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch39.json)

## 研究过程、字段依据及使用权复核

15.01–15.04、15.07 与 15.08 通过当前固定基线的过程复盘验收。GPT 研究过程、线索到官方原证、Codex 执行与实际工具角色、程序化校验与纠错已经分别归档和复跑。86 个日志对象和 126 条任务日志引用保留 Git 追溯。报告列实际方法、错误和修正，未测的效率或全库准确率不作估算。 [GPT 研究](12_logs/process_review/gpt_and_leads/15.01_gpt_research.md) · [线索发现](12_logs/process_review/gpt_and_leads/15.04_lead_discovery.md) · [Codex 执行](12_logs/process_review/codex_operations/15.02.md) · [工具方法](12_logs/process_review/codex_operations/15.03.md) · [核验作用](12_logs/process_review/quality_and_corrections/15.07_programmatic_verification.md) · [纠错案例](12_logs/process_review/quality_and_corrections/15.08_corrections.md)

14.14 与 14.16 部分完成。字段语义复核覆盖 WorldCover 组件范围、AnimalTraits 论文与发行及 NEON/BBS 题录角色。NEON 同版登记许可差异和政策时间、WorldCover 模型引用要求及 Figshare 组件权利分别登记。真实内容、许可作用域及正式全库复核仍待证。 [字段证据](11_validation/audit_reports/field_claim_review_next/README.md) · [权利证据](11_validation/audit_reports/rights_scope_independent_next/README.md)

第 90 条保留群落结构和物种互作的局部条件候选，群落时序、共现、直接观测及代理推断分别保存。Phase 05 新增 4 项范围证据，累计 224、余 225。正式类型准入仍为 0，G2 继续开放。 [第 90 条证据](02_taxonomy/science_review/g2_batch24/README.md) · [第 40 批](01_research/phase_05/specialist_batch40/README.md) · [第 41 批](01_research/phase_05/specialist_batch41/README.md) · [跨批去重](11_validation/audit_reports/g2_scope_coverage_batch41.json)

## 分类设计复盘与交付追溯

15.05、15.06、15.09、16.14 通过验收。分类提案、独立复判和原始格式提取各有可复跑证据；工程与科学判定分开列出。按已有决策核实 7 类职责、保留被后续授权更新的历史记录。三道题已分别关联现有证据、未决部分和正式交付编号。 [分类设计](12_logs/process_review/taxonomy_and_extraction/15.05_taxonomy_design.md) · [结构提取](12_logs/process_review/taxonomy_and_extraction/15.06_structured_extraction.md) · [分工](12_logs/process_review/human_ai_responsibility/README.md) · [交付对应](13_deliverables/report/requirements_traceability/README.md)

14.09 部分完成。698 个候选完成定义与字段结构检查，以安全样本复查观测单位与原文定位。范围补证与完整科学准入继续分列。Phase 05 第 42 批核查了不满足要求的参考谱边界，净增 0；第 43 批补齐 2 个器官图谱或重复观测范围。累计 226，余 223，正式准入仍为 0。 [候选定义核查](11_validation/audit_reports/dreq_definition_completeness_next/README.md) · [第四十二批](01_research/phase_05/specialist_batch42/README.md) · [第四十三批](01_research/phase_05/specialist_batch43/README.md) · [去重对账](11_validation/audit_reports/g2_scope_coverage_batch43.json)

第 96 条仍是局部条件候选，真实温度—冠层关联与自然恢复保留竞争归属。BioTIME 的产品版、仓储发行及 DoPI 两次发行各有固定原证。实际数值、配对和互作边继续待证，G2 保持开放。 [证据](02_taxonomy/science_review/g2_batch25/README.md) · [发行核验](11_validation/audit_reports/g2_asset_identity_batch22/README.md)

## 交互入口、证据复跑和科学范围

16.10、16.16 完成。五个定点公开元数据入口及两个纯离线验证入口已有使用说明，七条离线命令实际复跑与固定历史输出逐字相同。八项面试追问对应十六处仓库证据，覆盖分类权衡、主号约束、候选准入和试点限制。 [元数据说明](13_deliverables/machine_readable/acquisition_guidance/README.md) · [追问与来源](13_deliverables/interview/RESEARCH_QUESTIONS.md)

16.07、16.08、16.12 部分完成。Phase 03 V1.0 双轨树与合成目录可从同一入口打开，浏览器实测轨道切换、搜索、展开和题录加载通过。现有交付材料另做独立打开性检查，正式树、真实目录、PDF、Excel 和最终交付包仍待对应验收。 [交互入口](13_deliverables/interactive/README.md) · [独立打开性检查](11_validation/audit_reports/release_openability_next/README.md)

15.10、15.11 部分完成。固定合成用例的预期诊断由 0/22 到 22/22，人工与 AI 辅助工时缺同条件对照。内部复盘草稿分开列出已核事实和待证范围，G4 后落实最终材料。 [质量对照](12_logs/process_review/impact_and_summary/15.10_impact.md) · [内部草稿](12_logs/process_review/impact_and_summary/15.11_internal_summary.md)

第 100 条保留条件同范围候选。已定位的同址重复调查可支持自然变化轨迹。是否回到参照状态、是否存在管理归因各需对应证据。Salish 同一发行同时支持环境关联与恢复叙事，继续保留竞争归属。Phase 05 第 44 批证实一项自然观测候选的范围，第 45 批补齐 2 项。累计 229/449 项范围补证，余 220，正式准入为零。G2–G5 继续开放。 [第 100 条复核](02_taxonomy/science_review/g2_batch26/README.md) · [第 44 批](01_research/phase_05/specialist_batch44/README.md) · [第 45 批](01_research/phase_05/specialist_batch45/README.md) · [去重对账](11_validation/audit_reports/g2_scope_coverage_batch45.json) · [本轮证据索引](07_evidence/governance/autonomous_batch21.json)

## 编目索引、报告复核和分类进展

16.11 验收完成。固定公开基线中的 238 条原证与获取日志建立逐项关系，重核 18 条 Git 内原件，核对 220 条外置存储记录。索引绑定 318 份执行与复跑记录和 196 个增补来源链接。16.13 已复算内部研究数字，并修订三类问题，涉及外置原件链接、历史审批说明和交付任务归属。正式报告、图表和完整工作簿仍待相互核对。 [引用和日志索引](13_deliverables/report/evidence_and_logs/README.md) · [报告一致性](11_validation/audit_reports/report_consistency_next/README.md)

04.01 部分完成。采用代表性公开论文和固定发行复查非双用途应用、成果类型、评测范围与外部效度。尚缺更多领域中的同条件比较和可回查的前瞻使用结果。 [AI 科研发展研究](11_validation/audit_reports/phase04_development_next/README.md)

第 89 条保持局部条件候选，分开站点相对丰度、分物种综合指数、派生趋势和监测覆盖元数据。Salish 的冠层与温度归档按实际发行文件分别定位，原文绑定 CoralTemp 的版本，OISST 独立保存。Phase 05 第 46、47 批分别补齐 2、2 项范围证据，累计 233/449，待补 216，正式准入为零。G2–G5 保持开放。 [第 89 条复核](02_taxonomy/science_review/g2_batch27/README.md) · [发行与使用边界](11_validation/audit_reports/g2_asset_identity_batch23/README.md) · [第 46 批](01_research/phase_05/specialist_batch46/README.md) · [第 47 批](01_research/phase_05/specialist_batch47/README.md) · [跨批核验](11_validation/audit_reports/g2_scope_coverage_batch47.json) · [本轮证据索引](07_evidence/governance/autonomous_batch22.json)

## 分类质询、虚拟器官验证与专业范围

16.17 已验收内部模拟和分类质询。独立专项实际发问和评分，首轮 13/15，追问轮 6/6。答辩对照原证明确了竞赛输入与独立资产计数、主分类候选和正式号的区别、单侧反例的含义。保留独立审查方对参与范围的意见，并记录项目负责人参加演练为零。 [答辩和复跑](13_deliverables/interview/mock_panel/README.md) · [权限与历史分工](DECISIONS.md)

04.06 部分完成。核对四腔心脏队列发行与独立软件派生声明，保留原队列历史 v2 待核。校准、独立外部验证、几何资产与模型计算输出各有适用证据，固定队列的对照数据和更多宏观器官案例仍待核。 [虚拟器官研究](11_validation/audit_reports/phase04_virtual_organs_next/README.md)

第 84 条保持方向性候选。物种清查、可回指到物种的性状记录、地理出现记录和汇总丰富度分别按实际交付判断。UKBMS 2024 周期的分物种综合指数和趋势是两个实际发行，文件定位各自核验，固定文件级输入关系仍待证。Phase 05 第 48、49 批分别补证 2、2 项，累计 237/449，余 212，正式准入为零。A/E 双轨及当前开放的 G2–G5 继续按原验收证据推进。 [第 84 条复核](02_taxonomy/science_review/g2_batch28/README.md) · [UKBMS 发行](11_validation/audit_reports/g2_asset_identity_batch24/README.md) · [第 48 批](01_research/phase_05/specialist_batch48/README.md) · [第 49 批](01_research/phase_05/specialist_batch49/README.md) · [跨批核验](11_validation/audit_reports/g2_scope_coverage_batch49.json) · [本轮证据索引](07_evidence/governance/autonomous_batch23.json)

## 科学关卡复评与机器可读预检

按 D-048 复评 G2 四个工作项。固定登记有 105 个节点范围提案和 228 条映射提案，自动转换授权为零。正式类型准入、独立科学判据和实际资产范围仍待证。G3 仍处文档级试点核对，G4 的目录证据覆盖既有合成测试，G5 正式文件和完整一致性核验待产出。工程通过与关卡批准分开登记。 [关卡证据清单](11_validation/audit_reports/governance/g2_readiness_next/README.md)

04.09 与 16.09 部分完成。已核科研文献检索、引用定位、来源支持和人工复核边界，12 个合成用例用于验证判据。机器可读预检对照 31 份既有研究文件的路径、版本、摘要与可读性，并复跑拓扑和元数据字典验证。正式发布与科学关卡依原标准判定。 [文献证据核审](11_validation/audit_reports/phase04_agent_evidence_next/README.md) · [机器预检](13_deliverables/machine_readable/research_package_preflight/README.md)

第 85 条保持条件同范围候选，复核化石出现、古花粉计数、相对组成和年代参照各自发行。WCVP 固定历史导入与当前来源地址的摘要有差异，GWDD v2.2 的物种汇总附件已独立定位。Phase 05 第 50、51 批新增 1、2 项重点范围证据，累计 240/449，余 209，正式准入为零。 [第 85 条复核](02_taxonomy/science_review/g2_batch29/README.md) · [发行复核](11_validation/audit_reports/g2_asset_identity_batch25/README.md) · [第 50 批](01_research/phase_05/specialist_batch50/README.md) · [第 51 批](01_research/phase_05/specialist_batch51/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch51.json) · [本轮证据索引](07_evidence/governance/autonomous_batch24.json)

## 相邻科学边界和实际数据角色

14.05、14.06 部分完成。全量 A/E 候选树按直接父节点重算 196 个可比较组、962 个兄弟节点对，区分字符串指标与科学原则混杂。生态交付联合复核回查 16 条记录、15 个 DOI。Salish v1 作为一个发行保留两个竞争范围，古花粉计数、相对组成和定年参照分别保存。03.10 同步加入上述实际交付边界。 [同级依据](11_validation/audit_reports/sibling_criteria_next/README.md) · [生态范围联合复核](02_taxonomy/science_review/ecology_release_boundaries_next/README.md)

第 82、83 条按形态鉴定、分类订正、矩阵输入与推断关系的交付角色分别取证。Neogene 1.0 公开清单将化石出现与年龄出处分开，PANGAEA 三件发行各自定位数据文件，并核对与合集的登记关系。04.14 补充六项模型与科学问题的数据角色，分开直接观测、训练发行、测试窗口和独立参照。 [第 82、83 条复核](02_taxonomy/science_review/g2_batch30/README.md) · [发行核验](11_validation/audit_reports/g2_asset_identity_batch26/README.md) · [模型数据角色](11_validation/audit_reports/phase04_model_data_role_next/README.md)

本轮 Phase 05 第 52、53 批新增 1、2 项范围证据，跨批累计 243/449，余 206。正式准入为零，G2–G5 开放。 [第 52 批](01_research/phase_05/specialist_batch52/README.md) · [第 53 批](01_research/phase_05/specialist_batch53/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch53.json) · [本轮证据索引](07_evidence/governance/autonomous_batch25.json)

## 数据类型边界、负证据和祖先关系

05.13、05.15 在九个 DREQ 上补充五组近邻复核，分别记录观测单位、纳排和交付角色。提出两组部分重叠与三组相关关系，正式合并为零。05.09 部分完成，区分缺访、未检出、阈下、量化零、代理证据及模型不确定性。 [类型对照](11_validation/audit_reports/g2_type_observation_overlap_next/README.md) · [负证据](11_validation/audit_reports/phase05_negative_evidence_next/README.md)

14.04 部分完成。独立复算候选树 644 条直接父子边与 1,988 对祖先关系，抽核六条非双用途自然生态父子边和 13 个真实发布角色。第 95 条保留条件同范围候选，在水生案例中区分实测浓度、代谢模型、海气交换估算和物理储量。形态关系档案定位到同一发表版本的两个不同组件，版本身份仍以发布记录核对。 [父子包含](11_validation/audit_reports/parent_child_scope_next/README.md) · [第 95 条复核](02_taxonomy/science_review/g2_batch31/README.md) · [发行及组件](11_validation/audit_reports/g2_asset_identity_batch27/README.md)

本轮 Phase 05 第 54、55 批新增 1、1 项范围证据，累计 245/449，余 204，正式准入为零。G2–G5 开放。 [第 54 批](01_research/phase_05/specialist_batch54/README.md) · [第 55 批](01_research/phase_05/specialist_batch55/README.md) · [跨批复算](11_validation/audit_reports/g2_scope_coverage_batch55.json) · [本轮证据索引](07_evidence/governance/autonomous_batch26.json)

## 来源与别名验收复核、编码前置研究

01.09 仍为部分完成。重新核对 14 套分类体系、一组机构案例及 122 份留存材料。东京都立中央图书馆独立馆藏可核实《中图法》第五版纸本身份，正式详表及整表利用资格仍待证。Scopus ASJC 官方公开表的 334 个数字代码、名称及大类重新核验，附件工作簿未取得。 [来源验收复核](11_validation/audit_reports/authority_source_acceptance_next/README.md)

03.08 仍为部分完成。四条已登记旧别名均可定位，两个唯一词形在 A/E 都有记录，相关映射待证。另有 18 个保留标识节点改名，经规范化仍有差异的 30 个旧词形未入当前别名表。06.01 完成三份官方文档和六条固定父边的前置比较，区分主题类号、索书号的文献部分、分类单元标识和显式谱系。正式 Phase 06 依原关卡启动。 [别名验收复核](11_validation/audit_reports/taxonomy_alias_acceptance_next/README.md) · [编码前置研究](11_validation/audit_reports/classification_notation_research_next/README.md)

第 101 条保留条件同范围候选，一般出现、自然化状态、观察关联和生态影响各有证据门槛。发行复核分别保存河流生态过程估计和水质实测的版本、角色及权利。Phase 05 第 56、57 批新增 0、1 项范围补证，累计 246/449，余 203，正式准入为零。G2–G5 开放。 [第 101 条复核](02_taxonomy/science_review/g2_batch32/README.md) · [发行复核](11_validation/audit_reports/g2_asset_identity_batch28/README.md) · [第 56 批](01_research/phase_05/specialist_batch56/README.md) · [第 57 批](01_research/phase_05/specialist_batch57/README.md) · [跨批复算](11_validation/audit_reports/g2_scope_coverage_batch57.json) · [本轮证据索引](07_evidence/governance/autonomous_batch27.json)

## 历史词形索引、术语来源和预测角色

03.08 已加入 37 条可查的历史记录，覆盖 30 处规范化后仍不同的旧词形及 8 条多目标迁移。公约中的中英文词形、候选树内同名与不同科学范围分别核对，正式同义关系继续待审。05.07 复查六项安全案例的模拟、预测窗、分析日期和派生输出，真实运行绑定和独立参照仍待核。 [历史词形索引](02_taxonomy/science_review/historical_name_index_next/README.md) · [术语原证](11_validation/audit_reports/term_relation_evidence_next/README.md) · [预测数据角色](11_validation/audit_reports/phase05_predicted_role_next/README.md)

第 97 条保留局部条件候选。在声光与鸟类繁殖观测的联合发行中保留与第 96 条的竞争范围，物理背景、实测及生态影响各自判断。SeaFlux 与 NOAA 的物理通量和热储量分发按实际发行分别核验。Phase 05 第 58、59 批新增 1、2 项，累计 249/449，余 200，正式准入为零。G2–G5 开放。 [第 97 条复核](02_taxonomy/science_review/g2_batch33/README.md) · [物理环境发行](11_validation/audit_reports/g2_asset_identity_batch29/README.md) · [第 58 批](01_research/phase_05/specialist_batch58/README.md) · [第 59 批](01_research/phase_05/specialist_batch59/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch59.json) · [本轮证据索引](07_evidence/governance/autonomous_batch28.json)

## 文献与发行关系、观测配对及检索预检

05.06、05.10 部分完成。已复查四项公开资料的观察对象、事件、参考框架和时间窗。五组已有来源共复核 11 条文献、合集、发行与候选范围关系。有记录的归档关系及科学上的记录级对应分别登记，真实配对仍待试点验证。 [多模态配对范围](11_validation/audit_reports/phase05_pairing_scope_next/README.md) · [文献和数据发行关系](11_validation/audit_reports/phase05_evidence_roles_next/README.md)

14.17 部分完成。四组真实出版元数据科研问题核对原证定位。A/E 和历史词形在本地复跑，合成目录复核组合筛选。实际用户、获准数据及真实目录的检索验收继续待证。 [科研检索预检](11_validation/audit_reports/research_search_preflight_next/README.md)

第 62 条分别审核个体运动事件、声音记录、时间汇总和地图格局，明确各类实际交付范围。形态或时空相似的引用共同来源需另核。鸟类观察发行与夜空亮度资料分别保存版次和角色。Phase 05 第 60、61 批新增 1、0 项，累计 250/449，余 199，正式准入为零。G2–G5 开放。 [第 62 条复核](02_taxonomy/science_review/g2_batch34/README.md) · [第 30 批发行](11_validation/audit_reports/g2_asset_identity_batch30/README.md) · [第 60 批](01_research/phase_05/specialist_batch60/README.md) · [第 61 批](01_research/phase_05/specialist_batch61/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch61.json) · [本轮证据索引](07_evidence/governance/autonomous_batch29.json)

## 传统与新兴方向、供给证据与训练筛选

14.02 部分完成。复核放射生物学、林业、物候、One Health 和生物多样性评测的实际入口。ANZSRC 官方工作簿 3007 与林木生产候选部分重叠，4602 与 4611 原表的排除规则须用于限定方法叶依据。两项候选映射已登记，正式体系与源资产级结论继续待审。 [范围复核](11_validation/audit_reports/traditional_emerging_coverage_next/README.md)

05.17 和 14.18 部分完成。五项供给证据按实际访问、公开范围、粒度和发行身份核对，公开成熟度仍待系统性证据。训练筛选复跑五个题录场景和十四个合成用例，正式样本、真实用户与训练均未验收。 [证据缺口](11_validation/audit_reports/phase05_supply_gap_next/README.md) · [训练数据筛选](11_validation/audit_reports/training_selection_preflight_next/README.md)

第 136 条区分服务利用、家庭未获服务和人群死亡统计。灰雁叫声文档的官方外层清单未见单列音频，科学内容及可获取的组件粒度分别登记。Phase 05 第 62、63 批新增 2、1 项限定范围补证，累计 253/449，余 196，正式准入为零。G2–G5 开放。 [分类复核](02_taxonomy/science_review/g2_batch35/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch31/README.md) · [第 62 批](01_research/phase_05/specialist_batch62/README.md) · [第 63 批](01_research/phase_05/specialist_batch63/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch63.json) · [本轮证据索引](07_evidence/governance/autonomous_batch30.json)

## A/E 映射联合预览、测量层级与知识关联

19 条映射条件和两处景观节点的 6 个字段按固定 Git 基线联合回放。原值、双向关系、源建议与祖先路径均可追溯，4 项负例覆盖重复改写、过期原值、空结果和越权自动转换。14.21 增加候选回归证据，全面修复与科学验收仍待证。 [映射联合预览](02_taxonomy/science_review/mapping_scope_preview_next/README.md)

05.03 和 14.19 部分完成。已复查直接测量、校准输出、汇总量和推断之间的区别，并复跑来源与数据之间的真实和合成关系。真实正式知识库、科研使用和完整专业测量目录继续待验。 [测量范围](11_validation/audit_reports/phase05_measurement_scope_next/README.md) · [知识关联预检](11_validation/audit_reports/knowledge_linkage_preflight_next/README.md)

第 151 条区分实际新发诊断、时点患病和不同分母的指标。ONS 2023 年登记表的官方附件身份已核，文件修订日期仍待证。WorldCover 对照片保留视觉比较用途，分片对应的独立参照仍待证。Phase 05 第 64、65 批新增 2、2 项限定范围补证，累计 257/449，余 192，正式准入为零。G2–G5 开放。 [分类复核](02_taxonomy/science_review/g2_batch36/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch32/README.md) · [第 64 批](01_research/phase_05/specialist_batch64/README.md) · [第 65 批](01_research/phase_05/specialist_batch65/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch65.json) · [本轮证据索引](07_evidence/governance/autonomous_batch31.json)

## 候选类型判定、自然响应与节点质询

复判 13 项既有 DREQ 和 5 组近邻条件，新增 6 份机构原证，并回核 43 个源定位。6 项限定类型边界获支持，2 项只支持待拆子范围，5 项待证。逐条保留原裁决，05.13 与 05.15 继续部分完成。基线内待证的 0427、0607 在第 66 批获得限定补证，分别记为独立续查。 [独立复判](11_validation/audit_reports/phase05_scope_adjudication_next/README.md)

05.04 和 14.03 部分完成。五组自然变化资料分别核查事件、时钟、观察对象与结果。四组 A/E 节点以实际观察粒度核查直接及相邻归属。群体事件、个体轨迹和住民或注册分母等范围竞争继续待证。 [自然变化范围](11_validation/audit_reports/phase05_natural_response_next/README.md) · [四组节点质询](11_validation/audit_reports/node_science_preflight_next/README.md)

第 121 条的专科结局和人群级患病估计分列为候选范围。NHS 的人口分母纠正与后来采用普查人口重列计数及比率分开登记，四份附件仅核官方发布和响应头。Phase 05 第 66、67 批新增 2、2 项限定范围补证，累计 261/449，余 188，正式准入为零。G2–G5 开放。 [分类复核](02_taxonomy/science_review/g2_batch37/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch33/README.md) · [第 66 批](01_research/phase_05/specialist_batch66/README.md) · [第 67 批](01_research/phase_05/specialist_batch67/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch67.json) · [本轮证据索引](07_evidence/governance/autonomous_batch32.json)

## 并行复跑、候选验证与专业元数据

同一组 8 项验证做 12 对串行与四线程复跑，四线程各对墙钟降幅中位数 14.20%，全部 192 条结果与原回执逐字节一致。15.10 增加实测日志，人工工时及研究全链路效率仍待证。修复 14.18、14.19 将无关新增审查目录识别为依赖改动的问题，14.21 增补两处可复跑的依赖保护回归。 [实际计时及回归](12_logs/process_review/parallel_replay_measurement/README.md)

05.08 和 07.03 部分完成。五案核对候选设计、比较与实证分界，五种标准核对观察标识、缺失、记录粒度和发布语义。完整优化轨迹、独立验证和正式专业字段覆盖仍待证。 [设计验证范围](11_validation/audit_reports/phase05_design_validation_scope_next/README.md) · [专业元数据](11_validation/audit_reports/professional_metadata_standards_next/README.md)

第 62 条补核直接群体动作与个体连续轨迹的分界。BMRB 两项普通参考物分别核实原始与处理文件清单，文件级版次及派生关系待证。Phase 05 第 68、69 批新增 2、2 项，累计 265/449，余 184，正式准入为零。G2–G5 开放。 [分类复核](02_taxonomy/science_review/g2_batch38/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch34/README.md) · [第 68 批](01_research/phase_05/specialist_batch68/README.md) · [第 69 批](01_research/phase_05/specialist_batch69/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch69.json) · [本轮证据索引](07_evidence/governance/autonomous_batch33.json)

## 双轨联动范围、AI 需求缺口与专业属性

第 62、121 条进入联动审查预览。6 个节点的 15 个字段与 2 条映射条件一起回放，已核旧值及实际依赖，A04、A07、E01、E03 的祖先检查触发全量一级字段对照，确认双轨 22 个候选一级节点的定义与排除完全重合，登记逐项科学复核。WHO 出版地址和印刷 ISBN 已复核。14.04、14.21 增加可复跑的边界与回归证据。 [双轨联动预览](02_taxonomy/science_review/linked_scope_reconciliation_next/README.md)

04.15 续核了传统科学描述与 AI 实际验证的缺口。07.05 从生态出现、公开汇总统计和固定发行设计三个安全专业属性候选，按调查条件、分母时效、访问与权利分别验证。完整类型剖面与实际使用继续待证。 [AI 需求证据](11_validation/audit_reports/phase04_gap_evidence_next/README.md) · [专业属性候选](11_validation/audit_reports/professional_metadata_profiles_next/README.md)

第 95 条复核直接交换观测、氧收支过程率及独立通量预测的不同科学地位。NIST 历史证书与实测运行的对应继续待证，已保留正式引文与日期边界。Phase 05 第 70、71 批新增 3、3 项，累计 271/449，余 178，正式准入为零。G2–G5 开放。 [分类复核](02_taxonomy/science_review/g2_batch39/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch35/README.md) · [第 70 批](01_research/phase_05/specialist_batch70/README.md) · [第 71 批](01_research/phase_05/specialist_batch71/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch71.json) · [本轮证据索引](07_evidence/governance/autonomous_batch34.json)

## 一级字段修订、模型证据与版本对照

22 个重复定义与排除字段的一级候选中，A04、A06、A07、E01、E02、E03 已形成可复跑的科学审查候选，6 个节点共 14 项字段。保留先前未采纳提案、当前正树和本轮候选前后值，另外 16 个仍待复核。14.03、14.04、14.21 延续部分完成。 [一级字段预览](02_taxonomy/science_review/first_level_scope_projection_next/README.md) · [医学健康边界](02_taxonomy/science_review/health_top_level_boundaries_next/README.md) · [生态边界](11_validation/audit_reports/ecology_top_level_boundaries_next/README.md)

04.12 新复核四组模型资料，固定两份公开模型卡，将 Prithvi 300M 的论文评价指标与 600M-TL 的模型卡比较结果分别登记。训练范围与样本级独立评测继续留证和核验。 [模型公开证据](11_validation/audit_reports/phase04_model_transparency_next/README.md)

NHS QOF 三个年度及 2023–24 更正公告的两个 v1.1 附件分别固定。更正前工作簿和实际数值变化继续待证。Phase 05 第 72、73 批新增 1、1 项，累计 273/449，余 176，正式准入为零。G2–G5 开放。 [生理与行为边界](02_taxonomy/science_review/g2_batch40/README.md) · [发行复查](11_validation/audit_reports/g2_asset_identity_batch36/README.md) · [第 72 批](01_research/phase_05/specialist_batch72/README.md) · [第 73 批](01_research/phase_05/specialist_batch73/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch73.json) · [本轮证据索引](07_evidence/governance/autonomous_batch35.json)

## 一级候选扩充、模型输入输出及统计分发

在上一轮 6 个节点基础上，新增 7 个一级节点的字段审查候选，累计覆盖 22 个中的 13 个。跨领域辅助、比较生物学、农业生产、科研方法各组保持固定证据及历史定义。其余 9 个节点在范围队列保留，正式正树继续待证。 [本轮一级预览](02_taxonomy/science_review/first_level_scope_extension_next/README.md) · [辅助及比较生物范围](02_taxonomy/science_review/composite_and_organism_boundaries_next/README.md) · [方法学边界](11_validation/audit_reports/methods_top_level_boundaries_next/README.md)

04.13 继续定点核对模型输入、输出、训练材料与评测结果，实际训练成员及独立评测留待复核。NCI SEER 两个统计年版的刊物、公开分发组件及专题迁往动态 Explorer 的时间均已固定，底层资料仍按其独立可得性核验。 [模型输入输出](11_validation/audit_reports/phase04_model_io_audit_next/README.md) · [统计分发](11_validation/audit_reports/g2_asset_identity_batch37/README.md)

Phase 05 第 74、75 批新增 2、2 项，累计 277/449，余 172，正式准入为零。G2–G5 开放。 [生产范围](02_taxonomy/science_review/g2_batch41/README.md) · [第 74 批](01_research/phase_05/specialist_batch74/README.md) · [第 75 批](01_research/phase_05/specialist_batch75/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch75.json) · [本轮证据索引](07_evidence/governance/autonomous_batch36.json)

## 一级范围续审、模型关系与档案身份

一级候选在上一轮 13 个节点的基础上增加 4 个，覆盖传统 A 轨的分子、发育、药学及食品边界，累计覆盖 22 个中的 17 个。保留原字段、早期草案和候选前后值。E 轨已有位置按参见核验，另外 5 个一级节点仍待专门科学复核。 [一级字段预览](02_taxonomy/science_review/first_level_scope_third_review_next/README.md) · [分子与药学范围](02_taxonomy/science_review/molecular_and_therapeutic_boundaries_next/README.md) · [食品范围](11_validation/audit_reports/food_top_level_boundaries_next/README.md)

04.14 复跑六个科学问题与模型用途的 15 条阶段连接，保留已公开训练信息、推断与验证证据之间的边界；精确训练成员、独立评测及实际授权仍待证。NIST SRD 173 的两个 DOI 及 1.0.0 与 1.0.1 档案身份已固定，数据内容等价与再分发权限继续待证。 [问题—模型连接](11_validation/audit_reports/phase04_model_problem_links_next/README.md) · [版本复查](11_validation/audit_reports/g2_asset_identity_batch38/README.md)

Phase 05 第 76、77 批新增 3、0 项，累计 280/449，余 169，正式准入为零。G2–G5 开放。 [发育与组织范围](02_taxonomy/science_review/g2_batch42/README.md) · [第 76 批](01_research/phase_05/specialist_batch76/README.md) · [第 77 批](01_research/phase_05/specialist_batch77/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch77.json) · [本轮证据索引](07_evidence/governance/autonomous_batch37.json)

## 一级候选覆盖、模型字段和原档复核

本轮 A01、A09、A11、A12 和 E05 新增 8 个局部候选字段。A/E 的 22 个一级节点及辅助类现均有局部字段候选，累计 50 个字段。A09、E05 仅有排除证据，正向收录条件及两轨各节点的科学验收继续开放。 [一级字段回放](02_taxonomy/science_review/first_level_scope_fourth_review_next/README.md) · [自然家系边界](11_validation/audit_reports/heredity_top_level_boundaries_next/README.md) · [自然免疫和群落观察](02_taxonomy/science_review/immunity_and_microecology_boundaries_next/README.md) · [工程边界](02_taxonomy/science_review/g2_batch43/README.md)

04.15 已追溯六案 21 项字段的训练、运行、发布用途及独立评测条件。液态水研究数据声明直接引用 Zenodo 原档，后档属同一版本序列，登记文件清单从 19 到 20 项，内容和组件权限待证。 [模型字段](11_validation/audit_reports/phase04_safe_role_crosswalk_next/README.md) · [档案身份核验](11_validation/audit_reports/g2_asset_identity_batch39/README.md)

Phase 05 第 78、79 批新增 3、2 项，累计 285/449，余 164，正式准入为零。G2–G5 开放。 [第 78 批](01_research/phase_05/specialist_batch78/README.md) · [第 79 批](01_research/phase_05/specialist_batch79/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch79.json) · [证据索引](07_evidence/governance/autonomous_batch38.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH38.md)

## 二级范围、同级分类轴与模型验证

第 98 条保留景观生态限定共同范围，拟在 E02.03 明确生态景观结构入口，保护和恢复继续按实际对象分列。第 104 条的跨疾病标志物取得限定实证，共同病理及两端完整范围仍待核。A14.01 和 E04.06.01 的同级专题以主要交付和观察单位复核，营养属性、食品品质和成分定量的相近字段已登记冲突。 [景观复核](02_taxonomy/science_review/g2_batch44/README.md) · [跨疾病复核](02_taxonomy/science_review/cross_disease_marker_boundary_next/README.md) · [食品同级复核](11_validation/audit_reports/sibling_scope_axes_next/README.md)

04.06 追加理想化物理台架和心血管磁共振群体资料，分别核对拟合、参照和勘误。JRC 水体两版时间及组件分区已锚定，2022–2024 组件超出原论文验证范围，匿名组件访问仍待证。 [宏观验证](11_validation/audit_reports/phase04_macro_validation_next/README.md) · [水体档案](11_validation/audit_reports/g2_asset_identity_batch40/README.md)

Phase 05 第 80、81 批共增加 2 项限定重点补证，另有 3 项获得新证据后继续待核。累计 287/449，余 162，正式准入为零。G2–G5 开放。 [第 80 批](01_research/phase_05/specialist_batch80/README.md) · [第 81 批](01_research/phase_05/specialist_batch81/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch81.json) · [本轮索引](07_evidence/governance/autonomous_batch39.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH39.md)

## 原始争议追踪、专业方向与评测边界

Phase 03 的原始 18 项冲突、12 项映射改判及 11 项待论证已逐条连到 M1 候选、旧路径和可定位复跑。本轮追踪明确定位 13 项冲突和 6 项映射的局部复跑。其余继续补齐直接证据，正式关闭为零。新增三条 ANZSRC 农业食品专业参照，保留食品可持续性的明确覆盖缺口。 [原始争议](02_taxonomy/science_review/phase03_issue_trace_next/README.md) · [专业方向](11_validation/audit_reports/traditional_emerging_scope_extension_next/README.md)

S07 追加真实科研评测与原始科学制品的编目对照。04.09 分别核对文献检索和指定论文内问答的首发评估，两者的同版第三方复跑和生命科学适用性待证。USDA SR28 与 SR Legacy 的发行、补丁、引文及权利边界分列。 [评测编目](02_taxonomy/science_review/g2_batch45/README.md) · [文献评估](11_validation/audit_reports/phase04_literature_agent_validation_next/README.md) · [档案身份](11_validation/audit_reports/g2_asset_identity_batch41/README.md)

Phase 05 第 82、83 批新增 2 项限定重点补证，另有 3 项记录新增证据或明确缺口。累计 289/449，余 160，正式准入为零。G2–G5 开放。 [第 82 批](01_research/phase_05/specialist_batch82/README.md) · [第 83 批](01_research/phase_05/specialist_batch83/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch83.json) · [本轮索引](07_evidence/governance/autonomous_batch40.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH40.md)

## 园艺与农业系统映射、评测外部对照及许可差异

第 162 条补齐以园艺生产为目的的直接生理观察证据，第 178 条补齐管理评价、采用情况和常规监测的反例。两条均保留各自条件关系。原始重点映射中有直接局部复跑的条目由 6 个增至 8 个。食品损失与浪费依据联合国两个统计口径形成双轨发现候选。 [重点映射追踪](02_taxonomy/science_review/phase03_issue_trace_extension_next/README.md) · [园艺](02_taxonomy/science_review/horticulture_physiology_boundary_next/README.md) · [农业系统](02_taxonomy/science_review/g2_batch46/README.md) · [食品可持续](11_validation/audit_reports/food_sustainability_scope_next/README.md)

04.13 对账 Pangu-Weather 原文和两项外部公开评估，保存数据年份、评测条件和实际独立性范围。Gaia 两个发行的上游 ESA 声明与机构目录许可证存在差异，按确切资产分列，商业使用和馆藏例外待证。 [外部评估](11_validation/audit_reports/phase04_independent_benchmark_validation_next/README.md) · [发行与许可](11_validation/audit_reports/g2_asset_identity_batch42/README.md)

Phase 05 第 84、85 批新增 3 项限定重点补证，另有 2 项记录新增证据或明确缺口。累计 292/449，余 157，正式准入为零。G2–G5 开放。 [第 84 批](01_research/phase_05/specialist_batch84/README.md) · [第 85 批](01_research/phase_05/specialist_batch85/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch85.json) · [本轮索引](07_evidence/governance/autonomous_batch41.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH41.md)

## 构象与生态修复边界、独立验证条件及标准版本

第 29 条补齐天然淀粉聚合物模拟的范围证据，保留模拟时钟与实际观测时间之别。第 203 条以自然恢复、汇总统计和政策反例复跑，历史较窄候选仍待正向及单侧证据。23 条重点映射中可定位 10 条局部复跑，余 13 条待直接定位。园艺同级继续按实际发布角色区分生产统计、商品等级和采后库存。 [重点映射追踪](02_taxonomy/science_review/phase03_issue_trace_followup_next/README.md) · [构象](02_taxonomy/science_review/biopolymer_dynamics_boundary_next/README.md) · [生态修复](02_taxonomy/science_review/g2_batch47/README.md) · [园艺同级](11_validation/audit_reports/horticulture_peer_ranges_next/README.md)

04.14 核实 NWM v1.0 使用独立未同化的评价观测，后续论文的版本与参照不同。IAPWS 普通水黏度的旧版、2003 修订、2008 继任及后续编辑日期分别登记，历史原件与分发许可仍待核。 [独立验证](11_validation/audit_reports/phase04_model_validation_independence_next/README.md) · [标准版本](11_validation/audit_reports/g2_asset_identity_batch43/README.md)

Phase 05 第 86、87 批新增 4 项限定范围补证。累计 296/449，余 153，正式准入为零。G2–G5 开放。 [第 86 批](01_research/phase_05/specialist_batch86/README.md) · [第 87 批](01_research/phase_05/specialist_batch87/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch87.json) · [本轮索引](07_evidence/governance/autonomous_batch42.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH42.md)

## 二级学科群、权威原表与动物临床范围

03.02 的 M1 双轨 107 个二级节点完成全量结构复跑，原始 105 个节点保留。两轨各有 10 个开放边界，两处新增短分支的内联范围和权威字段待齐，任务登记部分完成。LCC 植物学原纲要及详表哈希复验一致，补录 34 个详表类号、3 个参见条目和 8 条跨标准相关关系。 [二级独立复核](11_validation/audit_reports/phase03_level_two_acceptance_next/README.md) · [LCC 原表](01_research/classification_standards/lcc_qk_source_alignment_next/README.md)

第 175 条复跑动物临床结局与发生率、人类结局的区分。23 条重点映射有 11 条明确定位局部复跑，真实人兽比较仍待证。Aurora 的固定发布卡、原论文和评测区分已对账。英国农业年鉴 2024 与 2025 作物章的附件地址当前指向同一分发，历史附件和作物表修订尚待核。 [追踪](02_taxonomy/science_review/phase03_issue_trace_animal_boundary_next/README.md) · [模型资料](11_validation/audit_reports/phase04_selected_benchmark_sources_next/README.md) · [年鉴档案](11_validation/audit_reports/g2_asset_identity_batch44/README.md)

Phase 05 第 88、89 批新增 3 项限定范围补证，另有 1 项记录明确缺口。累计 299/449，余 150，正式准入为零。G2–G5 开放。 [第 88 批](01_research/phase_05/specialist_batch88/README.md) · [第 89 批](01_research/phase_05/specialist_batch89/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch89.json) · [证据索引](07_evidence/governance/autonomous_batch43.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH43.md)

## 二级开放边界续审、独立评测与气象档案

20 个开放二级节点中，本轮为 6 个新增可定位局部复跑。综合辅助类按固定交付及不可拆用途继续审，植物物候与多年生结构按观察对象及独立发行分列，森林经营、状态、生态用途和碳统计保留不同发布角色。03.02 继续部分完成。 [边界追踪](02_taxonomy/science_review/level_two_open_boundary_trace_next/README.md) · [植物](02_taxonomy/science_review/plant_observation_scope_next/README.md) · [森林](02_taxonomy/science_review/g2_batch49/README.md) · [综合辅助](11_validation/audit_reports/auxiliary_cross_track_scope_closure_next/README.md)

04.13 补核降水 DGMR 的选择、测试和专家偏好指标，NowcastNet 的独立比较使用不同数据分割。同设置复验待核。ERA5 单层和气压层有不同 DOI，最终与暂行产品的改动窗口及无法定位的原暂行快照分别存证。 [独立评测](11_validation/audit_reports/phase04_selection_metric_boundary_next/README.md) · [气象档案](11_validation/audit_reports/g2_asset_identity_batch45/README.md)

Phase 05 第 90、91 批新增 3 项限定范围补证，另有 1 项保留证据缺口。累计 302/449，余 147，正式准入仍为零。G2–G5 开放。 [第 90 批](01_research/phase_05/specialist_batch90/README.md) · [第 91 批](01_research/phase_05/specialist_batch91/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch91.json) · [本轮索引](07_evidence/governance/autonomous_batch44.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH44.md)

## 二级范围、空间评测与 NEON 独立发行

开放二级节点的局部复跑本轮新增 6 个，两轮累计 12/20。实体器官疾病结果与疾病共同机制分列，作物直接观察、生产量和代理物候分列，SHACL 符合性和 RDA FAIR 指导不能替代实际研究或治理成效。两轨各十个开放节点保留待审，03.02 继续部分完成。 [二级追踪](02_taxonomy/science_review/level_two_open_boundary_followup_next/README.md) · [器官与疾病](02_taxonomy/science_review/organ_endpoint_and_disease_scope_next/README.md) · [作物观察](02_taxonomy/science_review/g2_batch50/README.md) · [知识与治理](11_validation/audit_reports/level_two_methods_governance_next/README.md)

04.15 核实 LoveDA 空间分割及已发布评测的局部范围。数据集登记与发行说明的许可差异仍待证。NEON 两年度二氧化碳通量门户借用束装 DOI，登记字段和现行获取条款按各自适用时间记录。 [空间评测](11_validation/audit_reports/phase04_spatial_split_evidence_next/README.md) · [发行身份](11_validation/audit_reports/g2_asset_identity_batch46/README.md)

Phase 05 第 92、93 批新增 4 项限定范围补证，另有 2 项保留证据缺口。累计 306/449，余 143，正式准入为零。G2–G5 开放。 [第 92 批](01_research/phase_05/specialist_batch92/README.md) · [第 93 批](01_research/phase_05/specialist_batch93/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch93.json) · [本轮索引](07_evidence/governance/autonomous_batch45.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH45.md)

## 二级边界、外部模型评测与 LoveDA 权利来源

四个开放二级节点补入局部复核，累计 16/20。A05.03 记录多物种比较与形态代理，A03.03、E01.06 记录静态形态、季节物候及同器官连续观察的区别，E04.05 记录农业用水估计与气候背景的区别。全部 20 个节点保持开放，03.02 继续部分完成。 [二级追踪](02_taxonomy/science_review/level_two_open_boundary_third_pass_next/README.md) · [比较推断](02_taxonomy/science_review/animal_comparative_scope_next/README.md) · [器官时间边界](02_taxonomy/science_review/g2_batch51/README.md) · [农业系统](11_validation/audit_reports/level_two_agricultural_systems_next/README.md)

04.14 核实 KappaMask L2A 在原研究与 CloudSEN12 外部评测中的不同指标和适用范围。固定模型卡与实际权重仍待证。LoveDA 作者对精确 DOI 的非商用与 NC-SA 声明可回溯至存档创建日，DataCite 仍标 CC BY 4.0，具体资产适用条款待审。 [评测复核](11_validation/audit_reports/phase04_candidate_method_coverage_next/README.md) · [发行与权利复核](11_validation/audit_reports/g2_asset_identity_batch47/README.md)

Phase 05 第 94、95 批新增 1 项限定范围补证，另 3 项保存新证据与余缺。累计 307/449，余 142，正式准入为零。G2 仍欠分类边界科学验收与类型准入依据，G2–G5 均开放。 [第 94 批](01_research/phase_05/specialist_batch94/README.md) · [第 95 批](01_research/phase_05/specialist_batch95/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch95.json) · [证据索引](07_evidence/governance/autonomous_batch46.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH46.md)

## 最后四个开放二级节点、土壤预测与报告发行

全部 20 个开放二级节点已关联有限复核，累计 18 个有直接角色或排除对照。本轮为 A07.06 区分阶段问题、专病和人群估计，为 A12.04 增两项真实排除证据。E05.02、E05.03 仅通过历史路径迁移及自然单位判别，正面科学范围仍待验。20 个节点均开放，03.02 继续部分完成。 [二级追踪](02_taxonomy/science_review/level_two_open_boundary_fourth_pass_next/README.md) · [生命阶段](02_taxonomy/science_review/life_stage_outcome_scope_next/README.md) · [排除对照](11_validation/audit_reports/level_two_a12_04_next/README.md) · [历史迁移](02_taxonomy/science_review/g2_batch52/README.md)

04.13 核实 SoilGrids 的来源角色及同剖面分组十折验证。原论文对一个覆盖率方向的解释前后不一，已保留两处原文，独立外域验证与完整训练成员待证。NCHS 第 202 号已核对固定报告和两个调查周期，具体合并文件及权利待查。 [模型证据](11_validation/audit_reports/phase04_scope_records_next/README.md) · [报告发行](11_validation/audit_reports/g2_asset_identity_batch48/README.md)

Phase 05 第 96、97 批为 DREQ-0212 新增 1 项限定范围补证，核实植物凭证与专家鉴定的正式发行关系。另 4 项保存新证据与余缺。累计 308/449，余 141，正式准入为零。G2–G5 均开放。 [第 96 批](01_research/phase_05/specialist_batch96/README.md) · [第 97 批](01_research/phase_05/specialist_batch97/README.md) · [范围复算](11_validation/audit_reports/g2_scope_coverage_batch97.json) · [证据索引](07_evidence/governance/autonomous_batch47.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH47.md)

## 二级排除证据、数量精度和复盘评估

E05.02、E05.03 获得两条公开题录的直接排除证据。20 个开放二级节点均有关联的真实局部对照，正面范围与正式关闭仍按原标准复核。G2–G5 均开放。 [二级追踪](02_taxonomy/science_review/level_two_exclusion_trace_next/README.md) · [第 53 批](02_taxonomy/science_review/g2_batch53/README.md)

M1 显式启用的数量验证修复了源 JSON 极小负数和实际计数被浮点取整造成的误通过。对账全部九项规模指标。新增 30 项对照及原 80 项回归通过，默认接口保持原案。专业计量和真实资产发布准入继续待审。 [精度回归](11_validation/audit_reports/quantity_scale_precision_next/README.md)

已核 TerraMind 固定卡与训练来源公开声明，实际训练成员仍待证。TRY v7 官方公告的项目引用 DOI 属于论文，独立数据导出发行及权利留待核。Phase 15 的日志复算支持同环境工程并行耗时对照，人工与 AI 的研究效率仍缺可比记录。 [固定模型卡](11_validation/audit_reports/phase04_fixed_model_card_next/README.md) · [TRY 版本](11_validation/audit_reports/g2_asset_identity_batch49/README.md) · [效率复算](11_validation/audit_reports/retrospective_efficiency_audit_next/README.md)

Phase 05 第 98、99 批新增 0 项限定范围补证，另 4 项保留待证。累计 308/449，余 141，正式准入为零。 [第 98 批](01_research/phase_05/specialist_batch98/README.md) · [第 99 批](01_research/phase_05/specialist_batch99/README.md) · [跨批复算](11_validation/audit_reports/g2_scope_coverage_batch99.json) · [索引](07_evidence/governance/autonomous_batch48.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH48.md)

## 原始证据引用链、分类覆盖预核与本轮 G2 复评

两份固定鸟类资料分别支持群落结构变化和逐物种趋势的局部正向范围。14.01 完成动物行为、福利及生产环境的局部预核。现有农田环境节点缺少畜牧生产环境过程的直接覆盖，全面学科覆盖仍待复评。现有 A/E 候选及关系保留，G2–G5 开放。 [宏观鸟类范围](02_taxonomy/science_review/g2_batch54/README.md) · [学科覆盖](11_validation/audit_reports/discipline_coverage_boundary_next/README.md) · [G2 复评](11_validation/audit_reports/governance/g2_scientific_readiness_current/README.md)

补证计数已接入来源定位和回执校验。历史第 99 批的计数逐字复现，新增 12 个对照。Phase 05 第 100、101 批新增 0 项限定补证，另 6 项保留待证。累计 308/449，剩余 141 项中 21 项有复核但仍待证、120 项待重点审核。正式准入为零。 [引用链](11_validation/audit_reports/g2_scope_receipt_integrity_next/README.md) · [逐项队列](11_validation/audit_reports/g2_scope_receipt_integrity_next/unresolved_queue.jsonl) · [第 100 批](01_research/phase_05/specialist_batch100/README.md) · [第 101 批](01_research/phase_05/specialist_batch101/README.md)

复核洪水模型的时间和流域留出，论文所列两种训练站数量并列待证。GeoLifeCLEF 竞赛论文与独立观测资料分开登记，版本和数据权限缺口保留。 [模型评测](11_validation/audit_reports/phase04_external_role_next/README.md) · [评测发行](11_validation/audit_reports/g2_asset_identity_batch50/README.md) · [证据索引](07_evidence/governance/autonomous_batch49.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH49.md)

## 畜牧水环境与福利证据、交付依赖检查

本轮按 ANZSRC 300307 核两项地表水观测。提出候选判据，要求明确生产变量与受体环境观测共同分析。已有畜牧取用水统计继续按资源用量判断。动物福利新增群体观察级局部证据，两轨各保留原候选，生产环境的范围修订待审。G2–G5 开放。 [环境范围](02_taxonomy/science_review/g2_batch55/README.md) · [福利范围](11_validation/audit_reports/discipline_welfare_scope_next/README.md) · [统计发行](11_validation/audit_reports/g2_asset_identity_batch51/README.md)

仓库验证新增任务和阶段依赖的循环、引用和归属检查。256 个任务和 17 个阶段通过真实仓库复验，10 项对照通过。正式编码、试点、规模研究和交付的关卡条件按主计划保留。 [依赖复核](11_validation/audit_reports/governance/delivery_dependency_audit_next/README.md)

Phase 05 第 102、103 批新增 2 项限定补证。DREQ-0027 与 DREQ-0053 获得原始规范支持，分别核实注释证据关系与注释版本元数据。另 3 项保留待证。累计 310/449，余 139，其中 24 项已复核仍待证，115 项待重点审核。正式准入为零。 [第 102 批](01_research/phase_05/specialist_batch102/README.md) · [第 103 批](01_research/phase_05/specialist_batch103/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch103.jsonl)

Dynamic World 官方资料区分单景估计和时间汇总，固定训练及评测来源分别记录。论文指标按作者确证的测试范围保存。 [评测范围](11_validation/audit_reports/phase04_reference_roles_next/README.md) · [证据索引](07_evidence/governance/autonomous_batch50.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH50.md)

## 畜牧环境双轨预演、森林用地与实测参照

第 55 批的 12 个范围候选已与原先 89 项合并预演，其中两个收录字段纳入第 56 批的独立限定。EPA 实际受体水环境对照支持区分区域生态状态、明确动物生产分析及资源用量，既有 A/E 候选和第 176–178 条关系保持原案。果树种植用地与森林用地按原始用途及实际交付复核。G2–G5 开放。 [联合预演](02_taxonomy/science_review/livestock_environment_overlay_next/README.md) · [水环境反例](02_taxonomy/science_review/g2_batch56/README.md) · [同级范围](11_validation/audit_reports/discipline_sibling_scope_next/README.md)

Phase 05 第 104、105 批新增 1 项限定补证，另 3 项保留待证。DREQ-0002 的参考注释元数据已由固定标准和发布说明支持。累计 311/449，余 138，其中 25 项已复核仍待证，113 项待重点审核，正式准入为零。 [第 104 批](01_research/phase_05/specialist_batch104/README.md) · [第 105 批](01_research/phase_05/specialist_batch105/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch105.jsonl)

细颗粒物公开研究的监测参照、模型输入和监测站分组验证已分别登记。群体福利论文的发行许可可定位，相关独立观测数据的版本与权利未获核。 [评测范围](11_validation/audit_reports/phase04_measured_reference_next/README.md) · [论文发行](11_validation/audit_reports/g2_asset_identity_batch52/README.md) · [证据索引](07_evidence/governance/autonomous_batch51.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH51.md)

## 正式签核验证、受体水正面范围与森林指标

已修复仓库验证对未来 G3 正式批准的硬编码，并拦截 G3 前的 Phase 09/10 正式完成登记及 G5 前的对外提交完成登记。16 个合成对照通过，程序分别核对关卡顺序、复评、决策、版本及证据文件。实际关卡 G2–G5 继续开放。 [关卡回归](11_validation/audit_reports/governance/gate_approval_validation_next/README.md) · [实际签核规范](08_governance/GATE_AUTHORITY.md)

正式期刊摘要中，一项研究将畜牧生产变量与河流水质观测趋势共同分析，满足两轨限定的水环境候选规则。另一项虽报告生产问题及水质结果，摘要可查的共同分析仍不足。森林管理计划覆盖与植被结构观察各自登记。 [受体水正面证据](02_taxonomy/science_review/g2_batch57/README.md) · [森林范围](11_validation/audit_reports/discipline_forest_environment_next/README.md)

Phase 05 第 106、107 批新增 2 项限定补证，涉及版本化参考条目和知识关系元数据。另 2 项保留待证。累计 313/449，余 136，其中 27 项已复核仍待证，109 项待重点审核。正式类型准入为零。 [第 106 批](01_research/phase_05/specialist_batch106/README.md) · [第 107 批](01_research/phase_05/specialist_batch107/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch107.jsonl)

核实 FLUXCOM 各项代理及比较参照，并保留跨团队复测缺口。USGS 鸟类趋势分析产品取得固定发行日期和输入登记，实际文件仍待核。 [FLUXCOM](11_validation/audit_reports/phase04_release_independent_next/README.md) · [鸟类发行](11_validation/audit_reports/g2_asset_identity_batch53/README.md) · [证据索引](07_evidence/governance/autonomous_batch52.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH52.md)

## 宏观类型独立准入预核、森林结构与粮食宏观统计

重审三项已有范围证据的 DREQ。DREQ-0234 的单次调查事件物种记录与计数可递交独立科学审查，跨事件矩阵仍须另核。繁殖物候固定发行及群落组成与功能配对继续待证。A/E 候选及第 90 条条件关系保留，正式类型准入为零。 [类型预核](11_validation/audit_reports/g2_macro_type_admission_screen_next/README.md)

森林研究实证区分结构及生态响应、管理历史分组和生产绩效。粮食宏观统计复核区分国家生产与供给比、住户购买与食品成分，所查范围仍缺明确入口。G2–G5 开放。 [森林范围](02_taxonomy/science_review/g2_batch58/README.md) · [宏观统计](11_validation/audit_reports/discipline_production_flow_next/README.md)

Phase 05 第 108、109 批新增 0 项限定补证，另 4 项保留待证。累计 313/449，余 136，其中 30 项已复核仍待证，106 项待重点审核。 [第 108 批](01_research/phase_05/specialist_batch108/README.md) · [第 109 批](01_research/phase_05/specialist_batch109/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch109.jsonl)

GLORYS12 的同化参照与未同化漂流器比对已分开。Dryad 鸟类群落档案查到正式文件登记，原件哈希与组件 DOI 绑定仍待证。 [再分析评测](11_validation/audit_reports/phase04_source_validation_boundaries_next/README.md) · [鸟类群落发行](11_validation/audit_reports/g2_asset_identity_batch54/README.md) · [证据索引](07_evidence/governance/autonomous_batch53.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH53.md)

## 事件计数与跨事件矩阵、湖泊状态与数据发行

DREQ-0234 已核事件表、计数子表及识别修订的现行元数据角色，并区分 GBIF 独立采样登记。14 项对照复跑。观察计数、明确的事件未检出、未调查、是否完成未知与缺报分别登记。跨事件矩阵的实际发行、调查分母和同版字段仍待独立复核。 [事件与矩阵](11_validation/audit_reports/g2_event_count_matrix_scope_next/README.md) · [相邻科学范围](02_taxonomy/science_review/g2_batch59/README.md)

EPA 湖泊调查的生物状态与联合国水压力统计的受体与分母各自登记，完整科学范围待核。NEON 两个正式发行版本的公开权利声明存在不同口径，保留精确版本和权利缺口。G2–G5 开放。 [淡水边界](11_validation/audit_reports/discipline_observation_axes_next/README.md) · [NEON 发行](11_validation/audit_reports/g2_asset_identity_batch55/README.md)

Phase 05 第 110、111 批新增 0 项限定补证，另 3 项保留待证。累计 313/449，余 136，其中 33 项已复核仍待证，103 项待重点审核。正式类型准入为零。 [第 110 批](01_research/phase_05/specialist_batch110/README.md) · [第 111 批](01_research/phase_05/specialist_batch111/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch111.jsonl)

GLEAM v3 的不同层级验证、共同样本及缺评价版本已分开登记。 [评测范围](11_validation/audit_reports/phase04_observed_uncertainty_next/README.md) · [证据索引](07_evidence/governance/autonomous_batch54.json) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH54.md)

## 已发布丰度矩阵、用途许可与湿地范围

DREQ-0234 识别出一份 v1 蝶类物种丰度工作簿，父 DOI `10.5061/dryad.nc95n`、组件 DOI `10.5061/dryad.nc95n/1`。矩阵在父发行中可定位。实际单次调查行键、分母、覆盖和零值仍无证据，既有事件级候选与映射保留。 [矩阵组件核验](02_taxonomy/science_review/g2_batch60/README.md)

NEON 两版源证保留政策变更前真实副本与现行渠道的区别。INBO 1.5、1.6、1.7 的 EML 结构字段和摘要彼此冲突，未获同版澄清。核对三个发行各四种用途，另复跑 13 项合成用例。确认具体材料和依据前，动作不进入批准。G2–G5 开放。 [INBO 冻结记录](11_validation/audit_reports/g2_asset_identity_batch56/README.md) · [逐用途回放](11_validation/audit_reports/release_license_scope_next/README.md)

湿地面积清查和生物状况评测分别按估计对象复核。历史 IMERG Late V05 的日尺度论文结果保留适用范围，V07 及地面参照重用另审。 [湿地边界](11_validation/audit_reports/discipline_extent_condition_next/README.md) · [降水评测](11_validation/audit_reports/phase04_evaluation_scope_next/README.md)

Phase 05 第 112、113 批新增 0 项限定补证，另 3 项保留待证。累计 313/449，余 136，其中 34 项已复核仍待证，102 项待重点审核。正式类型准入为零。 [第 112 批](01_research/phase_05/specialist_batch112/README.md) · [第 113 批](01_research/phase_05/specialist_batch113/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch113.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH55.md)

## 矩阵行键、权威对应及交互查询

蝶类论文作者接受稿明确记录样方内样线汇总，模型单列调查轮次。固定 Dryad 矩阵的公开说明仍缺工作簿行键。论文分析单位和发布文件单位分别登记，事件分母与零值待证。 [作者稿及矩阵边界](02_taxonomy/science_review/g2_batch61/README.md)

ABS 的 FoR–FORD 原表在独立六位列给出 410401 对 1.5 的排除与对 1.6 的纳入。父级 4104 的部分映射和既有组级表单独保留。交互树已加入 37 条可核查历史词形，八条历史路径的多候选去向并列展示。生效的分类和迁移记录继续单列。 [官方对应](11_validation/audit_reports/authority_mapping_granularity_next/README.md) · [交互树回放](11_validation/audit_reports/explorer_history_preview_next/README.md)

IMERG 参照的供应方和网络有交点，站点及日期实际复用仍待证。四腔心脏案例保留论文、附属与独立数据发行角色，v2 继续无法绑定。G2–G5 开放。 [参照证据](11_validation/audit_reports/phase04_reference_overlap_next/README.md) · [发行核验](11_validation/audit_reports/g2_asset_identity_batch57/README.md)

Phase 05 第 114、115 批新增 1 项限定补证，另 1 项保留待证。累计 314/449，余 135，其中 33 项已复核仍待证，102 项待重点审核。正式类型准入为零。 [第 114 批](01_research/phase_05/specialist_batch114/README.md) · [第 115 批](01_research/phase_05/specialist_batch115/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch115.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH56.md)

## 食品组成观测、调查覆盖与外推范围

USDA 同一目录地址的公开响应分别给出 Foundation Foods 10/2026 的普通和更正 v2 标签，同一文件名下的实际载荷版次待查。平台版与 CSV 版分别登记。英国 CoFID 的固定指南提供食品代码汇编、复合样本及衍生值的直接边界。DREQ-0666 继续以样本级组成定量为限定候选，实际行和双轨科学验收待证。 [食品组成](11_validation/audit_reports/g2_food_composition_release_next/README.md)

NEON 发行前后指南的事件连接表述和未调查规则分列，GBIF 对完整报告范围和显式未检出的适用条件独立登记。现有题录仍无法证明 RELEASE-2025 逐字段实施和未检出分母。 [调查覆盖](02_taxonomy/science_review/g2_batch62/README.md)

ABS FoR–FORD 原表继续定位六位显式例外及上下级继承限制。Daymet 站点日的交叉验证回执和格点版本分开定位。WorldCover v200 有准确的质量报告关联，报告和独立参照的复用权仍待证。G2–G5 开放。 [权威对应](11_validation/audit_reports/authority_mapping_constraints_next/README.md) · [评测](11_validation/audit_reports/phase04_validation_unit_next/README.md) · [报告身份与许可](11_validation/audit_reports/g2_asset_identity_batch58/README.md)

Phase 05 第 116、117 批新增 0 项限定补证，另 2 项保留待证。累计 314/449，余 135，其中 34 项已复核仍待证，101 项待重点审核。正式类型准入为零。 [第 116 批](01_research/phase_05/specialist_batch116/README.md) · [第 117 批](01_research/phase_05/specialist_batch117/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch117.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH57.md)

## 权威字段导入、物候状态与地表水评价

ABS 全表的 167 条六位约束已进入独立账本，含 139 条明示纳入与 28 条明示排除。148 条在两个规范化端点的名称均一致。余下 19 条保存标签差异或端点缺失。新旧导入模式均通过复跑，既有 283 条组级记录和 8 条研究候选维持其原用途。 [导入复跑](11_validation/audit_reports/authority_field_import_next/README.md) · [独立规格复核](11_validation/audit_reports/authority_import_independent_next/README.md)

已有正式发行及发布说明可支撑 DREQ-0190 的「个体—日期—物候状态」限定审查。观察日状态与推导起止、峰值及完整缺测过程分别保存。当前字典和缺失处理仍待同版复核。 [物候](02_taxonomy/science_review/g2_batch63/README.md)

JRC 地表水论文的子组控制点分母按验证目标另存，实际像元有效观察数不作同一口径解释。WorldCover 独立验证角色和地图引用条款各有新原证，报告及底层参照权利仍待确认。G2–G5 开放。 [地表水评测](11_validation/audit_reports/phase04_evaluation_denominator_next/README.md) · [WorldCover 角色](11_validation/audit_reports/g2_asset_identity_batch59/README.md)

Phase 05 第 118、119 批新增 1 项限定补证，另 1 项保留待证。累计 315/449，余 134，其中 33 项已复核仍待证，101 项待重点审核。正式类型准入为零。 [第 118 批](01_research/phase_05/specialist_batch118/README.md) · [第 119 批](01_research/phase_05/specialist_batch119/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch119.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH58.md)

## 直接观测候选送审及版本端点复核

将 DREQ-0190 的观察日物候状态和 DREQ-0234 的同次调查物种计数分别形成独立科学送审材料。分别保留最小观测键、发行、近邻反例、双轨候选路径及剩余核验条件。派生转变日、未检出分母与跨事件矩阵各自审查。新的首花指数及作物进展报告证实模型日期、群体比例与个体直接状态的区别。 [送审材料](11_validation/audit_reports/g2_observation_review_docket_next/README.md) · [独立反证](02_taxonomy/science_review/g2_batch64/README.md)

ABS 和 OECD 原文复核保留 3.5、4.1 的同码标签差异。FoR 440708 的旧词与现行同代码或同词的其他端点均不可自行互换。NEON 物候 2025、2026 两版 DOI 及采集终期已定位，实际版专属词典仍待证。 [权威端点](11_validation/audit_reports/authority_endpoint_drift_next/README.md) · [物候发行](11_validation/audit_reports/g2_asset_identity_batch60/README.md)

HP-LSP 的像元—地面相机配对和实际评测覆盖分开登记，用途限制随评测单位记录。G2–G5 开放。 [评测对照](11_validation/audit_reports/phase04_reference_scope_next/README.md)

Phase 05 第 120、121 批新增 0 项限定补证，另 2 项保留待证。累计 315/449，余 134，其中 33 项已复核仍待证，101 项待重点审核。正式类型准入为零。 [第 120 批](01_research/phase_05/specialist_batch120/README.md) · [第 121 批](01_research/phase_05/specialist_batch121/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch121.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH59.md)

## 两项直接观测的独立边界和权威回归

两项送审材料均形成独立边界复核。事件内声明个体数可独立于跨事件矩阵审查。发生记录行数不作个体数，同事件同分类单元需有相同计数口径和已核重复策略才能进一步汇总。第 90 条共同路径仍限可回查的共同多分类群调查及群落主交付。 [计数复核](02_taxonomy/science_review/g2_batch65/README.md)

物候复核将直接整株观察、定义斑块、局部器官和派生日期分别对照双轨。第 52 条原条件继续适用。Zenodo 公开登记已复核，记录修订序号与发布版号分开，摘要的非商业表述和正式 BY-SA 并列，具体商用权利待核。 [物候独立复核](11_validation/audit_reports/phenology_dual_track_independent_next/README.md) · [Zenodo 发行与权利](11_validation/audit_reports/g2_asset_identity_batch61/README.md)

ABS 的 167 条字段约束已进入仓库常规复验，九项改写、漏项和升级误判的负例均被拒绝。eBird 预测性能与独立 BBS 宏观趋势对照采用各自分母，BBS 历史发行仍有范围缺口。G2–G5 开放。 [权威回归](11_validation/audit_reports/authority_field_repository_gate_next/README.md) · [独立参照](11_validation/audit_reports/phase04_independent_observation_next/README.md)

Phase 05 第 122、123 批新增 1 项限定补证，另 1 项保留待证。累计 316/449，余 133，其中 32 项已复核仍待证，101 项待重点审核。正式类型准入为零。 [第 122 批](01_research/phase_05/specialist_batch122/README.md) · [第 123 批](01_research/phase_05/specialist_batch123/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch123.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH60.md)

## 两项观测的未决证据与限定补证

逐条对账八项科学证据条件。其中三项关系到窄义直接观测，两项关系到两轨归属，三项涉及加总、未检出及跨事件矩阵等扩展范围。以发行绑定、实际字段和原证定位逐项复核。 [未决证据清单](11_validation/audit_reports/g2_observation_open_evidence_next/README.md)

INBO 1.7 固定 EML 的整版覆盖和发生级状态已核，逐事件共同调查框、完成或取消的状态以及缺报解释仍无确切同版说明。Harvard 官方页面分列观察日期、阶段比例、缺失值及日期型汇总，可作为明确的出版对照。NEON 的发行级取值和明确未观测仍待绑定。 [INBO 证据](02_taxonomy/science_review/g2_batch66/README.md) · [物候字段](11_validation/audit_reports/phenology_observation_value_scope_next/README.md)

Harvard 项目目录与登记中的范围不同，EDI 精确发行访问和实际分发授权分开逐项登记。USGS 历史计数发行与论文所引分析结果分别定位，Fink 的 BBS 使用版次仍待证。G2–G5 开放。 [EDI 发行与权利](11_validation/audit_reports/g2_asset_identity_batch62/README.md) · [BBS 历史版](11_validation/audit_reports/phase04_historical_binding_next/README.md)

Phase 05 第 124、125 批新增 0 项限定补证，另 2 项保留待证。累计 316/449，余 133，其中 33 项已复核仍待证，100 项待重点审核。正式类型准入为零。 [第 124 批](01_research/phase_05/specialist_batch124/README.md) · [第 125 批](01_research/phase_05/specialist_batch125/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch125.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH61.md)

## 编码逻辑研究验收与独立观测发行

06.01 的比较研究已验收。补核 MARC 的方案／版次、分类号层次、号码变化与 NCBI 分类标识的父级、合并和删除表达。四份原证、24 处定位及六个结构示例通过复跑。适用范围只到 06.01，实际项目编码与发布依 G2。 [研究验收](11_validation/audit_reports/classification_notation_research_acceptance_next/README.md) · [独立判读](11_validation/audit_reports/phenology_release_semantics_next/notation_research_independent.md)

挪威湿地鸟类监测独立发行支持同一调查路线事件内的报告计数。逐事件的完成状态、目标覆盖及缺报仍待证，INBO v1.7 不继承该发布的规则。物候方面分别保存站点无关的 NEON 发行登记、不同发布的字典及观察日期条件。 [调查计数](02_taxonomy/science_review/g2_batch67/README.md) · [物候版次](11_validation/audit_reports/phenology_release_semantics_next/README.md)

Dryad 工作簿组件的 DOI 解析、父发行与论文许可分别核验。SMAP L4 的独立参照及统计分母已复核并保留历史和当前版本边界。G2–G5 开放。 [Dryad 发行](11_validation/audit_reports/g2_asset_identity_batch63/README.md) · [独立评测](11_validation/audit_reports/phase04_validation_claims_next/README.md)

Phase 05 第 126、127 批新增 0 项限定补证，另 2 项保留待证。累计 316/449，余 133，其中 34 项已复核仍待证，99 项待重点审核。正式类型准入为零。 [第 126 批](01_research/phase_05/specialist_batch126/README.md) · [第 127 批](01_research/phase_05/specialist_batch127/README.md) · [证据队列](11_validation/audit_reports/g2_scope_queue_batch127.jsonl) · [执行日志](12_logs/codex_execution/governance/EXECUTION_AUTONOMOUS_BATCH62.md)
