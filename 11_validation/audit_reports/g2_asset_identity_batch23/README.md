# 第 96 与 100 条环境响应和自然恢复的发行核验

固定基线为 `528cf064b0522b27aa2b0218fec2d728a93b795c`。复核既有 Salish Sea 海藻研究归档和 NOAA OISST 两个发布对象。保留第 96 与 100 条的原候选关系，G2 继续开放。 [第 96 条已有科学判断](../../../02_taxonomy/science_review/g2_batch25/README.md) · [第 100 条已有科学判断](../../../02_taxonomy/science_review/g2_batch26/README.md)

## Salish Sea 海藻恢复归档 v1

Zenodo 页面登记 v1，发行日为 2024-12-20，精确 DOI `10.5281/zenodo.14537845`，概念 DOI `10.5281/zenodo.14537844`。版本 API 与 DataCite 的结构化 `version` 字段均为空。PLOS ONE 论文 `10.1371/journal.pone.0336574` 于 2025-12-02 上线，数据可用性声明直接引用 v1 精确 DOI。 [发行页面](https://zenodo.org/records/14537845) · [发布登记](https://api.datacite.org/dois/10.5281/zenodo.14537845) · [作者论文](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0336574)

| 官方清单文件 | 直接交付 | 字节数和访问证据 |
| --- | --- | --- |
| `kelp_data.zip` | 年度海藻冠层及床面积的自然观察资料 | 134,443，匿名 HEAD 200，与清单相符 |
| `temperature_data.zip` | 作者注明从 NOAA CoralTemp v3.1 提取的物理温度及指标 | 8,104,360，匿名 HEAD 200，与清单相符 |
| `README.md` | 分发说明 | 3,621，发布清单登记 |

作者说明把海岸及胡安·德富卡海峡的记录范围列为 1989–2021，缺 1993。DNR 水域保护区列为 2011–2021。ZIP 内容、时间匹配、冠层值与温度的具体统计关系均未重算。论文把这种相关性描述为较弱，整套主要交付仍同时涉及环境关联与自然恢复。单独温度模块为物理输入。 [原始文件清单及说明](https://zenodo.org/api/records/14537845) · [作者论文](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0336574)

Zenodo 及 DataCite 对 v1 声明 CC BY 4.0。DataCite 的 `IsDerivedFrom` 指向两份 DNR 资料，本批未核底层资料各自的使用条款。Zenodo 说明所列旧代码名 `Claar_etal_2025_EstuariesCoasts` 和论文采用的 `Claar_etal_2025_PLOS_One` 在本次 GitHub API 解析到同一仓库 ID `906377117`，规范名为后者。仓库许可字段为空，论文实际执行的代码提交与再使用范围待证。 [版本 DOI 权利和来源](https://api.datacite.org/dois/10.5281/zenodo.14537845) · [旧名称响应](https://api.github.com/repos/daniclaar/Claar_etal_2025_EstuariesCoasts) · [论文所引代码题录](https://api.github.com/repos/daniclaar/Claar_etal_2025_PLOS_One)

## NOAA OISST 2.1 日分片

正式产品 DOI 为 `10.25921/RE9P-PT57`，NCEI 目录标识 `gov.noaa.ncdc:C01606`。产品方记录 v2.1 于 2020-04-01 替代 v2，v2 于 2020-04-26 停止生产。改进说明论文为 `10.1175/JCLI-D-20-0166.1`。DataCite 的结构化版本和许可字段均为空，NCEI 数据目录的使用说明要求引用实际使用子集，另列分发责任说明。本批继续保留具体再分发许可未核。 [产品原说明](https://www.ncei.noaa.gov/products/optimum-interpolation-sst) · [NCEI 正式目录](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ncdc:C01606/html) · [数据 DOI](https://api.datacite.org/dois/10.25921/RE9P-PT57) · [改进论文登记](https://api.crossref.org/works/10.1175/JCLI-D-20-0166.1)

2021-01 的官方目录包含 AVHRR-Only 分发中的 `oisst-avhrr-v02r01.20210101.nc`，文件名标示日期为 2021-01-01。该路由匿名 HEAD 返回 200、NetCDF 类型、1,690,322 字节，`Last-Modified` 为 2021-01-17 UTC，ETag 原值已保存。分片日期、分发时间和文件完整性各有不同证据；本批未读取 NetCDF，未证位级不可变。NCEI 将产品定义为插值形成的日尺度网格海表温度。它可以支持独立的环境响应研究；当前 Salish 温度模块的作者说明指向 CoralTemp，未建立 OISST 对该研究的实际输入关系。 [正式月目录](https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202101/) · [实际 HEAD 回执](source_receipts.json) · [Salish 输入说明](https://zenodo.org/api/records/14537845)

## 执行记录与复跑

预查 Yellowstone Dryad 固定网页及 API 均返回 504，未纳入本批审查对象。NOAA 的另一个 ISO 元数据入口预查超时，最终以 DOI 指向的官方 Geoportal 目录固定。正式回放 17 条固定请求均为 200，包含三个无正文的文件 HEAD。未下载研究载荷、测底层数据或批准正式准入。 [正式来源回执](source_receipts.json)

`review.json` 保存判定和预查局限。`verification.json` 保存 9 组离线核验结果，四个负例覆盖把 OISST 冒充既有研究输入、把数据许可转给代码、错误日分片及虚构实际文件摘要。`collect.py` 仅复取列明的公开证据和 HEAD。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch23/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch23/verification.json
```
