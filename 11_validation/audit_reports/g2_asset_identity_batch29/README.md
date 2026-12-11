# 第 95 条海气净交换与海洋热含量发行核验

固定基线为 `6a01d284fbcc287932370aaa5b96f341f60da774`。本批核对原有 SeaFlux 与 NOAA 海洋热含量案例的精确发行、文件角色和可回查许可。第 95 条保持「局部条件相同」候选，G2 继续开放。 [原科学判据](../../../02_taxonomy/science_review/g2_batch31/README.md)

## SeaFlux 2021.04.03 的两个同标发行

作者正式论文 `10.5194/essd-13-4693-2021` 的数据可用性说明引用的精确发行 DOI 为 `10.5281/zenodo.5482547`，概念 DOI 为 `10.5281/zenodo.4133802`。该发行登记日期为 2021-07-07，Zenodo 和 DataCite 声明 CC BY 4.0。DataCite 另以 `IsCitedBy` 关联预印本 `10.5194/essd-2021-16`，期刊 DOI 的 Crossref 登记确认预印本关系。来源组件各自的权利说明仍未逐一核验。 [作者的数据可用性说明](https://essd.copernicus.org/articles/13/4693/2021/) · [精确发行及许可](https://api.datacite.org/dois/10.5281/zenodo.5482547)

另一个独立发行 `10.5281/zenodo.5148795` 的版本标签和发行日期同为 `2021.04.03` 和 2021-07-07。两件官方清单只有下列全产品通量格网的登记摘要不同。文章所链精确 DOI 足以定位审查本。 [完整版本历史](https://zenodo.org/api/records/5482547/versions)

| 全产品通量文件 `SeaFlux_v2021.04_fgco2_all_winds_products.nc` | 登记字节 | 仓储声明 MD5 |
| --- | ---: | --- |
| `10.5281/zenodo.5482547` | 1,512,922,026 | `91d68a18f267efc7d9503b60d683f166` |
| `10.5281/zenodo.5148795` | 1,512,921,759 | `42531c59633f5389dcac97cb7ed24a75` |

精确 `5482547` 发行列九个对象。三个代表性附件分别核对原文件名、响应类型与 HTTP 长度。全产品通量文件和全球合并文件是估计的净交换输出，海表分压资料是用于估计的来源状态组件。当前证据只支持这一归属区分，尚缺可将净交换分配给各个生物过程的实证。 [作者发布说明和九项清单](https://zenodo.org/api/records/5482547) · [实际响应头](source_receipts.json)

| 安全抽查对象 | 官方清单角色 | 实际匿名 HEAD |
| --- | --- | --- |
| `SeaFlux_v2021.04_fgco2_all_winds_products.nc` | 格网估算净交换 | 200，1,512,922,026 字节 |
| `SeaFlux_v2021.04_fgco2_global.nc` | 全球积分净交换估计 | 200，55,832 字节 |
| `SeaFlux_v2021.04_spco2_SOCOM_unfilled_1982-2019.nc` | 海表状态资料产品 | 200，215,151,856 字节 |

## NOAA 0164586 公开热含量和温度异常文件

数据 DOI `10.7289/V53F4MVP` 对应 NCEI 访问号 `0164586`。Geoportal 原记录将产品描述为由现场水下剖面观测计算的海洋热含量、温度等异常资料，要求引用使用的子集及访问日期，并列出使用责任声明。DataCite 的结构化版本和许可字段为空，本批只核到公开分发、引用口径和实际响应。 [DOI 登记](https://api.datacite.org/dois/10.7289/V53F4MVP) · [NOAA 原目录及使用约束](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.nodc:0164586/html)

| NOAA 官方 `derived/` 目录文件 | 可证交付 | 实际匿名 HEAD |
| --- | --- | --- |
| `heat_content_anomaly_0-2000_yearly.nc` | 年度热含量异常，属储量变化资料 | 200，5,752,131 字节 |
| `mean_temperature_anomaly_0-2000_yearly.nc` | 年度平均温度异常，属物理状态资料 | 200，5,752,282 字节 |

两件 NetCDF 的 ETag 和 Last-Modified 均随来源留存，未以响应头冒充精确文件摘要或不可变发行号。由剖面观测计算的储量变化、物理状态与经指定界面的交换率各有不同证据。目录公开状态与实际使用许可分别登记。 [NOAA HTTPS 分发目录](https://www.ncei.noaa.gov/data/oceans/ncei/archive/data/0164586/) · [派生文件目录](https://www.ncei.noaa.gov/data/oceans/ncei/archive/data/0164586/derived/) · [实际响应头和链接](source_receipts.json)

## 执行与复跑

最终固定 17 条请求，16 次为 200、NOAA 原 DOI 落地地址一次为 301，未追随重定向。初探时该落地链路和 THREDDS 链路均曾超时，已用官方 Geoportal 与 HTTPS 目录定位。海表状态文件 HEAD 初次复跑超时，重新执行固定请求后返回 200。共五次文件 HEAD，未下载科学文件、保存站点坐标或核验实际数据值。 [来源及执行回执](source_receipts.json)

`review.json` 保留独立发行、物理角色和权利缺口。`verification.json` 保存 7 组离线检查和四个负例，覆盖同标签发行替换、响应头错配、公开访问冒充授权以及热含量冒充通量。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch29/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch29/verification.json
```
