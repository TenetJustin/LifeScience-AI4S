# 12.11 从原始资料到 AI-ready 的加工流程设计

基线为 `325ca9ccb5e7c6c93492fbd4016a48539ad08b6b`。建议验收主计划 **12.11 的流程设计**。共用流程覆盖监督学习、多模态、时空预测及科研文献检索四种剖面。复用 11.13、12.03、12.05、12.09、12.10 的检查，并接受与规范化观测库存匹配的 11.14 质量报告。 [流程定义](workflow_policy.json) · [Phase 12 原方案](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

| 顺序 | 进入条件及产出 |
| --- | --- |
| 1. 权利筛查 | 逐动作绑定资产、发行、组件、目的、主体、执行环境和接收者。取得行为对应的证据和条件；文献索引或嵌入另核其操作授权。拒绝或待证时暂停受影响载荷。 [合规准入](../compliance_checklist_next/README.md) |
| 2. 固定源 | 固定发行、文件清单、字节数、摘要、观察日期和生命周期。源撤回、错版或摘要不符时停止；缺证保留待核。 |
| 3. 规范化 | 保存观测单位、稳定 ID、原始值和单位、文件和记录定位、确定性规则及隔离结果。确定单位转换可在划分前执行；需从数据估计的转换由后续训练分区限定。 |
| 4. 任务关联 | 根据任务确认标签、实际配对、未来目标或文献证据。保留版本、适用范围、不合格项和未知项。 |
| 5. 质量评价 | 用规范化记录的摘要和入选观测 ID 精确绑定质量报告。记录覆盖范围、缺失、分母、科学和权利条件及排除原因。篡改观测或出现未知后须复核受影响结果。 [质量报告](../quality_reporting_next/README.md) |
| 6. 分组与划分 | 以人或样本、场景块、时间窗或文献来源族约束划分。对账观测 ID、源观测、摘要、分组、分区、预测切点和特征可用时点。这样可以发现只保留相同 ID 和分区的错误回执。 [泄漏研究](../ai_leakage_research_next/README.md) · [划分设计](../split_design_next/README.md) |
| 7. 转换准备 | 锁定分区、规则、代码、配置及依赖。按训练集或交叉验证训练折拟合。验证和测试使用冻结变换和各自允许字段。 [数据泄漏说明](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) |
| 8. 打包 | 绑定固定输入、划分和转换定义，提供文件清单及摘要、字段字典、质量报告、用途说明和已扣留材料清单。参考 Croissant 的分发与 RecordSet、RO-Crate 根及上下文描述、BagIt 清单。样例只核对本项目包装清单。 [Croissant 1.0](https://docs.mlcommons.org/croissant/docs/croissant-spec.html) · [RO-Crate 1.2](https://www.researchobject.org/ro-crate/specification/1.2/structure.html) · [RFC 8493 §2.1.3](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1.3) |
| 9. 独立复核 | 独立人员依据冻结清单、输出、提取规则和例外复跑。变更源、权限、输入、划分或规则时，只复用未受影响且仍有证据的检查，待证下游继续暂停。生产试点与关卡另行判定。 |

监督学习保留观察与目标的独立引用、训练标签权利和测试参照。多模态按实际模态对象与科学单位保存配对键、方向、基数、校准和未匹配。时间任务按输入在预测切点的真实可用性、任务预测跨度与间隔审查。检索保留文献族、证据定位和语料边界，评测答案由另一个明确的范围保管。这里登记供 12.13 交接的固定输入发行、文件和摘要、加工活动、代码及字段证据 ID。加工谱系关系由 12.13 单独验证。 [监督标签](../supervised_label_quality_next/README.md) · [多模态对齐](../multimodal_alignment_next/README.md)

五份官方规范和方法文档返回 HTTP 200，另留存两条候选 RO-Crate 路径的实际 404 和恢复位置。32 项合成例通过，另确认原始缺值保留且未入选。反例覆盖权利缺证、错版及撤回、缺摘要、先拟合后切分、错误单位、无效标签和配对、晚到特征、同 ID 同分区却换了来源摘要或组别、测试答案泄漏及独立复跑缺证。用例未使用任何真实数据载荷，未运行模型或办理授权。 [原证回执](source_receipts.json) · [步骤级复验和样例日志](verification.json)

```bash
python -B 11_validation/audit_reports/ai_ready_workflow_next/verify.py | diff -u 11_validation/audit_reports/ai_ready_workflow_next/verification.json -
```

实际试点需固定科学范围、取得全部对应权利、记录已核数据版及试点前批准的阈值、验证真实文件和专业配对，并完成拟合范围、盲测及独立复核。真实 G2、G3 保持开放。
