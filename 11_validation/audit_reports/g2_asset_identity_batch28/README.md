# 第 95 条河流模型与现场水质资料的发行复核

以 `7a1759e7131953540e0ce4be7e1f23078ebbac43` 为固定基线，复核 USGS 河流生态代谢与 NEON Water quality 的独立数据发行。证据用于发现重复归档和厘清科学交付角色。第 95 条继续保留「局部条件相同」候选，G2 继续开放。 [原科学判据](../../../02_taxonomy/science_review/g2_batch31/README.md)

## USGS 河流生态代谢数据发行

数据 DOI `10.5066/F70864KX` 指向 ScienceBase 条目 `59bff507e4b091459a5e0982`。DataCite 登记发行年 2018，题名的 `2007–2017` 是研究覆盖口径，独立版本字段为空。DataCite 以 `IsCitedBy` 关联论文 `10.1038/sdata.2018.292`，Crossref 对 2018-12-11 发表的论文反向登记 `references` 指向该精确数据 DOI。作者原文另有同一 DOI 的公开引文链接。 [数据 DOI 登记](https://api.datacite.org/dois/10.5066/F70864KX) · [论文 DOI 登记](https://api.crossref.org/works/10.1038/sdata.2018.292) · [作者数据说明](https://www.nature.com/articles/sdata2018292#Sec13)

| 作者《Data Records》中的记录组 | 证据角色 |
| --- | --- |
| `3. Timeseries data` | 研究所列时序资料；具体数据仍按原记录区分观测、辅助输入与派生量 |
| `4. Model inputs` | 进入模型的输入资料 |
| `6. Model outputs` | 模型产生的过程率估计 |
| `7. Model diagnostics` | 拟合及结果诊断 |
| `8. Metabolism estimates and predictors` | 河流代谢估计及随附预测变量 |

这些名称来自作者说明，可以区分诊断、输入与模型主要输出。ScienceBase API 和另一 USGS 数据目录均返回 403，具体可下载文件、内容、摘要和数据包再使用许可均待证。DataCite 本批返回的权利列表为空。模型估计的生产和呼吸率保留原科学角色，本批未查任何直接测量的代谢率。 [作者记录组定位](https://www.nature.com/articles/sdata2018292#Sec13) · [应答及访问阻塞](source_receipts.json)

## NEON 水质 RELEASE-2025

独立产品为 `Water quality (DP1.20288.001)`，`RELEASE-2025` 的 DOI `10.48443/03mj-t174` 同时出现在精确产品版页、产品 API 和发行 API。DataCite 登记 2025-01-28 发行、实采日期 2016-03-01 至 2024-06-30，产品 API 的生成时间为 2025-01-29 UTC。NEON 发行 API 明确通过现场传感器测量水质状态量，包括溶解氧、电导率和浊度。该证据支持独立的现场观测角色。已核材料未提供 NEON 记录进入上述 USGS 模型的确切来源关系，浓度观测也未给出代谢通量。 [固定发布页](https://data.neonscience.org/data-products/DP1.20288.001/RELEASE-2025) · [产品 API](https://data.neonscience.org/api/v0/products/DP1.20288.001) · [发行清单](https://data.neonscience.org/api/v0/releases/RELEASE-2025) · [DataCite](https://api.datacite.org/dois/10.48443/03mj-t174)

本版 DataCite 权利字段为 CC0，发布者当前版页的 JSON-LD 为 CC BY 4.0。NEON 官方于 2026-06-30 实施登录或 API token 的下载要求，并说明新下载采用 CC BY 4.0、变更前实际下载副本继续按 CC0。本批无实际取得副本和对应时间，文件清单及复用权利仍须对具体副本核验。 [生效公告](https://www.neonscience.org/impact/observatory-blog/logins-required-and-data-licensing-updated) · [旧副本说明](https://www.neonscience.org/impact/observatory-blog/getting-started-what-new-users-should-know-about-neon-data)

## 执行与复跑

最终固定 11 次公开题录或元数据请求，9 次为 200，两次 USGS 目录请求为 403。前期独立尝试的政府目录 API 返回 404，最终以作者记录和 DOI 互引收口。NEON 仅保留产品与发行级字段，未访问站点数据目录、请求文件、保存坐标或生成模型参数。 [实际回执](source_receipts.json)

`review.json` 保存两项科学角色及文件和授权缺口。`verification.json` 保存 7 组离线检查，四个负例覆盖将作者记录组冒充实物清单、把同主题资料认作实际模型输入、把浓度认作通量、以及把发布日认作实际副本取得日。 [独立核验](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch28/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch28/verification.json
```
