# 14.01 国家食品供应与住户购买汇总的覆盖复核

固定基线 `db7de5532c463cc47d5a8c5e5722845a694636cd`，候选版本 `m1-draft.1`。本轮定点核对宏观食品供应与住户购买，占的是两种不同的统计对象。取同一官方发布机构的两个固定出版物及其中具体表或指标做对照，既有农业生产、食品成分和林地覆盖研究继续原范围。[机器可读判定](review.json)

| 已定位的原发布 | 可证的统计对象 |
| --- | --- |
| **United Kingdom Food Security Report 2024，Theme 2**，2024-12-11 发布 | 2.1.1 节 Figure 2.1.1a 明确为 2003–2023 年食品生产与供应比。原文定义以原食品产出的农场交货价值作分子，以供人消费的原食品价值作分母。此处是国家供应核算指标，目录及图题不足以确认直接的农业生产样本、真实住户摄入或食品成分。该章节另引 Family Food 报告，引用关系没有把两个统计口径合并。[Defra 发布章节](https://www.gov.uk/government/statistics/united-kingdom-food-security-report-2024/united-kingdom-food-security-report-2024-theme-2-uk-food-supply-sources) |
| **Family Food FYE 2023**，2024-10-17 发布 | 2.2 节 Table 2.1 明确为住户食品和饮料购买量，报告覆盖 2022 年 4 月至 2023 年 3 月。表采用按人每周的汇总基准，部分商品使用体积或件数，不能共享一个质量单位。该表的发布对象是采购量，仍不能据住户人均量推定某人实际摄入。 [Defra 发布章节](https://www.gov.uk/government/statistics/family-food-fye-2023/family-food-fye-2023) |

当前 A08.04.03、E04.05.02 指向农业生产系统及其结果。A14.01.01、E04.06.01.01 指向食品样本或条目的成分定量与参考。上述四个位置及其父链已定位，尚无证据说明任一邻接叶能完整承载国家供应核算或住户购买。对两轨名称及别名的十个指定词片段未命中专门入口。只记录本次所查范围的显式入口缺口，具体项目分类及正式层级仍待判断，不从标题、共同期间或相互引用自动归并。[现行候选树](../../../02_taxonomy/m1/candidate_nodes.json) · [范围记录](review.json)

## 执行与复跑

两份官方固定网页均返回 HTTP 200。最初尝试的 Family Food 旧形式路径返回 404，官方 FYE 路径已通过。保留 URL、网页首发时间、标题、分节锚点和响应哈希。只读原文定义和表题，未打开统计分发文件、保存实际统计值或获取调查个人资料。两个实际统计角色及 11 个合成作用域案例通过离线复跑。14.01 尚未完成整体覆盖验收，G2 保持开放。[来源回执](source_receipts.json) · [定点获取程序](capture_scope.py) · [实际结果](verification.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/discipline_production_flow_next/verify.py \
  | cmp - 11_validation/audit_reports/discipline_production_flow_next/verification.json
```
