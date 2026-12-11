# 14.16 数据授权及合规描述独立抽查

固定基线为 `c72b4a9adca94504c29cc4ef2cc481d89ecc9165`。抽查三个已有环境与生态案例，按精确发行核对目录可见性、文件访问、授权来源、再分发、训练与输出发布条件。14.16 建议记为部分完成。训练与输出发布均未获本轮批准，正式全库仍待审。 [原标识抽查](../dataset_identity_review_next/README.md)

## NEON 植被出现及盖度 RELEASE-2026

NEON 于 2026-03-30 首次预告夏季变更，6 月 23 日公告将启动日定为 6 月 30 日，6 月 30 日正式说明数据下载须登录或使用 API token，数据许可从 CC0 改为 CC BY 4.0。同日的说明明确，政策变更前实际下载的副本继续按 CC0 核验。现行使用政策要求使用时署名引用 NEON，并说明数据可能涉及隐私等其他权利，实物样品另有使用政策。网站材料的通用条款单列。 [3 月预告](https://www.neonscience.org/impact/observatory-blog/upcoming-required-logins-and-data-licensing-updates) · [生效日通知](https://www.neonscience.org/impact/observatory-blog/next-week-required-logins-and-data-licensing-updates) · [实施公告](https://www.neonscience.org/impact/observatory-blog/logins-required-and-data-licensing-updated) · [旧副本说明](https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data) · [正式使用政策](https://www.neonscience.org/usage-policies)

样本为 `DP1.10058.001` 的 `RELEASE-2026`，DOI `10.48443/9g4s-hq52`。同一 DOI 的 DataCite 写 CC0，发布者当前发行页 JSON-LD 写 CC BY 4.0。样点 `HARV/2021-07` 的目录匿名 HEAD 返回 403。新副本按发布者现行规则取得并履行署名条件。引用较早发行的出版日期无法证明实际副本在过渡日前取得。本批无任何副本或对应取得凭证。 [发布者版页](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) · [DataCite](https://api.datacite.org/dois/10.48443/9g4s-hq52) · [目录回执](source_receipts.json)

## ESA WorldCover 2021 v200

样本为 `10.5281/zenodo.7254221`。产品页明确要求使用数据的出版物、模型和衍生数据产品妥善署名，并引用数据和期刊文章。CC BY 4.0 原文规定适用材料的分享与改编，以及分享时的署名、许可链接和修改声明，另列专利、商标与隐私等权利边界。训练或输出发布须按实际所用材料、用途及是否含有受许可材料落实条件。 [产品署名条款](https://esa-worldcover.org/en/data-access) · [固定 DOI 登记](https://api.datacite.org/dois/10.5281/zenodo.7254221) · [CC BY 4.0 原文](https://creativecommons.org/licenses/by/4.0/legalcode.en)

浏览器查看渠道要求登录，AWS 的 `N00E006` Map 匿名 HEAD 实际返回 200，同一瓦片 InputQuality 的核验地址返回 404。地图产品的授权范围与独立验证资料的权限分别登记，后者仍缺可用于所选图幅的核证来源和许可。产品使用条款、访问回执及科学适用性分别作为准入依据。 [分发渠道说明](https://esa-worldcover.org/en/data-access) · [分片访问回执](source_receipts.json) · [独立验证参照核验](../../asset_pilot_precheck_next/README.md)

## Figshare 全球森林破碎化 v1

DataCite 在版本 DOI `10.6084/m9.figshare.22951232.v1` 的数据集记录中声明 CC BY 4.0。同版 Figshare API 的 `license` 字段为空，分别列出两张指数 TIFF 和配套 R 文件。Figshare 的一般许可指引列出不同材料的多种候选许可，未为此版任何组件补充授权。版本网页和平台条款网页分别返回 403，未从这两处获得许可正文。数据版次声明、栅格与脚本的具体复用范围、取得后再分发及用于训练的资格仍需分项核对。 [固定版本清单](https://api.figshare.com/v2/articles/22951232/versions/1) · [DataCite 权利登记](https://api.datacite.org/dois/10.6084/m9.figshare.22951232.v1) · [Figshare 许可指引](https://info.figshare.com/user-guide/how-to-choose-a-licence/) · [既有文件访问证据](../g2_asset_identity_batch21/README.md)

## 执行记录与复跑

- `source_receipts.json` 保存 21 条公开请求和取得时间，其中 17 次返回 200，3 次 403，1 次 404。成功读取的政策或元数据保存正文 SHA-256 与原文锚点。未获取数据载荷或执行账户操作。
- `review.json` 保存逐案发现、授权范围、冲突和仍需核验的证据。复核真实目录时逐项定位实际副本、授权生效条件及底层材料涉及的其他权利，并给再分发、训练及输出发布记录各自的依据。
- `verification.json` 保存 8 组离线复验。其中五项负例分别是省略历史副本的取得证明、把旧登记许可作为新下载许可、把地图许可套给独立验证资料、把数据集登记许可套给配套代码、把模型署名条款当作训练批准。

```sh
set -o pipefail
python -B 11_validation/audit_reports/rights_scope_independent_next/verify.py | cmp - 11_validation/audit_reports/rights_scope_independent_next/verification.json
```
