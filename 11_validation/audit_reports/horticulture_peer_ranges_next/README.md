# 园艺生产、品质与采后相邻范围复核

固定基线为 `522949b5f52a1d10c98dbf1425697962caf42350`，候选版本为 `m1-draft.1`。复核第 162 条园艺生理映射的相邻第 163 条 A08.02.03／E04.02.01.04。两轨中的这些节点分别与第 162 条共用本轨父级。生产、品质和采后在此指需要分别核对的观测对象或主要结果。保留现有节点、条件映射及第 162 条的既有结论。[现行跨表](../../../02_taxonomy/m1/crosswalk.json) · [机器可读审查](review.json)

| 相邻范围 | 原证和判断 |
| --- | --- |
| 园艺生产 | USDA NASS *Vegetables Annual Summary* 的 2025-02-12 发行题录可回查。官方系列明确交付蔬菜生产、使用、价值、种植和收获面积及单位面积产量。这里证到生产统计范围。蔬菜品名与园艺专题生理、质量形成及采后生物变化之间仍须另证。[指定发行](https://esmis.nal.usda.gov/publication/vegetables-annual-summary/2025-02-12) · [官方系列说明](https://esmis.nal.usda.gov/publication/vegetables-annual-summary) |
| 园艺品质 | USDA AMS 番茄等级页证实商品评价规则。将等级名称与特定商品并列可以显示规范语境；需要具体可回查对象及其直接质量记录，才支持作为实际品质观察。本轮保持标准参见。[官方等级规范](https://www.ams.usda.gov/grades-standards/tomato-grades-and-standards) |
| 采后资料 | USDA NASS *Potato Stocks* 的 2025-12-17 发行题录已定位。官方系列说明的直接库存交付是特定时点的贮存量，另提及损耗统计。题录没有证实该固定期的具体损耗字段或同一对象的品质变化记录。库存时点和调查频率不足以重建生物变化。[指定发行](https://esmis.nal.usda.gov/publication/potato-stocks/2025-12-17-0) · [官方系列说明](https://esmis.nal.usda.gov/publication/potato-stocks) |

ANZSRC 2020 文件 Contents A4 标注 2025 年 10 月 24 日发布。Table 3 B91/C91 和 Table 4 D18 定位 3008 园艺生产及科学，E18 将食品科学列入 3006。三个既有 3008 关系保留为 `related`。组级标准不能代替真实资料所辖的观测角色或给两个项目端点加等价判定。[ABS 原表](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [实际标准回执](source_receipts.json)

## 实际执行及待核

六个成功的官方元数据回执包含两份固定期题录、两个系列描述、品级规范和标准工作簿。猜测的两个期次地址返回 404，已通过官方系列定位实际期次。仅取题录、网页规则及标准原表，未打开任何报告分发数据文件。确定了生产、库存与规则三个不同公开角色。12 个合成案例补充检验有证和缺证的品质或采后变化、混杂主要结果、同一对象关联及邻域食品角色。真实品质观察、固定发行内的采后变化与对照范围仍待证，历史条件映射及 G2 保持开放。[获取脚本](capture_scope.py) · [来源状态与哈希](source_receipts.json) · [复验结果](verification.json)

在仓库根目录运行以下命令可离线复验。

```bash
set -o pipefail
python -B 11_validation/audit_reports/horticulture_peer_ranges_next/verify.py \
  | cmp - 11_validation/audit_reports/horticulture_peer_ranges_next/verification.json
```
