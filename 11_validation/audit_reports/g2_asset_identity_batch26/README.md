# 第 85 条化石出现、花粉丰度与定年资料的发行核验

以 `1810b2fb54ee49c1b11b1025b86486a59a20442c` 为固定基线。本批复核既有新近纪化石表和 PANGAEA 古花粉项目的档案组成。第 85 条 A06.02.01 ↔ E02.01.02.01 保持「局部条件相同」候选，G2 继续开放。 [科学判据](../../../02_taxonomy/science_review/g2_batch29/README.md)

## 新近纪海洋脊椎动物化石归档

Zenodo 发行 **1.0** 的精确 DOI 是 `10.5281/zenodo.24168231`，概念 DOI 是 `10.5281/zenodo.24168230`。版本页及登记资料给出发行日 2026-11-12 和 CC BY 4.0，版本清单当前只列 1.0。作者说明收录了来自 Paleobiology Database 并以文献补充的资料。该说明建立数据来源线索，底层数据库的确切快照及具体来源许可未核。 [Zenodo 原发行](https://zenodo.org/records/24168231) · [原始清单](https://zenodo.org/api/records/24168231) · [DataCite 登记](https://api.datacite.org/dois/10.5281/zenodo.24168231)

| 发行组件 | 作者所述交付 | 发行清单字节数及本批访问结果 |
| --- | --- | --- |
| `TableS1_occurrences.csv` | 按分类身份组织的化石出现表 | 970,138，匿名 HEAD 200 |
| `TableS1_age_references.csv` | 化石年龄估计的参考出处 | 5,183，匿名 HEAD 200 |
| `TableS1_HernandezMora_et_al.xlsx` | 包含化石出现、年龄出处、说明工作表的组合交付 | 106,546，匿名 HEAD 200 |
| `README.txt` | 配套说明 | 4,823，清单登记 |

三个 HEAD 的长度均与官方清单一致。MD5 保留仓储声明，未对传输文件计算摘要。作者将地质年龄描述为根据公开地层对比和测年约束估计的上下限。年龄出处文件为解释化石出现的年代证据，工作簿与 CSV 是否逐值相同、精确地质年龄和引用所涉出版 DOI 均未进一步确认。 [作者格式说明与清单](https://zenodo.org/api/records/24168231) · [响应头收据](source_receipts.json)

## PANGAEA 古花粉合集

DataCite 登记合集 `10.1594/pangaea.898616` 的资源类别为 `Collection`，它以 `IsSupplementTo` 指向独立论文 `10.5194/essd-12-119-2020`。Crossref 的论文在线日期为 2020-01-22。以下三条数据 DOI 均在登记中声明 `IsPartOf` 指向同一合集。2019 是各件登记出版年，1959-06-17 至 2011-08-11 是原登记的实采日历时间，题名的「约过去 40 ka」描述古记录覆盖。三个版本数字字段均为空。 [合集登记](https://api.datacite.org/dois/10.1594/pangaea.898616) · [论文登记](https://api.crossref.org/works/10.5194/essd-12-119-2020)

| 固定数据 DOI | 科学交付 | 官方附件名及匿名 HEAD 长度 |
| --- | --- | --- |
| `10.1594/PANGAEA.898389` | 按分类口径整理的化石花粉计数 | `Siberia_pollen_counts.tab`，1,833,075 字节。 [原发行](https://doi.pangaea.de/10.1594/PANGAEA.898389) |
| `10.1594/PANGAEA.898397` | 化石花粉相对组成 | `Siberia_pollen_percentages.tab`，3,740,355 字节。 [原发行](https://doi.pangaea.de/10.1594/PANGAEA.898397) |
| `10.1594/PANGAEA.909360` | 地层序列的定年证据 | `Siberia_pollen_dating_data.tab`，184,139 字节。 [原发行](https://doi.pangaea.de/10.1594/PANGAEA.909360) |

三个附件地址来自相应发布页的正式 `rel=item` 链接，匿名 HEAD 均返回 200 和对应文件名。各发行页和 DataCite 均登记 CC BY 4.0。合集关系证实共同交付背景，样本级配对、计数与百分比之间的可逆关系、个别来源许可及某个样本的定年证据仍待查。化石出现、计数、相对组成和年代约束应保留各自的科学角色。 [三件授权与响应头](source_receipts.json)

## 执行和复跑

固定回放 19 次请求全部为 HTTP 200。六条文件访问均使用 HEAD。PANGAEA 的发布页只在最终回放中读取页头开头 10 KiB，以核对附件与许可链接；回执摘要标明是页头前缀。包内不保存地址空间坐标或采样地明细，没有下载数据载荷。 [公开响应回执](source_receipts.json)

`review.json` 保存各交付身份和待验证边界。`verification.json` 保存 7 组离线核验。四个负例覆盖假定工作簿等价、计数附件被替换为百分比附件、将定年视为另一套化石观测，以及把合集成员关系视为样本配对。正式资产准入、实测数量和任何生命起源推断未在此轮进行。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch26/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch26/verification.json
```
