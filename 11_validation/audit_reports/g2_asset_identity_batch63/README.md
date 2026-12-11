# M1-SCI-03 · Dryad 矩阵组件的版次和许可关系

基于 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7`，复核 DREQ-0234 已登记的父档案 `10.5061/dryad.nc95n` 及组件 `10.5061/dryad.nc95n/1`。此次只核身份、文件目录和权限，科学行轴仍沿用此前审查。 [前轮科学记录](../../../02_taxonomy/science_review/g2_batch60/README.md) · [本轮裁定](review.json)

- **父发行。** Dryad 发布目录 `13369` 对应 v1，发行日 2016-09-27，目录最后修改日 2020-06-24。Dryad 和 DataCite 均为父档案标注 CC0 1.0。DataCite 登记大小为 78,829 字节，Dryad 当期文件目录的合计大小为 56,584 字节。现有公开元数据不足以解释该差异。 [父记录](https://api.datacite.org/dois/10.5061/dryad.nc95n) · [固定 v1](https://datadryad.org/api/v2/versions/13369)
- **组件与文件。** `/1` 在 DataCite 登记为 `DataFile`，通用类型 `Other`，通过 `IsPartOf` 指到父数据集，独立版次为空，权利字段为 CC0 1.0。该 DOI 的严格 HEAD 302 至旧 HTTP 地址，其 HTTPS 对应入口 HEAD 301 至父数据集页。Dryad 按组件 DOI 作为独立数据集的查询返回 404。v1 自身的清单和单文件题录一致登记唯一工作簿 `51074`，56,584 字节及 MD5 声明一致，组件 DOI 登记大小也相同。直接 DOI 到文件编号关系缺少证据，未获取原件或实算摘要。 [组件登记](https://api.datacite.org/dois/10.5061/dryad.nc95n/1) · [v1 文件目录](https://datadryad.org/api/v2/versions/13369/files) · [单文件题录](https://datadryad.org/api/v2/files/51074)
- **权利范围。** CC0 官方说明涵盖复制和分发，组件许可记录只对应其登记对象。论文 `10.1111/btp.12421` 由 Dryad 独立列为 `primary_article`，2017-02-23 在线出版。Crossref 的论文正式版本许可项指向 Wiley 条款，其匿名 HEAD 返回 403。未核论文具体复用许可或实际工作簿文件的独立限制。 [CC0 官方说明](https://creativecommons.org/publicdomain/zero/1.0/deed.en) · [论文元数据](https://api.crossref.org/works/10.1111/btp.12421)

2026-12-11 北京时间执行 13 条定点请求，8 次 HTTP 200、两次 302、一次 301、一次 404 和一次 403。响应跳转均未自动跟随，文件正文、位置、方法和论文正文均未获取。G2、G3 保持开放。 [原始回执](source_receipts.json) · [实跑结果](verification.json)

从仓库根目录运行。第一条重查在线题录，后两条离线重放已保存的证据。 [收集程序](collect.py) · [独立检查](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch63/collect.py > /tmp/dryad_nc95n_batch63_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch63/verify.py > /tmp/dryad_nc95n_batch63_verify.json
cmp /tmp/dryad_nc95n_batch63_verify.json 11_validation/audit_reports/g2_asset_identity_batch63/verification.json
```
