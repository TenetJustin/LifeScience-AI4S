# 14.01 动物福利结果的局部覆盖复核

固定基线为 `189c36aead0c1144cc37990d8d80852997cb765a`，候选版本为 `m1-draft.1`。上轮已确认 ANZSRC 300306 为动物福利科目，两轨 A08.05.03 和 E04.03.01.02 均在组合生产主题内提供入口。本轮补到一篇有实际群体观察结果的固定公开论文。该证据拓展了这两个候选入口的局部适用范围，第 168 条既有条件关系和原组合叶仍保留。[上轮缺口](../discipline_coverage_boundary_next/review.json) · [本轮结构化裁决](review.json) · [现行关系](../../../02_taxonomy/m1/crosswalk.json)

## 实证边界

| 交付对象 | 本轮证到的观察和作用 |
| --- | --- |
| **Frontiers in Animal Science，2026-04-17，DOI 10.3389/fanim.2026.1807554** | 出版者 citation 和 Crossref 记录核到同一发表作品，摘要明确在纵向群体观察后报告行为评分随时间变化。可作为组合福利主题的局部结果证据。该结果的观察层次是群体及时间，群体评分属于观察性指标，无法单凭此断言任何个体状态、因果关系或具体照护成效。独立数据发行尚未核实。[出版者题录定位](https://www.frontiersin.org/journals/animal-science/articles/10.3389/fanim.2026.1807554/abstract) · [发行 DOI 与摘要登记](https://api.crossref.org/works/10.3389/fanim.2026.1807554) |
| **UK Animal Welfare Committee** | 官方公页确认咨询角色，可支持治理或参考发现。机构职责和咨询产出不能证明发生了动物状态观察或取得福利结果。[官方职责](https://www.gov.uk/government/groups/animal-welfare-committee-awc) |
| **USDA NASS Milk Production，2026-11-20** | 指定期次与官方系列说明提供生产量、数量和生产率的统计入口。即使涉及相同研究对象，统计生产结果与评价上述福利相关行为的观测对象和目的仍各自记录。[指定一期](https://esmis.nal.usda.gov/publication/milk-production/2026-11-20) · [统计系列说明](https://esmis.nal.usda.gov/publication/milk-production) |
| **自然群体运动对照 v6** | 既有科学复核定位到群体行为活动的直接交付。行为研究仍按观察的交付角色编目，可以作为福利研究的背景，但没有福利目的、指向结果或观测层级证据时不作福利结果。对照不依赖物种名称。[既有宏观行为定位](../../../02_taxonomy/science_review/g2_batch34/review.json) |

本轮从「组合入口有名称、实际福利观察待证」推进到「一篇固定群体观察发表有结果级支持」。同一 ANZSRC 科目在 A/E 下的完整覆盖、其他观察层级、实际独立发行及权利证据仍待查，不能由单一群体发表推出整体分类充分性。[权威科目原表](../discipline_coverage_boundary_next/source_receipts.json) · [逐案边界](review.json)

## 执行与复跑

五个公开 metadata 入口均返回 HTTP 200。Frontiers 摘要路由指向全文页，客户端仅读取响应的前 65,536 字节以核对题录元标签，回执明确哈希只覆盖该前缀；研究结果角色来自出版者存档摘要。所有正文、实际数据和个人或位置记录均未保存或提取。4 个真实对照和 10 个影子案例通过离线复跑。第 168 条、14.01 主控状态和 G2 均保留。[回执及哈希范围](source_receipts.json) · [定点获取程序](capture_scope.py) · [实际核验](verification.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/discipline_welfare_scope_next/verify.py \
  | cmp - 11_validation/audit_reports/discipline_welfare_scope_next/verification.json
```
