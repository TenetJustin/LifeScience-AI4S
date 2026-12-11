# 12.08 科研 Agent 的工具、工作流与实验过程数据

以 `84eaf727bad9cda65232a0d6c3aee89d8f3a2bd4` 为基线，研究公开科学目录的只读查询以及外部生态研究过程的公开题录。交付可审查的记录剖面、原证和本地回放。建议按代表场景验收 12.08 的研究设计。实际执行能力、权限、科学结果、训练集准入和关卡签核分别留待核验。 [Phase 12 研究基线](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

## 记录和角色

| 对象 | 最低记录及审查边界 |
| --- | --- |
| 工具与工作计划 | 工具保留标识、版本和描述摘要。计划保留标识、版本、步骤、依赖和摘要。计划描述意图，实际运行记录引用所用计划并给实际发生的步骤单独标识。保留未观察步骤、空结果和错误的不同状态。 [W3C PROV-DM Activity Association](https://www.w3.org/TR/2013/REC-prov-dm-20130430/#concept-association) · [Workflow Run RO-Crate 0.6](https://www.researchobject.org/workflow-run-crate/profiles/0.6/workflow_run_crate/#overview) |
| 一次实际步骤的记录 | 记录其工作流运行、计划步骤、动作、工具版本、发生时间、结果及回执，将输入与输出分别绑定到固定发行、摘要、记录内指针及来源角色。只读目录响应记为题录来源。工具返回题录可佐证记录存在。独立的科学结论还需相应的原证和科学复核。 [Provenance Run RO-Crate 0.6](https://www.researchobject.org/workflow-run-crate/profiles/0.6/provenance_run_crate/#overview) · [W3C PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom) · [Crossref 元数据说明](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) |
| 权限、用户同意与人工审查 | 分别留存同用途、同工作区、同责任主体、同计划、同快照和实际动作的权限证据。用户供给的查询范围依来源登记核对同意。人工事前批准绑定计划摘要，事后纳入审查绑定轨迹摘要并核查时点和审查角色。主体、范围、有效期或版本出现偏差时暂停对应判断。 [11.13 合规准入](../compliance_checklist_next/README.md) · [NIST AI RMF GOVERN 3.2](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=28) · [NIST AI RMF MAP 3.5](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=32) |
| 外部实验过程题录 | 记录外部事件标识、原文位置和角色证据，区分预定计划、文献报告的活动和对该事件的派生摘要。派生摘要保存经核对的源事件标识。研究所用的外部事件信息仅为题录。科学测量结果须另按适用证据和权限审查。 [TDWG Darwin Core eventID](https://dwc.tdwg.org/terms/#eventID) · [TDWG Darwin Core parentEventID](https://dwc.tdwg.org/terms/#parentEventID) |

## 证据边界及后续验证

公开题录按授权范围保存最小字段。时间和作用域经过确认才使用证据。字段清单缺失、同版来源无法对应或实际结果未知时保留待证。出现明确越权、非摘要字段、未来来源或把外部实验计划当成 Agent 实际动作时阻断下游用途并保留原因。错误或空结果具备回执且明确弃答时，其日志可提交审查。摘要用于一致性校验，数据最小化、权限核对及保管另行执行。 [12.13 加工溯源](../processing_lineage_next/README.md)

后续评测按研究任务和工作流族分组。同源快照或派生记录在相关泛化设置下作为同组。分别报告有资格判定的科学题录引证、权限复核、可复跑轨迹和应弃答场景的分母，缺少证据的分母保持未知。独立评测须冻结来源和截止时点，并审核可见答案及历史接触。真实独立性、日志隐私和保留期限仍需要试点确认。 [12.07 科研证据与 RAG](../scientific_retrieval_organization_next/README.md) · [12.09 泄漏风险](../ai_leakage_research_next/README.md) · [12.10 划分原则](../split_design_next/README.md)

## 执行记录与复跑

- [`record_policy.json`](record_policy.json) 记录机器可读的角色、范围、最低键、状态、候选指标与证据。它只描述待审核数据。
- [`source_receipts.json`](source_receipts.json) 保存七份官方资料的原始 URL、最终 URL、获取时间、状态码、正文长度、SHA-256、版本和精确定位。用于查找 RO-Crate 版本的两个动态页面回执另存。所用文档均成功取得，正文锚点已核对，固定版 RO-Crate 取 0.6，12.13 的 0.5 证据原样保留。
- [`verify.py`](verify.py) 与 [`verification.json`](verification.json) 保存 40 项合成回放。19 项符合待证预期，15 项符合阻断预期，4 项为完整候选轨迹，2 项为有回执的弃答。用例覆盖错误工具版本、同摘要跨发布、事后回填事前批准、范围变化、用户同意的来源标记、篡改后沿用历史审查、输入时点、论文事件错配和题录充当科学结果。

从仓库根目录复跑。运行只比较本地合成记录和固定回执，无第三方 Python 依赖。

```bash
set -o pipefail
report_dir=11_validation/audit_reports/scientific_agent_data_next
python -B "$report_dir/verify.py" | cmp "$report_dir/verification.json" -
```

实际检查仅访问官方公开文档，未调用科研工具或目录 API，未读取数据载荷，未操作实验，未向外传送日志，未训练或部署。所有批准记录均为合成夹具中的状态，项目 G2 和 G3 保持开放。
