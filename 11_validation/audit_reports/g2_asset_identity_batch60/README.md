# M1-SCI-03 · DREQ-0190 的 NEON 物候发行和词典关系

基于 `f9b63038907b83980ac9e41fffe893c5195e274a`，承接原 DREQ-0190 的直接繁殖物候候选。核对 NEON 产品 `DP1.10055.001` 两版固定发行及产品目录对指南的链接。原数据词典、真实记录和科学方法未获取。 [前轮科学范围审查](../../../02_taxonomy/science_review/g2_batch63/README.md) · [本轮结构化裁定](review.json)

| 固定发行 | DataCite 发行日 | 登记采集区间 | 发行 API 生成时刻（UTC） |
| --- | --- | --- | --- |
| [RELEASE-2025 · 10.48443/6e2g-9e81](https://api.datacite.org/dois/10.48443/6e2g-9e81) | 2025-01-28 | 2013-08-01 至 2023-12-31 | 2025-01-29 00:07:30 |
| [RELEASE-2026 · 10.48443/p75s-7p48](https://api.datacite.org/dois/10.48443/p75s-7p48) | 2026-01-22 | 2013-08-01 至 2024-12-31 | 2026-01-23 00:07:49 |

两个固定发行 API 都列出同一产品及各自 DOI。两版产品条目公开字段为产品代码、名称、描述及 DOI，发行根层列 `MANIFEST_AVAILABLE`。本轮未请求文件清单本身，公开分发目录没有提供各版对应的词典标识。两版登记时间段末日相差一年，目录本身未说明逐条差分及状态编码变化。 [2025 版发行清单接口](https://data.neonscience.org/api/v0/releases/RELEASE-2025) · [2026 版发行清单接口](https://data.neonscience.org/api/v0/releases/RELEASE-2026)

## 词典、指南和许可

- 现行产品元数据在产品级 `specs` 列出用户指南 vG 和 Quick Start v2。字段中没有指向某一固定发行的关系。前轮记录指南 vF 为 2025-05-07，指南 vG 为 2026-03-16。vF 成文介于两版发行日期之间，vG 成文晚于两版。两个文档入口的 HEAD 均 200，并报告与前轮读取证据相同的长度。未重取正文、重算摘要或将指南视为发行专用字段词典。 [NEON 产品目录](https://data.neonscience.org/api/v0/products/DP1.10055.001) · [前轮指南日期与原文定位](../../../02_taxonomy/science_review/g2_batch63/review.json) · [HEAD 回执](source_receipts.json)
- 两版 DataCite 权利字段均登记 CC0，当前各自落地页的 JSON-LD 均标 CC BY 4.0。此前已核 NEON 2026-06-30 公告说明，变更前实际下载的副本保留 CC0，新下载按公告明确的条款和方式取得。此次未获取实际副本，其用途按取得时的授权另核。 [2025 固定页](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2025) · [2026 固定页](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026) · [既有 NEON 政策复核](../g2_asset_identity_batch55/README.md)

候选范围继续限于实际观察日的繁殖阶段状态。两版缺测编码、派生开始、峰值与结束仍待独立证据。第 52 条 A05.01.02 / E01.07.03.02 保持既有候选条件，正式类型未准入。 [科学范围原裁定](../../../02_taxonomy/science_review/g2_batch63/review.json)

## 执行与复跑

2026-12-11 北京时间，固定 9 项公开取证均返回 200。其中 7 项为产品、发行和登记的公开元数据，2 项为指南响应头。初探的 400,000 字节上限不足以解析产品目录，正式请求将元数据上限设为 525,000 字节并取得完整公开题录。只保留指定元数据字段，未访问地点或记录、获取文件或提交账户。G2、G3 维持开放。 [固定回执](source_receipts.json) · [实际验证](verification.json)

在仓库根目录运行。第一条重查目前的公开端点。后两条离线复跑保存的回执和基线，在线状态及哈希变化不影响固定回放。 [取证程序](collect.py) · [离线核验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch60/collect.py > /tmp/neon_phenology_batch60_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch60/verify.py > /tmp/neon_phenology_batch60_verify.json
cmp /tmp/neon_phenology_batch60_verify.json 11_validation/audit_reports/g2_asset_identity_batch60/verification.json
```
