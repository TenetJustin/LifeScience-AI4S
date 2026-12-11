# 一级范围的第三批联合审查

固定基线 e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4。继承前两批 13 个节点的 32 项候选字段。本轮补上 A02、A03、A13、A14 的有限证据，已进入候选预览的一级节点累计 17 个节点、42 项候选字段，另 5 个仍待同类复核。历轮预览、早期草案、当前值和候选各有原始位置。 [本轮预览](verification.json) · [上一轮预览](../first_level_scope_extension_next/verification.json)

| 范围 | 已核证特点 |
| --- | --- |
| A02、A13 | 生物分子研究、化学参考词、具体产品登记、药物报告监测及实际临床结局分别核查。E 轨药学位置仅作参见。 [分子与药学原证](../molecular_and_therapeutic_boundaries_next/README.md) |
| A03 | 发育形态、同一器官的功能变化、独立临床诊断和方法评分各有直接科学对象。 [发育与组织原证](../g2_batch42/README.md) |
| A14 | 食物身份、成分与质量标准按实际材料和单位核对。产出、专业食品结果与就医结局继续依直接交付判定。E04.06 只作位置参见。 [食品范围原证](../../../11_validation/audit_reports/food_top_level_boundaries_next/README.md) |

复跑读取固定主树与两批历史预览，核对候选前值及早期未采纳草案，拒绝同位覆盖、过期前值及越界字段。新范围仅是科学审查候选；正树、正式编码及 G2 仍待验收。

    set -o pipefail
    p=02_taxonomy/science_review/first_level_scope_third_review_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
