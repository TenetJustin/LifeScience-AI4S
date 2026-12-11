# M1-SCI-03 · AnimalTraits 性状文件和 FRA 2025 报告分发

基线为 `2bbf0e9ba65d545adc734f1064cc51f0829a7aea`。本轮仅为已有两项测试补查版本、官方文件清单、许可和响应头。 [AnimalTraits 前批](../../../02_taxonomy/science_review/g2_batch1/adjudications.json) · [FRA 前批](../../../02_taxonomy/science_review/g2_batch7/review.json) · [结构化裁定](review.json)

## AnimalTraits v1.0.6 与 v1.0.7

| 发行 | 版本证据和独立归档 |
| --- | --- |
| v1.0.6 | DOI `10.5281/zenodo.6354650`，发行登记日期 2022-02-23，Zenodo 记录创建日期 2022-03-14。归档 `animaltraits.github.io-1.0.6.zip` 登记为 2,105,675 字节。 [Zenodo 清单](https://zenodo.org/api/records/6354650) · [DataCite](https://api.datacite.org/dois/10.5281/zenodo.6354650) |
| v1.0.7 | DOI `10.5281/zenodo.6468938`，发行登记日期 2022-02-23，Zenodo 记录创建日期 2022-04-18。归档 `animaltraits.github.io-1.0.7.zip` 登记为 2,106,096 字节。 [Zenodo 清单](https://zenodo.org/api/records/6468938) · [DataCite](https://api.datacite.org/dois/10.5281/zenodo.6468938) |

两版 `observations.csv`、`observations.xlsx` 和 `column-documentation.csv` 的登记大小与 MD5 分别相同，两个版本的项目 ZIP 名称、大小与登记 MD5 不同。两个确切 CSV 的匿名 HEAD 均返回 200 和 1,644,415 字节。登记 MD5 及相同响应头足以定位资产和制定后续核验计划，未实测两个文件的内容是否相同。 [文件级来源与响应头](source_receipts.json)

两个 Zenodo 记录均写 `other-open`，DataCite 均只登记 Open Access。v1.0.7 清单附有独立 `LICENSE`，在线读取的公开文本为 CC0 1.0，实算 MD5 与该文件登记一致。v1.0.6 清单没有同一条款文件，本轮未核得旧版单独适用的标准许可。两个版本中有关底层来源的权利仍须按实际使用对象定位。 [v1.0.7 官方许可文件](https://zenodo.org/api/records/6468938/files/LICENSE/content)

直接科学对象为整理的动物体质量、代谢率和脑大小性状及字段说明。是否覆盖需独立登记的跨动物类群不可拆汇编，仍得查目标记录和来源，保留前批候选。

## Global Forest Resources Assessment 2025

精确 DOI `10.4060/cd6709en` 对应 Crossref 的 edited-book。FAO Open Knowledge 条目 `090d2fbb-32a6-412b-a3b8-1ce5c5905df2` 及 ORIGINAL 文件包 `8184393e-6387-4a7a-b683-b82e930d7b62` 将报告定位至两个实际原件。条目许可为 CC BY 4.0。 [Crossref 记录](https://api.crossref.org/works/10.4060/cd6709en) · [FAO 公开条目](https://openknowledge.fao.org/server/api/core/items/090d2fbb-32a6-412b-a3b8-1ce5c5905df2) · [官方文件包](https://openknowledge.fao.org/server/api/core/bundles/8184393e-6387-4a7a-b683-b82e930d7b62/bitstreams?size=8)

| 官方报告文件 | 登记字节数 | 受查 HEAD |
| --- | ---: | --- |
| `cd6709en.pdf` | 8,585,230 | 200，返回 JSON 媒体类型且无内容长度，未据此确认 PDF 字节 |
| `cd6709en.html` | 82,114 | 302，重定向指向同一条目的命名 HTML 入口，本轮未跟随 |

FAO 数据平台说明允许下载选定国家和地区的报告表。前批所引表 56–58 是生产为首要指定用途的森林面积，需要与实际木材产量、碳存量及碳通量分别登记。精确资料库条目和条款只绑定报告，本轮未获取该面积子集的独立版本、用途许可、下载对象和实际行。总体报告与数据组件保持原候选边界。 [前批指标裁决](../../../02_taxonomy/science_review/g2_batch7/README.md) · [FAO 数据平台说明](https://www.fao.org/forest-resources-assessment/data/en)

## 实际运行

2026-12-11 北京时间 01 时最终执行 15 项公开取证，14 项 HTTP 200、1 项 HTML HEAD 302。数据平台入口起初返回 301，使用官方重定向给出的末尾斜杠 HTTPS URL 复验。7 项离线断言全部通过。未下载性状表、项目 ZIP、森林报告载荷及数据子集，未有正式准入，G2 保持开放。 [原证回执](source_receipts.json) · [离线复验](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch15/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch15/verify.py
```
