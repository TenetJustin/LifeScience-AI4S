# 第 98 条森林景观指数的发行核验

固定基线为 `5c1025d6987cca7ecfe257d4dd4e000fdf4f357b`。本批复核已有的 Forest Landscape Integrity Index（FLII）与 Figshare 全球森林破碎化 v1。两者都提供景观空间结构的指标，不能用作实测物种迁移或保护成效的证据。第 98 条沿用局部条件相同的候选判断，G2 保持开放。 [原科学复核](../../../02_taxonomy/science_review/g2_batch21/README.md)

## FLII 原出版与地图发布

2020-12-08 的研究论文 DOI 为 `10.1038/s41467-020-19493-3`，交付说明指向作者站。更正 DOI `10.1038/s41467-021-20999-7` 修正论文表 2 中保护地类别 II 的森林面积。原论文的发表日与更正分别记录。作者下载页需要填写表单才能看见分发链接，公开预览已查阅，未提交表单。另一个候选 GFW API 路径返回 404。原始作者栅格的正式发行号、文件清单及再使用许可均待证。 [数据可用性声明](https://www.nature.com/articles/s41467-020-19493-3#data-availability) · [论文更正](https://www.nature.com/articles/s41467-021-20999-7) · [作者下载页](https://www.forestlandscapeintegrity.com/download-data)

现有 Re:wild 地图条目 `e2731a0273024529be24e68c9a1ba6da` 与 MapServer 的 `serviceItemId` 一致。条目元数据公开并引用同一 Nature 论文。服务响应自列 `SECURE`，能力为 `Map,TilesOnly,Tilemap`，`exportTilesAllowed` 为 `false`；没有测试瓦片访问。图层 0 报告名称 `flii_earth_20220113.tif`，只能作为地图内部图层线索。条目的许可、访问说明和服务版权字段为空。地图服务的登记时间、内部文件名及论文更正都不足以指认作者原始栅格发行。 [ArcGIS 原条目](https://www.arcgis.com/sharing/rest/content/items/e2731a0273024529be24e68c9a1ba6da?f=json) · [MapServer](https://tiles.arcgis.com/tiles/SYpad0iYlEFm2dV1/arcgis/rest/services/Forest_Landscape_Integrity_Index/MapServer?f=json) · [图层 0](https://tiles.arcgis.com/tiles/SYpad0iYlEFm2dV1/arcgis/rest/services/Forest_Landscape_Integrity_Index/MapServer/0?f=json)

## 全球森林破碎化 Figshare v1

发行 DOI `10.6084/m9.figshare.22951232.v1` 对应 Figshare 版本 1，API 的发布字段为 2023-06-12，观测代表年为 2000 和 2020。版本清单登记两张指标栅格及一个计算景观格局指数的配套文件。本批只读取文件名、字节数和发布者校验值。 [固定版本](https://api.figshare.com/v2/articles/22951232/versions/1) · [DataCite](https://api.datacite.org/dois/10.6084/m9.figshare.22951232.v1)

| 文件 | Figshare 文件 ID | 字节数 | Figshare 登记 MD5 |
| --- | ---: | ---: | --- |
| `FFI2000.tif` | 40688258 | 115,848,240 | `b95c43c636573f7394f3282a830a37c3` |
| `FFI2020.tif` | 40688306 | 115,848,238 | `2c4b713d218caf229fe4733c23baa281` |
| `Calculate landscape pattern index.R` | 40692662 | 961 | `1e509fb827c0fd9750a2f6ed8f12f660` |

早期探查对 `FFI2000.tif` 的目标 HEAD 曾返回 200，响应长度与清单相同。固定复跑中，三个对象的匿名 HEAD 都返回 302，跟随公开临时分发指向的 HEAD 均返回 403。临时签名地址未保存，也未执行 GET。版本网页返回 403，版本 API 返回 200。DataCite 声明 **CC BY 4.0**，固定 Figshare API 的许可字段为空，文件级再使用范围仍待核对。 [固定版本许可字段](https://api.figshare.com/v2/articles/22951232/versions/1) · [登记许可](https://api.datacite.org/dois/10.6084/m9.figshare.22951232.v1)

正式论文 DOI `10.1038/s41467-023-39221-x`，2023-07-11 发行，题名及四位作者顺序与 Figshare 版次记录吻合。论文的数据及代码章节链接到一个 Figshare 分享别名，正文未引用该发行的精确 DOI，分享别名本批返回 403。证据支持同一研究的出版与数据关联，尚未核实分享别名是否精确解析到 v1。 [论文原文](https://www.nature.com/articles/s41467-023-39221-x#data-availability) · [论文 Crossref](https://api.crossref.org/works/10.1038/s41467-023-39221-x) · [论文所列分享入口](https://figshare.com/s/21dbf1f50250aeb7f5a0)

## 复跑

- `source_receipts.json` 保存固定回放的 18 条来源，入口状态为 12 次 200、三次 302、两次 403 和一次 404。三次 302 的后续 HEAD 另列，均为 403。可读取的公开元数据保留当前响应 SHA-256，未下资产正文或提交表单。
- `review.json` 保存机器可读身份、实际分发边界、权利和未证字段。`verification.json` 保存 8 组检查，其中三项负例覆盖地图内部文件名冒充原始发行、未解析论文别名冒充精确版次和错误文件字节数。
- `collect.py` 可重查固定目录端点、已发布说明及匿名 HEAD。`verify.py` 检查固定快照，冻结结果与实时访问可能不同。

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch21/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch21/verification.json
```
