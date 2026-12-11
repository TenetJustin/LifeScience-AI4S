# M1-SCI-03 · 动物福利群体观察论文的正式版本和许可

基于 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef`，为 ANZSRC 300306 已登记的观察案例补核版本和使用条款。原审查已确认群体和时间层面的福利相关观察。本轮检查该发表作品的版权对象，并定点核实预印本与独立数据的登记关系。 [前轮科学审查](../discipline_welfare_scope_next/README.md) · [本轮结构化裁定](review.json)

## 正式发表件和独立资产边界

- Frontiers 的注册记录标为 *Frontiers in Animal Science* 第 7 卷，文章号 `1807554`，2026-04-17 在线出版。`10.3389/fanim.2026.1807554` 的许可证登记为 CC BY 4.0，自同日适用于正式发表版本（VOR）。DOI 严格 HEAD 返回 302 指向出版者，摘要路径严格 HEAD 返回 301 指向正式全文路径，正式全文路径 HEAD 返回 200。没有跟随跳转获取正文。 [Crossref 题录和许可](https://api.crossref.org/works/10.3389/fanim.2026.1807554) · [出版者题录入口](https://www.frontiersin.org/journals/animal-science/articles/10.3389/fanim.2026.1807554/abstract)
- Frontiers 通用政策要求数据可用性声明，列举随文或补充材料提供以及有访问限制的情况，并讨论持久标识。此篇实际声明、独立数据标识、版本以及数据使用许可均待证。论文正式发表版本的许可不能用作一个未定位数据资产的文件许可。 [出版者数据政策](https://www.frontiersin.org/guidelines/policies-and-publication-ethics) · [政策回执](source_receipts.json)
- Crossref 未列关系、替代或更新记录。DataCite 分别以文章 DOI、DOI URL 和原题名短语定点查询，各 0 条。登记检索仅说明这次查询的返回，其他分发渠道、预印本或数据仍可能存在。A08.05.03 / E04.03.01.02 和第 168 条条件关系保持。原论文仅支持聚合后的观察层级，个体结局、因果关系与整个科目覆盖另需证据。 [查询回执](source_receipts.json) · [前轮正式候选裁定](../discipline_welfare_scope_next/review.json)

## 运行记录和复跑

2026-12-11 北京时间，固定请求为 6 次 HTTP 200、1 次 301、1 次 302 和 1 次读取超时。初探时 Europe PMC 的精确 DOI 检索曾返回 200 和 0 条，固定回执及一次独立重试均读取超时，故其初探结果未计入证据裁定。初探的 Crossmark HEAD 返回 405，备用引文路径 HEAD 返回 404。保留可直接查证的出版者登记与 DataCite 检索，没有获取研究文章或补充正文、数据、实验方法或地点。G2、G3 继续开放。 [固定回执](source_receipts.json) · [实际重试](europe_pmc_retry.json) · [实跑验证](verification.json)

在仓库根目录运行。第一条重新获取当前在线公共题录，其状态和哈希可能变化。后两条使用固定基线和已保存回执离线复验。 [按固定来源取证](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch52/collect.py > /tmp/welfare_batch52_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch52/verify.py > /tmp/welfare_batch52_verify.json
cmp /tmp/welfare_batch52_verify.json 11_validation/audit_reports/g2_asset_identity_batch52/verification.json
```
