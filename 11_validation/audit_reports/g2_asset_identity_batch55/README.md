# M1-SCI-03 · DREQ-0234 的 NEON 鸟类观测跨版核验

基于 `b0349fca23a58585c837fd567f76f5334196ceea`，延续已有 DREQ-0234 的窄口径候选。以 NEON `DP1.10003.001` 的正式发行清单、独立 DOI 和产品引用数据为证，核对后续版次、取得副本的权利和事件内观测的边界。 [原候选评估](../g2_macro_type_admission_screen_next/README.md) · [本轮裁定](review.json)

| NEON 固定发行 | 登记发行日 | 登记采集区间 | 官方发行 API 生成时间（UTC） |
| --- | --- | --- | --- |
| RELEASE-2025 · `10.48443/3nka-yg96` | 2025-01-28 | 2013-06-01 至 2023-07-31 | 2025-01-29 00:07:30 |
| RELEASE-2026 · `10.48443/v6hs-mx57` | 2026-01-22 | 2013-06-01 至 2024-07-31 | 2026-01-23 00:07:49 |

两版发行 API 均独立列出该产品及对应 DOI。两个 DOI 的严格 HEAD 各返回 302 至自己的固定版落地页。2026 版登记的采集区间覆盖此前期间并延后一年，区间信息不足以验证逐事件增量、更正或两个载荷间的等价关系。产品 DOI 生成时间也按官方 API 原字段另存。 [产品 API](https://data.neonscience.org/api/v0/products/DP1.10003.001) · [2025 版 DOI 登记](https://api.datacite.org/dois/10.48443/3nka-yg96) · [2026 版 DOI 登记](https://api.datacite.org/dois/10.48443/v6hs-mx57)

## 权利与科学范围

- 两版 DataCite 登记均为 CC0 1.0，两版当前落地页的 JSON-LD 均标注 CC BY 4.0。NEON 在 2026-06-30 说明新下载需登录或 API token，许可改为 CC BY 4.0，并明确政策变更前已下载的副本保留 CC0。入口可公开读取，取得副本的时间和实际条款仍需查证。 [2025 版落地页](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2025) · [2026 版落地页](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026) · [变更公告](https://www.neonscience.org/impact/observatory-blog/logins-required-and-data-licensing-updated) · [历史副本权利](https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data)
- 两版登记均明确描述物种识别，产品 API 描述计数。因此仍仅把单调查事件内的物种观察和计数作为可审候选。两条 DOI 登记均未列出可识别为单独跨事件矩阵的相关发行。组装矩阵、确定调查分母、去重和比较调查努力量还需专门依据。无记录保持未知。第 90 条和 A06.03.02 / E02.02.01.02 仍按既有候选保留。 [原 DREQ-0234 记录](../g2_macro_type_admission_screen_next/review.json) · [本轮科学裁定](review.json)

## 运行与复跑

2026-12-11 北京时间，固定取证请求为 9 次 HTTP 200 和两个未跟随的 302。初探中的一个通用数据说明地址返回 404，改用产品、发行清单与正式政策。没有登录、获取站点或科学数据文件，也未保存位置、方法或记录。正式类型与 G2、G3 保持开放。 [固定回执](source_receipts.json) · [核验结果](verification.json)

在仓库根目录运行以下命令。第一条用于重新获取当前在线题录，状态与哈希可变化。后两条离线检查固定证据。 [采集程序](collect.py) · [离线检查](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch55/collect.py > /tmp/neon_bird_batch55_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch55/verify.py > /tmp/neon_bird_batch55_verify.json
cmp /tmp/neon_bird_batch55_verify.json 11_validation/audit_reports/g2_asset_identity_batch55/verification.json
```
