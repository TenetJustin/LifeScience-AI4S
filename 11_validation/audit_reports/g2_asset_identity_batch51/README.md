# M1-SCI-03 · USGS 2015 畜牧用水统计发行与报告

基于 `189c36aead0c1144cc37990d8d80852997cb765a`，为 ANZSRC 300307 已登记的 USGS 畜牧用水反例补证。固定研究对象是包含畜牧类别的汇总用水估计。前轮现行候选按农田环境过程定义，本轮保留其 A/E 路径和覆盖缺口。 [前轮 300307 裁定](../discipline_coverage_boundary_next/README.md) · [本轮裁定](review.json)

## 发行身份与使用条件

- USGS 官方数据发布页为 DOI `10.5066/F7TB15V5` 登记 v1.0 于 **2017-09-28** 首发，v2.0 于 **2018-06-19** 修订。参考年为 2015，数据属行政汇总用量估算。USGS 注明 v1.0 按请求提供。DataCite 标明 2017 为登记发行年，`version` 字段为空。USGS 发布页的引文信息另列 2020。分别记录参考年、首发、修订、登记年和引文年，保留两处年份差异。 [USGS 发布版本说明](https://www.usgs.gov/data/estimated-use-water-united-states-county-level-data-2015) · [DataCite 数据登记](https://api.datacite.org/dois/10.5066/f7tb15v5)
- DataCite 为登记数据集标注 CC0 1.0，指向 ScienceBase 的对象入口。该入口匿名 HEAD 403，当前执行尚无法核对 v2.0 的具体分发文件、文件级条款、实测摘要和内部结构。CC0 记录支持这个登记对象的权利口径，v1 请求条件和 v2 实际文件级复用范围仍需对应证据。 [ScienceBase 发行定位](https://www.sciencebase.gov/catalog/item/get/5af3311be4b0da30c1b245d8) · [取证回执](source_receipts.json)
- Circular 1441 是 2018 年发布的独立报告，DOI 为 `10.3133/cir1441`。Crossref 登记报告 `is-supplemented-by` 此数据 DOI，DataCite 反向登记 `IsCitedBy`。两个注册关系分别保留，不将数据权利转给报告。PDF 指针的匿名 HEAD 为 403，未获取报告正文。 [USGS 报告题录](https://www.usgs.gov/publications/estimated-use-water-united-states-2015) · [Crossref 登记](https://api.crossref.org/works/10.3133/cir1441)

统计资产直接支持动物生产资源用量角色。行政汇总值无法验证水质、生态或其他环境响应，亦不足以证明因果关系。300307 的直接环境结果应由自己的固定观测发行承担。A08.04.02 和 E04.05.01.02 仍保留原范围。 [结构化裁定](review.json)

## 执行与复跑

2026-12-11 北京时间，固定取证共 6 条请求，4 次 HTTP 200，ScienceBase 入口与报告 PDF HEAD 各 1 次 HTTP 403。初探中 Crossref 曾返回 429，后续同一端点恢复 200。ScienceBase 元数据格式 URL 也曾返回 403。两条内容入口都未请求正文，也未保存具体地点、用量值、文件载荷或方法。G2、G3 保持开放。 [回执](source_receipts.json) · [离线核验结果](verification.json)

在仓库根目录执行以下命令。第一条重新获取同一组公开题录，在线端点状态可能变动。后两条以固定基线、结构化审查和已存回执离线重放。 [取证程序](collect.py) · [离线核验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch51/collect.py > /tmp/usgs_water_batch51_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch51/verify.py > /tmp/usgs_water_batch51_verify.json
cmp /tmp/usgs_water_batch51_verify.json 11_validation/audit_reports/g2_asset_identity_batch51/verification.json
```
