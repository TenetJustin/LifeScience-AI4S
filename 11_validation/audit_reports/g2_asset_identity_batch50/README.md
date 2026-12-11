# M1-SCI-03 · GeoLifeCLEF 2024 组织者论文与观测发行

基于 `26f466fca40191530dc3278aa56ec75e5f17c841`，复核 M1 P03-18 和 G2-B1-05 的独立出现记录缺口。第 11 批已登记赛方目录、评测和出现记录的候选归类。本轮补核组织者论文的具体存档版本与权利，并检验现有公开题录能否定位赛事实际使用的独立观测发行。 [G2 裁定](../../../02_taxonomy/science_review/g2_batch1/adjudications.json) · [第 11 批](../g2_asset_identity_batch11/README.md) · [本轮裁定](review.json)

## 固定版次与适用权利

- 正式会议论文列在 CEUR 第 3740 卷 `paper-186.pdf`，匿名 HEAD 返回 200，响应头报告 16,954,853 字节。HAL 返回同题会议文献 `hal-04720817v1`，登记论文出版日 2024-09-09，档案释放日 2024-10-04，并声明 CC BY 4.0。CEUR 第 3740 卷亦声明作者持有单篇版权，编辑持有卷册版权，卷册及论文按 CC BY 4.0 发布。仅核到文献身份和相应权利，两个载体文件字节等价与赛事数据许可仍待独立证据。 [CEUR 卷册目录](https://ceur-ws.org/Vol-3740/) · [HAL v1](https://hal.inrae.fr/hal-04720817v1)
- 赛方称 PO 训练材料汇集 GBIF 多份来源的数据。主办方页面未给出可定位的 GBIF 下载 DOI，GBIF 目录对 `GeoLifeCLEF` 返回 0 条。DataCite 标题 `GeoLifeCLEF 2024` 命中 1 条，登记为参赛预印本 `10.48550/arxiv.2407.06326`。两次定点检索的范围只支持当前登记排除。比赛目录时间、论文版本和署名许可均不足以绑定某一独立观测版本或赛事使用的上游记录。 [赛方发布页](https://www.imageclef.org/node/317) · [注册回执](source_receipts.json)
- PA 样方数据与遥感、环境预测变量保留各自的赛事角色。竞赛成品保留 A10.04.02 / E06.03.01.02，独立出现记录候选保留 A06.03.03 / E02.02.01.03。待赛方提供可固定的来源或下载标识、范围和条款，再审查其赛事血缘与权限。 [原结构化裁定](../g2_asset_identity_batch11/review.json) · [本轮裁定](review.json)

## 执行与阻塞

2026-12-11 北京时间执行 8 条固定请求，6 次 HTTP 200，GBIF 官网用户条款 403，既有 Kaggle API 匿名 HEAD 404。第 11 批同端点曾返回匿名 GET 401，方法和采集时刻不同，两个状态分别保留。初探的 DBLP 公共索引只返回 HTTP 202 HTML，未作为题录证据。文件请求仅用 HEAD，未读论文正文、实际观测记录、位置或赛事数据，未提交账户或表格。G2 和 G3 仍开放。 [请求回执](source_receipts.json) · [实跑验证](verification.json)

可在仓库根目录复跑。第一条打到当前公共题录，结果和在线哈希随上游变更。后两条使用固定回执和 Git 基线，不访问网络。 [收集程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch50/collect.py > /tmp/geolifeclef_batch50_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch50/verify.py > /tmp/geolifeclef_batch50_verify.json
cmp /tmp/geolifeclef_batch50_verify.json 11_validation/audit_reports/g2_asset_identity_batch50/verification.json
```
