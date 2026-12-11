# M1-SCI-03 · INBO 蝶类监测 v1.7 权利复核

基于 `0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52`，复核 DREQ-0234 已登记的 INBO 监测发行 `10.15468/wwrgcd`。原科学审查确认单调查事件内物种观察与计数的候选范围。本轮仅查出版者版本、条款和登记证据，既有科学判断维持。 [G2 第 59 批](../../../02_taxonomy/science_review/g2_batch59/README.md) · [本轮结构化裁定](review.json)

## 权利冲突可追溯至 2021 年

| 冻结版本 | EML 出版日 | 结构化权利 | 摘要权利声明 |
| --- | --- | --- | --- |
| [v1.5](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.5) | 2021-04-15 | CC BY-NC 4.0 | CC0 |
| [v1.6](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.6) | 2022-12-16 | CC BY-NC 4.0 | CC0 |
| [v1.7](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.7) | 2025-10-08 | CC BY-NC 4.0 | CC0 |

三版均在 EML `intellectualRights` 链接 CC BY-NC 4.0，摘要同时写“We have released this dataset to the public domain under a Creative Commons Zero waiver.” 当前不带版本参数的 EML 与冻结 v1.7 响应哈希一致。IPT 固定发布页也同时展示正式许可名和摘要陈述。GBIF 产品目录标 v1.7 和 CC BY-NC 4.0，DataCite 也标 CC BY-NC 4.0，版本字段为空。GBIF 与 DataCite 可见的 2026-12-04 日期属于登记更新，冲突在更早的冻结发行中已存在。 [INBO 固定发布页](https://ipt.inbo.be/resource?r=bms-occurrences&v=1.7) · [GBIF 登记](https://api.gbif.org/v1/dataset/81b909c7-5612-4148-8e70-99fea2cdb572) · [DataCite 登记](https://api.datacite.org/dois/10.15468/wwrgcd)

摘要引用的 INBO 规范旧链接经两次 301 到当前官方《Norms for data use》。页面推荐引用年份 2014，正文称机构于 2015 年采用开放数据政策，提及一般的 CC0 公共领域豁免。该规范正文未标记本档案的 DOI、目录标识或版本。规范文档自身另标 Creative Commons Attribution。现有证据不足以确定哪条数据许可声明控制 v1.7。 [原规范入口](https://www.inbo.be/en/norms-data-use) · [现行 INBO 规范](https://www.vlaanderen.be/inbo/en-gb/norms-for-data-use/)

本项目将当前使用限于公开元数据的来源核验。CC BY-NC 正式文本允许在满足其条件时按非商业目的复制与分享，并规定分享时的署名要求。登记中的 CC0 文字仍原样保留，商业复用、训练或无条件再分发不作已授权认定。待发布方提供明确指向 v1.7 的许可澄清、适用日期和分发范围，再审查实际用途。 [CC BY-NC 4.0 正式条文](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en) · [CC0 正式条文](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) · [项目当前裁定](review.json)

## 执行记录与复跑

2026-12-11 北京时间定点核对 13 条，10 次 HTTP 200、两个未跟随的官方 301，GBIF 公网页面的 HEAD 返回 403。固定 GBIF API 和 DataCite 接口均可读。两个规范跳转目标均以独立请求查证。未获取观测记录、地点、方法或发行档案，未联系出版者。A/E 候选与 G2、G3 状态维持。 [请求回执](source_receipts.json) · [离线验证结果](verification.json)

在仓库根目录执行。第一条向当前端点重新获取定点元数据，状态或哈希可能变化。后两条以基线和已保存回执离线核验。 [取证程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch56/collect.py > /tmp/inbo_rights_batch56_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch56/verify.py > /tmp/inbo_rights_batch56_verify.json
cmp /tmp/inbo_rights_batch56_verify.json 11_validation/audit_reports/g2_asset_identity_batch56/verification.json
```
