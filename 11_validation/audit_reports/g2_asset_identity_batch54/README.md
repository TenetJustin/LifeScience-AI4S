# M1-SCI-03 · Dryad 鸟类群落 v1 的组件、清单与论文

基于 `db7de5532c463cc47d5a8c5e5722845a694636cd`，补核 G2 第 54 批已有的鸟类群落档案。沿同一产品 DOI 固定出版者版本记录、单文件清单、旧组件登记和论文版次。既有 A06.03.02 / E02.02.01.02 复核继续适用。 [前轮科学审查](../../../02_taxonomy/science_review/g2_batch54/README.md) · [本轮裁定](review.json)

## 数据版本与组件

- `10.5061/dryad.53p48` 对应 Dryad v1，固定版本目录号 `16285`，发布日期 **2016-04-26**。Dryad 版本接口另报 2020-06-30 为目录最后修改日，状态原值为 `submitted`。DataCite 另有同一天的 `Issued` 和 `Available` 记录。修改时间、状态字段、发布记录和分类决定分别保留。数据产品在 Dryad 和 DataCite 均登记 CC0 1.0。 [Dryad 数据题录](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.53p48) · [Dryad 固定 v1](https://datadryad.org/api/v2/versions/16285) · [DataCite 数据登记](https://api.datacite.org/dois/10.5061/dryad.53p48)
- v1 目录列一条 `data-files.zip`，文件记录号 `56821`。目录和单文件元数据均声明 22,856 字节、MD5 `30381e499334d34799ff208d425a136f`。单文件标识、摘要和大小仅源于出版者清单。未下载 ZIP，未实算摘要或核验内部成员。概念 DOI 的登记大小另为 43,905 字节，差异原因仍待证。 [v1 目录](https://datadryad.org/api/v2/versions/16285/files) · [单文件元数据](https://datadryad.org/api/v2/files/56821)
- `10.5061/dryad.53p48/1` 的注册类型为 `DataFile`，通用类型 `Other`，`IsPartOf` 指向数据集 DOI，独立版本字段为空，登记 CC0 1.0 与 22,856 字节。组件 DOI 的 HEAD 返回旧 HTTP 资源入口。单独核对 HTTPS 对应入口返回 301 指向整个数据集页。该组件与文件 56821 的大小相符，直接身份关系仍缺明确指针。 [组件原登记](https://api.datacite.org/dois/10.5061/dryad.53p48/1) · [严格 HEAD 与目录回执](source_receipts.json)

## 独立论文与已证范围

Dryad 指向论文 `10.1111/ecog.02306` 作为 `primary_article`。Crossref 登记论文 2016-06-03 在线发表，列于 2017 年 5 月第 40 卷第 5 期。正式发表版的许可栏指向 Wiley 条款。Wiley 直接入口 HEAD 返回 403，论文具体复用条款仍待核。数据或组件的 CC0 只在各自登记范围内引用。发布元数据维持群落组成随时间变化这一直接交付，同地点共存细节、种间互作与因果关系需要各自的证据。 [Crossref 论文题录](https://api.crossref.org/works/10.1111/ecog.02306) · [逐项裁定](review.json)

## 实际执行与复跑

2026-12-11 北京时间定点请求 10 次，分别为 7 次 HTTP 200，1 次 302，1 次 301 和 1 次 403。跳转均未自动跟随。只保留元数据字段与回执哈希，未获取科学文件或论文正文，未保存位置与采样方法。正式准入、G2 和 G3 均维持开放。 [取证回执](source_receipts.json) · [实跑检查](verification.json)

以下从仓库根目录运行。第一条向当前公开服务请求同一组题录，在线状态与哈希可变化。后两条离线回放固定回执。 [取证程序](collect.py) · [离线检查](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch54/collect.py > /tmp/dryad_v1_batch54_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch54/verify.py > /tmp/dryad_v1_batch54_verify.json
cmp /tmp/dryad_v1_batch54_verify.json 11_validation/audit_reports/g2_asset_identity_batch54/verification.json
```
