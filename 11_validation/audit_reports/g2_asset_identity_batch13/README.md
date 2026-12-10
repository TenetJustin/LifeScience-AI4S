# M1-SCI-03 · 四腔心脏队列的原始发行与派生软件

固定 `763ad1a7f47398a0f6e035f47cd6ad86e6fc9dd7`。通过 DataCite 倒查精确队列 DOI，找到发布者登记的派生软件家族，并用各版本的 Zenodo 记录与官方文件响应头复核。原始队列候选及其历史 `v2` 问题继续保留。 [前批身份结论](../g2_asset_identity_next/README.md) · [本轮结构化裁定](review.json)

## 原始数据与正式派生关系

| 发布身份 | 版本、关系与权利 |
| --- | --- |
| Strocchi 等原始四腔网格队列 | 发布记录 DOI `10.5281/zenodo.3890034`，概念 DOI `10.5281/zenodo.3890033`。2020-06-11，Dataset，CC BY 4.0。当前版本列表仅列此项，版本栏空，`revision=2`。 [Zenodo 发行](https://zenodo.org/api/records/3890034) · [版本历史](https://zenodo.org/api/records/3890034/versions) |
| 派生软件 1.0.0 | Vahid Ziaei-Rad，版本 DOI `10.5281/zenodo.20871242`，Software，CC BY 4.0，登记发布日期 2026-06-25，Zenodo 记录创建时间 2026-09-17。DataCite 同时声明 `IsDerivedFrom` 指向原数据记录及 `IsVersionOf` 指向软件概念 DOI。 [版本登记](https://api.datacite.org/dois/10.5281/zenodo.20871242) · [发行清单](https://zenodo.org/api/records/20871242) |
| 派生软件 1.1.0 | 同一维护者，版本 DOI `10.5281/zenodo.24987600`，Software，CC BY 4.0，2026-12-08。声明相同的派生和版本关系，并以 `IsSupplementTo` 链接 heArt 软件库。发布说明明确原队列几何单独发行，此软件包不再分发原几何。heArt GitHub 题录的 MIT 许可随其自身记录。 [版本登记](https://api.datacite.org/dois/10.5281/zenodo.24987600) · [原发布者说明](https://zenodo.org/api/records/24987600) · [heArt 题录](https://api.github.com/repos/msucompbiolab/heArt) |

软件概念 DOI `10.5281/zenodo.20871241` 的 `HasVersion` 登记两个软件版本。原数据概念 DOI 的 `HasVersion` 仍只指到 `3890034`。据此新增软件对原数据的可追溯派生边。派生软件的版本、发行摘要和原队列的发行身份分别保存。仍缺原数据发布方将历史 `v2` 绑定至正式版本的声明或正式发行关系，原案例 A/E 首选为空。 [软件家族](https://api.datacite.org/dois/10.5281/zenodo.20871241) · [原数据家族](https://api.datacite.org/dois/10.5281/zenodo.3890033)

## 分发边界

| 对象 | 匿名 HEAD | 与发布清单一致的长度 |
| --- | --- | ---: |
| 原数据发行的 `01.tar.gz`，其余队列容器未发 HEAD | HTTP 200 | 821,333,892 字节 |
| 软件 1.0.0 的 `fch-remesh.tar.gz` | HTTP 200 | 68,675 字节 |
| 软件 1.1.0 的 `fch-remesh.tar.gz` | HTTP 200 | 73,072 字节 |

已记录发布者的 MD5 字段，未取得归档计算其实际摘要，未对文件内的代码、模型或记录进行核验。一个软件发行的包名相同只表示发布命名，两个完整版本 DOI 和对应大小分别保存。 [实际文件定位、响应与登记摘要](source_receipts.json)

## 复跑

2026-12-11 北京时间 01 时，最终 15 条公共请求均为 HTTP 200（12 个元数据 GET、3 个只读 HEAD）。8 项离线断言通过。原数据发布版本和主归继续待证，无归档载荷请求、正式准入或 G2 批准。 [实际验证](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch13/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch13/verify.py
```

在线程序不追随重定向，离线命令仅重放已保存题录和响应头。
