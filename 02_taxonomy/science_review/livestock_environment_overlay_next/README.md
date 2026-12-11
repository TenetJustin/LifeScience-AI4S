# 畜牧水环境的 A/E 联合候选预览

固定基线 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef`。沿用已有联合预览，把第 55 批的 12 个候选字段与原有 89 个字段在内存中合并复跑。第 56 批独立反例把两个末级收录字段收紧，原提案和补充条件均保留。两轨受影响的 5 个节点、祖先路径、字段原值及排除条件均可复查。正式主树和第 176–178 条关系维持原案。 [前序联合预览](../combined_scoped_preview/README.md) · [第 55 批提案原证](../g2_batch55/README.md) · [候选补丁](candidate_patch.json)

本轮路由要求同时核验已有地表水受体观测、明确的生产研究问题以及生产变量与受体结果的共同分析。牧草覆盖或混合流域的已有研究支持水环境观测与关联的局部证据。动物生产问题的独立证据仍需确认，土壤与空气继续待核。 [独立受体反例](../g2_batch56/README.md)

资源统计各按原有科学范围复核。A08.04.03 是资源、持续性及管理策略的综合评价，E04.05.02 以生产系统优化为对象。仅有固定取水用量，无法证明两项范围。福利、自然生态与混合交付保留各自的审查路径。 [农业资源原对照](../../../11_validation/audit_reports/level_two_agricultural_systems_next/README.md) · [固定用水发行](../../../11_validation/audit_reports/g2_asset_identity_batch51/README.md)

12 项路由用例、过期原值及同位冲突均独立复跑。101 个候选字段已在预览中验证，活跃树应用为零，无新增代码、映射批准或关卡签核。 [机器回执](verification.json)

```sh
set -o pipefail
review=02_taxonomy/science_review/livestock_environment_overlay_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
python -B "$review/verify.py" --patch | cmp - "$review/candidate_patch.json"
```
