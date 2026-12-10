# 14.12 数据集唯一标识及原始链接独立抽查

固定基线为 `21890db6a9d2ee24143896adfbdd0717abe16a60`。从已有证据账本抽取三个安全生态与环境资产族，复核六个发行 DOI、概念或产品标识、论文引用、公开对象和授权边界。已有标识与分类绑定保留。建议 14.12 登记为部分完成，正式全库查验待真实目录形成后执行。

| 既有记录 | 版本与原始链接 | 访问或许可边界 |
| --- | --- | --- |
| P08A-09，ESA WorldCover | 2020 v100 发行 DOI `10.5281/zenodo.5571936` 对应概念 DOI `10.5281/zenodo.5571935`。2021 v200 发行 DOI `10.5281/zenodo.7254221` 对应另一概念 DOI `10.5281/zenodo.7254220`。发布者列出两件产品，v200 说明引用 v100 作跨年比较。两件产品在 DataCite 分别登记。 | 两版均记 CC BY 4.0。参考年与存档发行日分开，分别为 2020 与 2021-10-20、2021 与 2022-10-28。 [发布者](https://esa-worldcover.org/en/data-access) · [v100 登记](https://api.datacite.org/dois/10.5281/zenodo.5571936) · [v200 登记](https://api.datacite.org/dois/10.5281/zenodo.7254221) |
| P08A-03，NEON `DP1.10058.001` | `RELEASE-2025` 为 `10.48443/zp67-s364`，`RELEASE-2026` 为 `10.48443/9g4s-hq52`。相同产品代码下的采集范围分别止于 2023-12-31 和 2024-12-31。DataCite 的 Issued 日期分别为 2025-01-28 和 2026-01-22。 | 两个发行的 DataCite 权利记录均为 CC0，当前两个发布页 JSON-LD 均为 CC BY 4.0。2026-06-30 发布者说明新下载需要登录、再使用需署名，先前实际取得副本仍按 CC0。两条文件目录 HEAD 均为 403。本批无数据取得凭证。 [产品 API](https://data.neonscience.org/api/v0/products/DP1.10058.001) · [2025 发布页](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2025) · [2026 发布页](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) · [2025 DOI](https://api.datacite.org/dois/10.48443/zp67-s364) · [2026 DOI](https://api.datacite.org/dois/10.48443/9g4s-hq52) · [发布者政策](https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data) |
| G2-B1-02，AnimalTraits | v1.0.6 `10.5281/zenodo.6354650` 与 v1.0.7 `10.5281/zenodo.6468938` 同享概念 DOI `10.5281/zenodo.5565641`。两版标题及登记发行日相同，ZIP 名称与登记长度不同。期刊文章另有 DOI `10.1038/s41597-022-01364-9`，参考文献 20 精确引用 v1.0.7。 | v1.0.7 的公开 `LICENSE` 明示 CC0 1.0，所取的是许可文本，实算 MD5 与归档清单一致。v1.0.6 清单未列同一许可文本，未证适用于该版的标准许可。两版底层第三方资料权限未逐项核验。 [概念登记](https://api.datacite.org/dois/10.5281/zenodo.5565641) · [v1.0.6 归档](https://zenodo.org/api/records/6354650) · [v1.0.7 归档](https://zenodo.org/api/records/6468938) · [原论文参考文献 20](https://www.nature.com/articles/s41597-022-01364-9#ref-CR20) |

## 新定位的组件缺口

- WorldCover `N00E006` 的 Map 精确对象返回 200 和 2,552,807 字节。同桶同版的 `InputQuality` 精确键返回 404，限定前缀清单为空。另一个图幅 `S51W066` 的 Map 和 InputQuality 各返回 200 和 2,022,528、489,250 字节，后者与精确桶清单一致。另一图幅的组件不能补足 `N00E006`。其他分发渠道是否含 `N00E006` 质量层待证。Map 属于分类预测，InputQuality 描述输入质量，独立真值仍待定位。 [Map 精确地址](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N00E006_Map.tif) · [公开分片回执](source_receipts.json)
- NEON 当前产品 API 可定位 `RELEASE-2026` 的 `HARV/2021-07`，同站点公开列表未显示 `RELEASE-2025`。2025 发行 DOI 可核；这一站点和月份是否实际随 2025 发行，仍缺证据。两次目录 HEAD 的 403 只证实匿名访问受限，不能填充文件清单或证明整个版本下架。 [产品 API](https://data.neonscience.org/api/v0/products/DP1.10058.001) · [实际访问记录](source_receipts.json)

本批保留 DOI 粒度和实际组件路径。独立的概念 DOI、正式发行、论文及文件组件各有自己的原始证据回指。链接可达性、文件发布方的许可声明、文件身份与实际取得对应的权利分别复核。待正式目录具备审查条件后，按同一规则记录标识碰撞、链接状态和未能定版的记录。当前证据只覆盖本批样本。

## 执行记录与复跑

- `source_receipts.json` 保存 26 条固定官方响应、请求时间及元数据 SHA-256。23 次返回 200，两次 NEON 目录 HEAD 返回 403，一次 WorldCover 质量层 HEAD 返回 404。没有获取数据载荷或提交表单。
- `review.json` 保存旧记录、实际观察、授权差异、待核条件与阶段建议。`verification.json` 保存 9 组通过的核验结果，覆盖错误合并概念 DOI、跨图幅挪用质量层、把 NEON 登记许可套到新副本、把概念 DOI 冒充论文实际引用版四种负例。
- `collect.py` 可重放公开目录查询与同一精确 HEAD 地址。`verify.py` 离线重放回执和历史基线。

```sh
set -o pipefail
python -B 11_validation/audit_reports/dataset_identity_review_next/verify.py | cmp - 11_validation/audit_reports/dataset_identity_review_next/verification.json
```
