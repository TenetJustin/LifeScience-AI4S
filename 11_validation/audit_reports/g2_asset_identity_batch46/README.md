# M1-SCI-03 第 46 批 NEON 二氧化碳通量的束装 DOI

以 `a7e434fe8f1184a7651a98f993ca2a2826a3c628` 为基线，补核已登记的 NEON 通量候选。重点是一个发布 DOI 在门户出现两个题名时如何登记实质对象。 [Phase 05 原通量角色](../../../01_research/phase_05/specialist_batch10/README.md) · [结构化判定](review.json)

## 同一 DOI 的两种门户题名

| 束装发行 | DataCite 出版日期 | NEON 发行清单生成时间 UTC | 实际 DOI |
| --- | --- | --- | --- |
| [RELEASE-2025](https://data.neonscience.org/data-products/DP4.00200.001/RELEASE-2025) | 2025-01-28 | 2025-01-29 00:07:30 | [10.48443/r7zp-y487](https://api.datacite.org/dois/10.48443/r7zp-y487) |
| [RELEASE-2026](https://data.neonscience.org/data-products/DP4.00200.001/RELEASE-2026) | 2026-01-22 | 2026-01-23 00:07:49 | [10.48443/xymh-2v16](https://api.datacite.org/dois/10.48443/xymh-2v16) |

单项二氧化碳通量 `DP4.00067.001` 的两个门户地址均 HEAD 200、HTML。逐页查看官方 JSON-LD 时，两页以单项通量为题名，却采用相应束装 DOI。两 DOI 的 HEAD 均返回 302 至 `DP4.00200.001` 束装版本页。两个固定发行清单只列束装，单项 API 状态为 `FUTURE`、无发行记录，并明确说明它纳入该束装且无独立下载。目录和去重应绑定束装 DOI 并将单项作为科学内容关系保存。 [单项产品 API](https://data.neonscience.org/api/v0/products/DP4.00067.001) · [束装产品 API](https://data.neonscience.org/api/v0/products/DP4.00200.001) · [单项门户 2025](https://data.neonscience.org/data-products/DP4.00067.001/RELEASE-2025) · [单项门户 2026](https://data.neonscience.org/data-products/DP4.00067.001/RELEASE-2026)

NEON 声明该通量为估计量。两个 DOI 登记的采集时段属于束装整体 `2016-12-01/2024-06-30` 与 `2016-12-01/2025-06-30`，没有验证单项覆盖、文件清单或观测配对。 [2025 发行清单](https://data.neonscience.org/api/v0/releases/RELEASE-2025) · [2026 发行清单](https://data.neonscience.org/api/v0/releases/RELEASE-2026)

## 许可时间与访问边界

两笔 DataCite 的权利字段仍为 CC0 1.0，当前发布者门户的两版 JSON-LD 列 CC BY 4.0。NEON 于 2026-06-30 发布新下载需身份认证及按 CC BY 4.0 使用的说明，同时明确在变更前实际下载的副本仍按 CC0。束装出版日期早于许可变更这一事实不能替代取得副本的日期及当时条款。未获取任何副本或确认具体复用权利。 [官方变更说明](https://www.neonscience.org/impact/observatory-blog/logins-required-and-data-licensing-updated) · [变更前副本说明](https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data)

## 执行与复验

正式证据共 16 个公开请求，14 次 200、2 次 302。成功返回单项 HTML 的两条路径经实证仅能定位束装 DOI。未跟随跳转，未登录、请求站点观测、文件正文或者保存数值、方法操作和位置。G2、G3 保持开放。 [采集脚本](collect.py) · [证据回执](source_receipts.json)

固定 Git 基线下以 Python 标准库离线复跑六项检查，包括把成功的 HTML 状态误作独立数据发行、重复登记束装 DOI、以及把注册旧权利误用于现行下载等负例。 [校验程序](verify.py) · [实际检查](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch46/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch46/verification.json
```
