# M1-SCI-03 第 47 批 LoveDA 许可冲突与作者声明时间

基线 `a2e57102682b81c0a940c65307bc0b5bb85c890a`。承接 LoveDA 的发布许可冲突，补核作者固定文档、Zenodo 数据版本与上游影像的当前公开条款。 [原空间评测复核](../phase04_spatial_split_evidence_next/README.md) · [结构化判定](review.json)

## 发行与作者声明时间

精确 DOI `10.5281/zenodo.5706578` 和概念 DOI `10.5281/zenodo.5706577` 各有公开登记，DataCite 的 `IsVersionOf`、`HasVersion` 可分别回查。Zenodo 目录只列 **一个公开发行**，API `revision: 12` 为该记录的修订字段，没有编号为 12 的独立数据发行。分别保留题录发行日 2021-10-15、仓储创建时刻 2021-11-17 10:04:11 UTC，以及 Zenodo 和 DataCite 随后的元数据更新时间。题录更新时间不能确定何时修改某条许可。 [精确发行](https://zenodo.org/api/records/5706578) · [版本列表](https://zenodo.org/api/records/5706578/versions) · [DataCite 精确注册](https://api.datacite.org/dois/10.5281/zenodo.5706578) · [概念注册](https://api.datacite.org/dois/10.5281/zenodo.5706577)

| 作者仓库固定提交 UTC | 本轮能确认的 README 声明 |
| --- | --- |
| [2021-10-14 03:47:14](https://github.com/Junjue-Wang/LoveDA/blob/eb2fa95f828ece4bbe498169beeaf684b215e120/README.md) | 在所核文本未见该精确 DOI、禁商用、CC BY-NC-SA 4.0 或 Google 地理使用指南链接 |
| [2021-11-17 10:14:40](https://github.com/Junjue-Wang/LoveDA/blob/122ac7126dba0c91562520bc88be0866f6d1aa38/README.md) | 四项声明齐全。提交时刻约在 Zenodo 记录创建后 10 分 28 秒 |
| [2026-08-29 01:32:43](https://github.com/Junjue-Wang/LoveDA/blob/ef294f40c1c29f24fbc010bc794ef148742af4dd/README.md) | 四项声明继续保留 |

Zenodo 原记录回链作者仓库，作者仓库的固定 README 又指回精确档案 DOI，可将声明定位到同一数据发行。此次能证实作者在入库当日已公开这段限制。首次编辑时间、当时全部许可原件及权利生效时间仍待证。 [原始收据](source_receipts.json)

## 各方声明与用途界限

Zenodo 平台结构化字段和两笔 DataCite 登记列 **CC BY 4.0**。Zenodo 作者正文及上述固定 README 列 **CC BY-NC-SA 4.0** 并禁止商用。作者 README 引用 Google 地理产品指南，现行指南针对 Google Earth 明确限制商业或宣传用途并要求归属。本批未获得底层影像的确切权利清单或单独授权，冲突保留。仓库级许可 API 返回 404，仓库元数据的通用许可字段为空。Zenodo 所列 `Datasheet.pdf` 的精确分发 HEAD 200，828,005 字节，只证分发对象与文件大小。 [Google 上游公开指南](https://about.google/brand-resource-center/products-and-services/geo-guidelines/) · [正式会议题录](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/4e732ced3463d06de0ca9a15b6153677-Abstract-round2.html) · [文件响应头](source_receipts.json)

## 执行与复验

正式请求共 17 次，14 次 200、两次 DOI HEAD 302、一次许可端点 404。全部不跟随重定向。作者 README 仅提取四个许可或来源锚点；未读取数据说明 PDF 正文、程序、图像、地点、实际标签、模型或数据包。G2、G3 保持开放。 [采集程序](collect.py) · [原始回执](source_receipts.json)

六项离线检查使用固定 Git 基线和 Python 标准库，含把记录修订号当作数据版本、用题录晚更新推首次许可日期，以及用结构化许可覆盖作者声明的负例。 [复验程序](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch47/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch47/verification.json
```
