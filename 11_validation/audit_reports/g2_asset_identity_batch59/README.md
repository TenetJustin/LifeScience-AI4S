# M1-SCI-03 · WorldCover 地图署名与验证报告发布范围

基于 `0bc80a715e31709b5e26daa6e50b83fb62ab3d00`，继承 P08A-09 上轮验证报告身份与日期。此次聚焦报告、数据产品和参照记录各自的发布角色与引用声明。 [前轮报告身份](../g2_asset_identity_batch58/README.md) · [本轮结构化裁定](review.json)

## 已核发布与引用范围

- ESA 项目说明称 ESA 发起 WorldCover，由项目联盟生产 2021 地图，地图于 2022-10-28 发行。项目目录将 DOI `10.5281/zenodo.7254221` 列在地图的数据引用段，明确以 “To cite these maps as data source in your publication” 界定对象，并给出署名模板 “© ESA WorldCover project [year] / Contains modified Copernicus Sentinel data ([year]) processed by ESA WorldCover consortium”。引用 2021 v200 地图时，产品参考年为 2021，推荐题录年份为 2022。 [项目说明](https://esa-worldcover.org/en/about/about) · [地图官方引用规则](https://esa-worldcover.org/en/data-access#citation)
- AWS Open Data Registry 的结构化记录类型为 `Dataset`，列来源组织 VITO、CC BY 4.0，并链接 2021 v200 DOI 和地图引用说明。该记录没有链接 PVR V2.0。VITO 为这条分发目录所列数据来源组织，该字段无法确定验证报告的正式发布者或版权主体。 [AWS 数据登记](https://registry.opendata.aws/esa-worldcover-vito/) · [期次数据 DOI](https://doi.org/10.5281/zenodo.7254221)
- AWS 所链 VITO 公告经两次公开重定向指向目前的新闻入口，其显示日期为 2022-10-25，明确 Wageningen University 实施独立验证，并援引产品验证报告。ESA 项目目录进一步列明 Wageningen University 的统计验证和 IIASA 的空间验证。报告可按项目目录列出的题名、V2.0 版次、先前已核发行日 2022-10-25 与原始 URL 定位。正式报告发布者署名、独立推荐引文及具体复用许可仍待确认。 [VITO 原发布公告](https://remotesensing.vito.be/news/worldcover-taking-it-next-level) · [ESA 报告目录](https://esa-worldcover.org/en/data-access) · [PVR V2.0 定位](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)

DataCite 定点题名和数据集类型检索返回 0 条，Wageningen University 机构目录候选入口返回 403。先前已核 PVR 说明独立参照标签不会公开分发，当前没有新增独立样本 DOI 和许可证据。保留地图预检用途，暂不确认本地真值、参照复用权或正式试点。 [参照原审查](../../asset_pilot_precheck_next/reference_review.json) · [定点检索回执](source_receipts.json)

## 执行与复跑

2026-12-11，北京时间执行 8 条固定请求，5 次 HTTP 200、一次 302、一次 301、一次 403。两次 VITO 重定向分别记录，最终规范化 HTTPS 页面单独取证。未请求报告文件、图片、样点、坐标、方法程序或数据载荷。G2、G3 继续开放。 [固定回执](source_receipts.json) · [实际复跑](verification.json)

从仓库根目录运行。第一条重查公开题录及政策，在线状态和哈希可变化，后两条离线检查固定证据。 [取证程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch59/collect.py > /tmp/worldcover_citation_batch59_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch59/verify.py > /tmp/worldcover_citation_batch59_verify.json
cmp /tmp/worldcover_citation_batch59_verify.json 11_validation/audit_reports/g2_asset_identity_batch59/verification.json
```
