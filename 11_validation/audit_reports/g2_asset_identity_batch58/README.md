# M1-SCI-03 · WorldCover v200 与正式独立验证报告

基于 `cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e`，补核 P08A-09 的 WorldCover 2021 v200 产品、验证报告以及参照资料的身份和使用范围。前次已核的报告封面、发行表和参照声明作为既有证据。本轮只重取公开题录和报告 HEAD。 [原独立参照复核](../../asset_pilot_precheck_next/README.md) · [既有参照角色审查](../g2_asset_identity_batch32/README.md) · [本轮裁定](review.json)

## 产品与验证报告的日期和权利

- WorldCover **2021** 是地图参考年。v200 的 DataCite 登记为 `10.5281/zenodo.7254221`，发行日 **2022-10-28**，许可 CC BY 4.0。ESA 资料页在数据集使用说明中链接同一许可，要求引用实际使用的数据。 [ESA 资料和许可](https://esa-worldcover.org/en/data-access) · [地图发行登记](https://api.datacite.org/dois/10.5281/zenodo.7254221)
- ESA 目录将 v200 对应到 **Product Validation Report V2.0**，并说明 Wageningen University 与 IIASA 分别承担统计、空间验证。前次封面核验载报告发行日 **2022-10-25**。本次报告 HEAD 返回 PDF、2,671,365 字节和 2022-10-29 的 Last-Modified。长度与前次取证一致，当前未读取文件或重算 SHA-256，ETag 只保存原值。报告题名的 DataCite 检索为 0 条，Crossref 返回的前四条中没有同题记录，独立登记 DOI 仍待证。 [ESA 验证发布页](https://esa-worldcover.org/en/data-access) · [PVR V2.0 入口](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf) · [报告及题名查询回执](source_receipts.json)
- 地图数据许可有独立证据。报告 HEAD 无许可字段，ESA 数据集许可段没有给出报告的复用授权。页脚链接的 VITO 通用条款没有指明这个报告或参照数据，报告许可与样本许可均保留待证。 [VITO 网站通用条款](https://vito.be/en/terms-and-conditions-use) · [权利裁定](review.json)

## 独立参照与旧报告边界

原报告 §2.1.1–2.1.2 将有 2015–2019 年记录的 CGLS-LC 来源与 2021 适配版明确区分。2021 为适配目标，具体记录的观察时期及是否与训练集分离尚未核实。报告说明该批参照标签不会公开分发。报告可作为验证方法的来源证据，暂无可取得且能用于本地评测的独立真值或相应使用授权。 [原报告声明与定位](../../asset_pilot_precheck_next/reference_review.json) · [先前已核报告正文范围](../../asset_pilot_precheck_next/README.md)

ESA 同页将旧 2020 v100 报告的显示标签写作 `Product Validation Report V1.0`，实际指向 `WorldCover_PVR_V1.1.pdf`，其 HEAD 返回 200。旧域名上的同名路径仍返回 503。旧报告、v200 文档与两代地图保持独立身份，不以旧报告补足 2021 样本适用范围。 [ESA 现链的历史报告](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/docs/WorldCover_PVR_V1.1.pdf) · [两个入口响应](source_receipts.json)

## 执行与复跑

2026-12-11 北京时间，8 条固定请求中 7 次 HTTP 200，旧域名 HEAD 返回 503。5 个 GET 对应公开 HTML 或登记 API，3 个 PDF 请求仅用 HEAD。未获取报告正文、影像、地点或样本数据，未启动真实试点。G2、G3 保持开放。 [请求回执](source_receipts.json) · [实跑验证](verification.json)

在仓库根目录执行。第一条重查固定入口，在线状态与哈希可能变化。后两条离线重放固定回执。 [采集程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch58/collect.py > /tmp/worldcover_pvr_batch58_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch58/verify.py > /tmp/worldcover_pvr_batch58_verify.json
cmp /tmp/worldcover_pvr_batch58_verify.json 11_validation/audit_reports/g2_asset_identity_batch58/verification.json
```
