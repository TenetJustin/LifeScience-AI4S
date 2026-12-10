# Phase 05 专业研究复核

## 研究覆盖与实际处置

逐项研究覆盖 698 个原始 DREQ，其中 490 项的上一版定义来自规则生成。医学与健康科学 125 项，药学与治疗科学 36 项。每项已注明观察单元、必要上下文、纳排范围、来源和拟议类型处置。249 项有原证字段或研究设计的重点解释，剩余 449 项已有可定位的术语或观察口径依据，尚待逐项补充更贴合的科学外延证据。全部仍待独立科学验收。 [验证摘要](verification.json) · [研究注册表](../../../01_research/phase_05/specialist/registry.jsonl)

| 类型提案 | DREQ 数 | 裁决条件 |
| --- | ---: | --- |
| 独立数据类型候选 | 331 | 直接观察、独立任务或明确来源的估计结果有可区分单位。 |
| 有条件的复合交付 | 172 | 对象、批次、时空窗口和连接键可审计，且复合结果可独立引用。 |
| 需要拆分 | 101 | 同项包含不同观测量、事实和推断，或混入多个证据层。 |
| 元数据或参考实体 | 32 | 记录身份、量表、参考值、版本或规范字段。 |
| 语义或证据关系 | 56 | 需要保留两端、关系类型、方向及原始证据。 |
| 共享科学内容 | 2 | 内容定义可共用，保留两个 DREQ 和各自有效的发布方式。 |
| 待裁决 | 4 | 0160 需要器官与观测量边界，0203 需要实际跨类群比较证据，0467 暂登记来源身份，0690 需要独立交付定义。 |

这些是对原需求的处置提案，包含后续可能拆成多个记录的条目。当前正式数据类型准入为零，A/E 分类及 G2 状态仍按已审查基线。 [语义对账](../../../01_research/phase_05/specialist/semantic_adjudications.psv) · [项目状态](../../../PROJECT_STATUS.md)

## 已明确的关键边界

- **临床病例、筛查和参考标准。** DREQ-0283、0284、0324、0340、0345 采用独立的诊断确认状态、观察结果、影像层级及参考来源。筛查阳性不会覆盖临床确诊状态，待评估检测也不能充当自身的独立参考。 [FHIR Condition](https://hl7.org/fhir/R4/condition-definitions.html#Condition.verificationStatus) · [FHIR DiagnosticReport](https://hl7.org/fhir/R4/diagnosticreport-definitions.html#DiagnosticReport.result)
- **临床结局和监测。** DREQ-0278、0279 以病例治疗线区分分期、实际治疗、响应、复发与生存。DREQ-0347、0350 将发病者、报告时点和受风险人群或人时分别登记。 [NCI 癌症分期](https://www.cancer.gov/about-cancer/diagnosis-staging/staging) · [ICH E9(R1)](https://database.ich.org/sites/default/files/E9-R1_Step4_Guideline_2019_1203.pdf) · [CDC 发病及患病口径](https://archive.cdc.gov/www_cdc_gov/csels/dsepd/ss1978/lesson3/section2.html)
- **药物作用、药代和安全。** DREQ-0639 的结合亲和力保留量值种类、限定符和单位，0640 是有方向及证据的作用关系。0645、0647 分别记录生物样本的浓度读数、估计参数或模型诊断。0649 的报告不能用于直接推定人群发生率，0650 须有实际用药与风险时间窗。药品稳定性 0658 保留批次、储存条件、时点和性质测量。 [ChEMBL 活性模式](https://www.ebi.ac.uk/chembl/api/data/activity/schema.json) · [ICH M10](https://database.ich.org/sites/default/files/M10_Guideline_Step4_2022_0524.pdf) · [FDA 不良事件说明](https://open.fda.gov/apis/drug/event/) · [ICH Q1A(R2)](https://database.ich.org/sites/default/files/Q1A%28R2%29%20Guideline.pdf)
- **农业、食品和免疫。** DREQ-0392 以试验观察单元按材料、环境和表型建立连接。DREQ-0672、0673 分别记录背景菌群组成与有危害判据的污染监测。DREQ-0582、0583 分离受体身份、群体多样性和识别证据。 [MIAPPE 原论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7317793/) · [FDA 食品追溯规则](https://www.fda.gov/food/food-safety-modernization-act-fsma/fsma-final-rule-requirements-additional-traceability-records-certain-foods) · [IMGT](https://www.imgt.org/)
- **方法评价。** DREQ-0548、0549 的任务和评分具有独立来源，0550、0553 应提供独立运行证据。科研任务题录不足以证明调用事件。DREQ-0552 的工作流规范保留为元数据。 [LAB-Bench](https://arxiv.org/abs/2407.10362) · [Workflow Run RO-Crate](https://www.researchobject.org/workflow-run-crate/)

下一轮优先补齐 449 项仍待核定的专项证据，按处置提案复审范围相近的候选。完成独立科学审查后再决定正式数据类型准入及后续编码。 [原证解释](../../../07_evidence/phase_05_specialist/interpreted_fields.psv)
