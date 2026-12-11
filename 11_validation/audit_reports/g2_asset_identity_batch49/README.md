# M1-SCI-03 · P03-27 TRY v7 发行身份与引证边界

本轮基于 `fc99630987634cde8421dadf2c292d9a768bb81d`。延续第 10 批对 TRY v7 发行公告与保管者条款的核验，集中检查官网引证 DOI、登记记录的对象类型与特定导出的可识别性。保留原候选 A06.01.03 / E02.01.01.03。 [M1 压力案例](../../../02_taxonomy/m1/stress_review.json) · [第 10 批](../g2_asset_identity_batch10/README.md) · [本轮裁定](review.json)

## 发行、论文与权利

- TRY 首页登记 v7 于 **2026-09-04** 发布，同一页面链接 `10.1111/gcb.14904`。Crossref 将该 DOI 标为期刊论文，2019-12-31 在线出版，编入 *Global Change Biology* 2020 年 1 月第 26 卷第 1 期 119–188 页。其 CC BY 4.0 许可登记针对论文正式发表版本。保存论文 DOI 与 v7 发行标识为不同关系。 [TRY 公告](https://www.try-db.org/TryWeb/Home.php) · [Crossref 登记](https://api.crossref.org/works/10.1111/gcb.14904)
- 2026-12-11，DataCite 对项目全名的标题检索返回 5 条记录，类型为 `JournalArticle`、`Text` 或 `Other`。加入 `Dataset` 类型或 `Version 7` 标题限制时各返回 0 条。ETH Zurich 项的登记类型为 `Text`，具体为 `Journal Article`，其 CC BY 4.0 属于该登记记录。三次未证实标识诊断返回 404，只排除该次探查路径指向已经核实的发布。更完整的登记或其他分发渠道仍可能存在。 [DataCite 结果与诊断回执](source_receipts.json)
- 申请入口与补充档案目录均响应 200，知识产权指南的 HEAD 响应 200。沿用第 10 批已核条款，公开记录默认 CC BY 4.0，受限或者禁运记录按保管者条件办理。尚缺指定 v7 导出的发行标识、文件级清单、内容范围与条目权利。全部记录无条件开放、可再分发或可用于训练等主张均缺少当前证据。 [申请入口](https://www.try-db.org/TryWeb/Prop0.php) · [补充档案](https://www.try-db.org/TryWeb/Data.php) · [知识产权指南](https://www.try-db.org/TryWeb/TRY_Intellectual_Property_Guidelines.pdf)

跨类群性状记录支撑既有分类候选。尚未核验具体导出记录的观测上下文、计算字段或实验设计，生理机制与因果主张仍需独立证据。正式准入、G2、G3 维持开放。 [本轮裁定](review.json)

## 执行日志与复跑

2026-12-11 初探时 TRY 首页、申请入口和补充档案曾返回 503，同日的知识产权指南 HEAD 也曾返回 503。08:18（北京时间）的固定请求获 8 次 200 和 3 次 404。随后单独重查首页又返回 503。503 反馈发生在本执行环境，原因未验证，固定成功回执按实际获包保留。只保存公共题录字段、状态、接收内容长度与元数据响应哈希。没有获取论文、PDF、数据文件或目标性状记录，没有提交账户及申请表。 [固定回执](source_receipts.json)

在仓库根目录运行以下命令。第一条用当前网络生成供人工比较的公共题录回执，服务器状态、响应正文哈希和在线题录结果可能随后更新。后两条使用提交内记录进行离线检查。 [固定收集程序](collect.py) · [离线校验](verify.py) · [实跑结果](verification.json)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch49/collect.py > /tmp/try_batch49_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch49/verify.py > /tmp/try_batch49_verify.json
cmp /tmp/try_batch49_verify.json 11_validation/audit_reports/g2_asset_identity_batch49/verification.json
```
