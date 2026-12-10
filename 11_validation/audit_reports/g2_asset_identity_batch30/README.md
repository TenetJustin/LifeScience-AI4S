# 第 97 条夜空亮度和鸟类观察发行核验

固定基线为 `9a815858aaa8d81b9b147bb6d9b4c5402e891561`。本批核对已有的 GFZ 夜空亮度图集及 Dryad 鸟类观察归档。第 97 条保持「局部条件相同」候选。鸟类观察与环境资料配对的研究仍保留第 96、97 条竞争。G2 继续开放。 [原科学判断](../../../02_taxonomy/science_review/g2_batch33/README.md)

## GFZ 夜空亮度图集 1.1

数据 DOI `10.5880/gfz.1.4.2016.001` 的 DataCite 与出版者均报告版本 `1.1`。登记字段区分 `Issued` 2016-01-01、`Created` 2026-05-29 和 `Updated` 2026-10-23。资料以 `IsSupplementTo` 关联独立图集论文 `10.1126/sciadv.1600377`。固定发行登记 **CC BY-NC 4.0** 和公开访问，商业复用权限仍需按许可逐用途审核。 [GFZ 原发布](https://dataservices.gfz.de/10.5880/gfz.1.4.2016.001/supplement-to-the-new-world-atlas-of-artificial) · [GFZ 出版者元数据](https://dataservices.gfz.de/10.5880/gfz.1.4.2016.001/supplement-to-the-new-world-atlas-of-artificial/metadata/datacite.json) · [DOI 登记](https://api.datacite.org/dois/10.5880/gfz.1.4.2016.001)

发布者的主分发入口匿名 HEAD 返回 302、随后 URI 返回 301，指向公开数据目录。目录明确列 `World_Atlas_2015.zip`，该 ZIP 匿名 HEAD 返回 200，记录 684,266,450 字节、ZIP 类型和 2019-11-18 的 HTTP Last-Modified。文件时间是分发方的响应字段，独立于登记日期。本批只核到外部图集 ZIP，还未确认包内栅格、SHA-256 或鸟类观测中实际使用的具体图层。现有证据支持物理暴露背景的角色。 [官方对象目录](https://datapub.gfz.de/download/10.5880.GFZ.1.4.2016.001/) · [分发回执](source_receipts.json)

## Dryad 鸟类观察 v9

Dryad 数据 DOI `10.5061/dryad.dbrv15dzc` 的公开版本元数据指向内部发行资源 `92694`，对应 **v9**，登记出版日为 2020-11-20。API 原样分别记录 `visibility=public` 和 `versionStatus=submitted`。数据 DOI 与 Dryad 发布登记共同列 **CC0 1.0**，原著关系指向论文 `10.1038/s41586-020-2903-7`。 [数据 DOI 登记](https://api.datacite.org/dois/10.5061/dryad.dbrv15dzc) · [固定版本 API](https://datadryad.org/api/v2/versions/92694)

固定版本文件 API 收录 10 件组件并登记 SHA-256。其中包括 NestWatch 观察资料 CSV、另列的性状与结局 CSV、以及配套说明。档案中还有一件参考树和若干其他独立文件。对所列性状与结局 CSV、NestWatch 配套说明各查两个官方分发入口的匿名 HEAD，网页路由均返回 403，文件 API 路由均返回 401。保留发布者的文件摘要；实际文件取得、内部样本对应和本地摘要均待核。 [精确文件清单](https://datadryad.org/api/v2/versions/92694/files) · [访问回执](source_receipts.json)

鸟类论文 Crossref 的参考文献 `2903_CR32` 指向 GFZ 图集的论文 `10.1126/sciadv.1600377`。这一引用提供来源线索；Dryad 发布的公开题录及论文登记没有将具体观测记录绑定到 GFZ 数据 DOI 的 `1.1` ZIP。Dryad 的 CC0 声明适用于其本次归档，GFZ 分发的非商业许可单列。记录继续区分物理背景、野外观察配对及生态结局，样本匹配与因果仍待证。 [鸟类论文登记](https://api.crossref.org/works/10.1038/s41586-020-2903-7) · [GFZ 图集论文登记](https://api.crossref.org/works/10.1126/sciadv.1600377)

## 执行与复跑

固定回放 17 条请求，11 次返回 200、两次 403、两次 401、一次 302、一次 301。未请求科学数据正文，未保留观察位置或具体时空条件。`verification.json` 保存 7 组离线核验与四个负例，涉及公开访问推定商业许可、论文引用推定精确版本输入、摘要推定实测文件以及公开题录推定文件可匿名获取。 [结构化裁定](review.json) · [实际复验结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch30/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch30/verification.json
```
