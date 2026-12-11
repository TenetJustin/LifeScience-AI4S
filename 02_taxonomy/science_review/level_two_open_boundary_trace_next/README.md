# 二级学科群开放边界的局部证据追踪

固定上一轮 20 个开放二级节点，A、E 各十个。本轮将六个节点与新复跑及证据哈希连接。其余十四个节点的状态保留，六个已补证的节点仍开放，正式关闭为零。[原始结构验收](../../../11_validation/audit_reports/phase03_level_two_acceptance_next/README.md) · [追踪回执](verification.json)

| 二级节点 | 本轮实际推进 |
| --- | --- |
| A00.01、E00.01 | 按固定发布的辅助交付、学科覆盖和不可拆共同用途核对候选范围。书目、期刊和术语表可作为出处或参照。 [综合辅助复核](../../../11_validation/audit_reports/auxiliary_cross_track_scope_closure_next/README.md) |
| A05.01、E01.07 | 固定植株物候和多年生植被结构的两个正式发行，分开状态观察、结构和派生气候用途。 [植物观察](../plant_observation_scope_next/README.md) |
| A08.08、E02.03 | 英国官方出版将林地状态、经营产出和碳统计分列。A08.08 提出局部排除措辞，E02.03 保存邻接范围的新增证据。 [森林经营与生态](../g2_batch49/README.md) |

从仓库根目录执行 `python -B 02_taxonomy/science_review/level_two_open_boundary_trace_next/verify.py`，可复验固定节点集合、各回执定位和哈希。叶级观察只支持相应的局部边界；跨级覆盖、排除反例与完整科学范围需要逐项审查。
