# M1-SCI-03 · GBIF 分类清单与 Retraction Watch 变更数据

以 `1d87e1c3a84fa445e55499f7152a46edf616451e` 为基线，为两个既有测试对象补核可精确定位的发布、分发响应和许可边界。 [结构化裁定](review.json)

## GBIF Backbone Taxonomy

GBIF 登记 `d7dddbf4-2cf0-4f39-9b2a-bb099caae36c` 为 CHECKLIST / TAXONOMIC_AUTHORITY，DOI 为 `10.15468/39omei`。DataCite 版权字段与 GBIF 均给出 CC BY 4.0；DataCite 的版本栏为空。发布者归档 README 明确命名 **2023-08-28 edition**。归档目录包含 Darwin Core Archive `backbone.zip` 和新增、删除、恢复等名称维护的配套文件；本轮仅定位归档和公开说明。 [GBIF 资产登记](https://api.gbif.org/v1/dataset/d7dddbf4-2cf0-4f39-9b2a-bb099caae36c) · [DataCite 权利登记](https://api.datacite.org/dois/10.15468/39omei) · [官方发行 README](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/README.html)

固定日版和 GBIF 默认 `current` 的 ZIP 入口均通过匿名 HEAD。两个响应记录长度 **971,465,842 字节**、ETag、Last-Modified 一致。本次仅复核响应头，内容仍未核。后续证据使用日期固定目录。该资产用于名称匹配和分类身份整合，不能据其条目推断地点出现、丰度或功能性状，延续 S04 名称清单反例。 [固定日版目录](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/) · [既有 S04 裁决](../../../02_taxonomy/science_review/g2_batch11/review.json)

## Crossref Retraction Watch

Crossref 官方说明确认收购和公开分发 Retraction Watch 数据，撤稿资料由 Retraction Watch 按工作日更新。仓库登记为 GitLab 项目 `61336882`。本次核验时 `main` 的最新记录定位到提交 `9ec8af5b5b63970280e0614fbe18fd793e67b25b`，固定 README 标明 CSV 生成于 2026-12-09。固定目录仅列 README 与 `retraction_watch.csv`，CSV 具有独立的 Git blob 标识。 [Crossref 官方说明](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) · [提交说明](https://gitlab.com/crossref/retraction-watch-data/-/blob/9ec8af5b5b63970280e0614fbe18fd793e67b25b/README.md)

固定提交的文件 API 与 raw URL 均匿名 HEAD 200。文件 API 的 `X-Gitlab-Size` 和 raw 的 `Content-Length` 对应 **68,760,034 字节**。GitLab 同时公布 `X-Gitlab-Content-Sha256`，已登记而未读取内容计算验证。文件 API 普通 `Content-Length` 属于 API 响应，本轮未用其替代 CSV 文件长度。归档规模、日期、哈希和可访问状态均以此次观测为据。 [固定文件页](https://gitlab.com/crossref/retraction-watch-data/-/blob/9ec8af5b5b63970280e0614fbe18fd793e67b25b/retraction_watch.csv) · [文件级回执](source_receipts.json)

Crossref 公告及协议 §2.1(b) 证实公开分发，协议将适用许可交由 Crossref 确定。其网页底注明示 CC BY 4.0 适用于网站内容。此次审查的固定发布说明和仓库未给此 CSV 的具体标准许可，后续再发布、训练或派生用途仍待取得适用条款。登记中的原论文 DOI、公告 DOI 与变更类型属于书目变更证据；实际公告范围和关联研究数据状态各自另核。 [公开发布公告](https://www.crossref.org/blog/news-crossref-and-retraction-watch/) · [公开协议，第 3 页](https://www.crossref.org/pdfs/retraction-watch-crossref-fully-executed-23-08-2023.pdf) · [既有撤回研究](../withdrawal_correction_design_next/README.md)

## 实际运行

2026-12-11 01:45:55–57（北京时间），11 个公开元数据或说明 GET 和 4 个精确 HEAD 全部 HTTP 200。7 项离线复验通过。未打开 ZIP 或 CSV 数据载荷，未正式准入，G2 保持开放。 [实际来源回执](source_receipts.json) · [离线检查](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch14/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch14/verify.py
```

在线命令需要 `pdftotext` 读取公开协议第三页。离线命令只重放已保存题录、发布定位和响应头；复验时新取回执应保留独立观测时间。
