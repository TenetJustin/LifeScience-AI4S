# 一级定义与排除分离预览

本轮从固定提交 07cb124ce765d277cece1598f916a35cef514774 的 22 个根下候选节点起算。选定三组有直接证据的边界，联合复跑 6 个节点的 14 个提议字段。每个字段保留当前前值、尚未采纳的早期草案、独立审查来源与本轮候选值。其余 16 个根下节点保留待核。 [逐字段预览及复跑回执](verification.json) · [前轮根级字段审计](../linked_scope_reconciliation_next/README.md)

| 范围 | 已核内容 |
| --- | --- |
| A04 与 E01 | 自然生理、个体或有界群体动作、独立跟踪评测及聚合生态图件分别审查。E01 其他既有子域继续保留其原范围。 [生理及行为原证](../g2_batch40/README.md) |
| A06 与 E02 | 直接生物多样性及生态结果与生产、设施或模型表现分别核证。生态量的推定保留推导方法。 [生态范围原证](../../../11_validation/audit_reports/ecology_top_level_boundaries_next/README.md) |
| A07 与 E03 | 临床疾病与服务、人群指标及药物物质分开核对。两轨对药学研究的一级归属依各自范围。 [医学健康范围原证](../health_top_level_boundaries_next/README.md) |

脚本核对历史主树、早期未采纳提案和三组候选回执的基线。重复字段提议、过期原值及超范围修改均在合成负例中被拒绝。本轮有 6 个一级节点的审查候选，正式树和 G2 仍待科学验收。

    set -o pipefail
    p=02_taxonomy/science_review/first_level_scope_projection_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
