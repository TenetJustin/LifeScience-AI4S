# M1 实验与预测关联校验修订

原始 `verification.json` 对应固定提交 `a43124bd50640c6975553c278853c1aa532300f5`。历史报告和回执继续保存。新增规则作用于 M1 候选验证器，Phase 07-A `0.1.0` 的原验证器及 Schema 保持原版。 [原始审计](README.md) · [修订后测试记录](verification_revision.json)

| 校验 | 判定范围 |
| --- | --- |
| `experiment_reference_conflict` | 数据集的直接 `measured_in` 边指向科学实体中的一项实验，且显式 `experiment_id` 也解析为有效实验。两处记录必须相同。单独的样本或采样事件上下文仍按现有规则检查，其他关系谓词采用各自的上下文。 |
| `prediction_model_conflict` | `predicts` 的主体明确为单一 `ai_prediction` 产物。其显式 `generated_by` 指向列有该产物为输出的计算活动，所有已声明的生成活动均可解析并列明模型输入，却都缺该陈述中的模型。生成活动的一项输入与陈述模型相符即可。混合或未知来源、生产活动未证、输入未解析或模型未登记时保留未定。 |

这两项诊断用于发现已登记关系的矛盾，实际使用的模型、各输入的角色及追溯完整度仍依具体来源核验。训练与评测的运行 ID、可辨识的数据版本和分割边界、确切输入角色仍待结构化与验证，07.13 保持部分完成。G2、G3 开放。 [ISA Assay](https://isa-specs.readthedocs.io/en/latest/isamodel.html#assay) · [PROV-O 限定使用](https://www.w3.org/TR/prov-o/#qualifiedUsage)

在仓库根目录离线执行。历史复验从 Git 读取固定提交所需文件到临时目录，现有 checkout 及历史回执无需改动。Python 依赖沿用 Phase 07-A。

```bash
python -B 11_validation/audit_reports/metadata_entity_relations_next/verify_historical.py
python -B 11_validation/audit_reports/metadata_entity_relations_next/verify_revision.py | diff -u 11_validation/audit_reports/metadata_entity_relations_next/verification_revision.json -
python -B 01_research/phase_07a/m1/test_classification.py
```
