# 一级字段候选的第二批联合预览

以固定提交 a691ee78eeceeec18eac2111050a41e596e02d50 的 22 个根下节点为基线。承接前轮 6 个节点和 14 个字段，本轮加入 7 个节点及 18 个字段。合计 13 个节点的 32 项候选字段可回放，另 9 个节点在一级范围队列保留。 [本轮机器预览](verification.json) · [上一轮机器预览](../first_level_scope_projection_next/verification.json)

| 范围 | 科学复核内容 |
| --- | --- |
| A00、A05、E00 | 逐轨核对共同科研用途的跨域必要性，验证目录系列与不可拆交付的差异。植物整体、器官观察和生物体比较按实际结果和观测单位复核，遥感聚合信号保持其独立角色。 [跨域与比较生物学原证](../composite_and_organism_boundaries_next/README.md) |
| A08、E04 | 官方农产、畜产、林产和渔产统计与自然野鸟指数分开。两轨的食品范围差异分别留存，食品自身边界仍待独立复核。 [生产范围复核](../g2_batch41/README.md) |
| A10、E06 | 科研方法、工作流和独立评测按交付的直接科学目的审查。用于供测的观测资料与独立评分各有边界，只有通用技术流程的资料仍需生命科学明确用途。 [方法学范围复核](../../../11_validation/audit_reports/methods_top_level_boundaries_next/README.md) |

每个新字段提供当前前值、早期未采纳候选、审查分组和拟议值。三组原证和复跑回执保存摘要。冲突检查阻止同位重复、已审范围覆盖和前值过期。候选预览未改变正式分类，G2 仍待科学验收。

    set -o pipefail
    p=02_taxonomy/science_review/first_level_scope_extension_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
