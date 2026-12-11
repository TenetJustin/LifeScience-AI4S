# M1-SCI-03 两个压力案例的资产身份复核

以 `a43124bd50640c6975553c278853c1aa532300f5` 和 G2 压力案例账本为基线。本轮只读官方出版说明、版本题录和清单元数据，完成原始发表记录定位和上游日库存定位。两个历史案例的正式资产绑定仍开放。 [压力案例账本](../../../02_taxonomy/m1/stress_review.json) · [裁定记录](review.json)

## P03-24 四腔心脏疾病虚拟队列

PLOS 原论文的 Data Availability 和 Methods 下的 Database format 指向 DOI `10.5281/zenodo.3890034`。该精确发行记录于 2020-06-11 发布，登记为 Dataset，许可为 CC BY 4.0。Zenodo 题录列出 `01.tar.gz` 至 `24.tar.gz` 共 24 个模型容器。论文说明每个容器均含同一个网格的粗细两种分辨率。本轮只读官方文件名、大小及公布的校验值，未读取容器内容。 [原论文及数据可用性](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0235145) · [发行记录](https://zenodo.org/api/records/3890034)

DataCite 将记录 DOI 指向概念 DOI `10.5281/zenodo.3890033`，关系为 `IsVersionOf`，版本字段留空。Zenodo 历史接口仅列出同一个发行记录，`version=null`、`revision=2`。发布平台的原始版本指南说明，更新文件需另建有独立持久标识的新记录。不同网格分辨率同属该发行，记录修订字段无法确认历史称呼 `v2`。补查 Cardiac Atlas 官网的精确名称查询返回空，拟查阅的 KCL 公共记录路径返回 403，其内容和是否为目标条目未核。保留原报告 v2 的 A/E 首选为空；原论文发布的 DOI 可供主线另立替换压力案例。 [DataCite 版本关系](https://api.datacite.org/dois/10.5281/zenodo.3890034) · [Zenodo 版本历史](https://zenodo.org/api/records/3890034/versions) · [Zenodo 发版规则](https://help.zenodo.org/docs/deposit/manage-versions/)

## P03-21 综合生命科学开放文献语料

NLM 的现行说明记录，2026-08-26 旧 PMC 文章数据的 FTP 和云旧版文件完成迁移。当前云分发将文章版本放在同一公开 S3 桶，提供逐版本 JSON 元数据和每日库存。已精确定位 `2026-12-10T01:00:00Z` 的库级库存索引，HTTP 200，索引列有 11 个库存组件。索引中的 `version=2016-11-30` 为 S3 库存格式字段。官方说明指出日库存会滞后于当前桶状态，只保留 30 天；本包保存了索引获取时间、SHA-256 和关键字段。 [NLM 迁移公告](https://pmc.ncbi.nlm.nih.gov/tools/ftp/) · [PMC 云元数据和版本规则](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/) · [库存索引](https://pmc-oa-opendata.s3.amazonaws.com/inventory-reports/pmc-oa-opendata/metadata/2026-12-10T01-00Z/manifest.json) · [桶的技术说明](https://pmc-oa-opendata.s3.amazonaws.com/README.txt)

该时间戳固定了上游库存元数据。这个索引尚未提供项目限定的生命科学语料范围、逐版本许可快照或项目子集发行。候选 A00.01.02 / E00.01.02 继续保持条件性。形成项目语料前，须先冻结纳入与排除规则、检索和去重规则、撤稿与版本处理、逐条复用许可，以及带日期和哈希的子集清单。本轮未下载库存组件或文章正文。 [NLM Open Access Subset 使用说明](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/)

## 实际运行与复跑

2026-12-11 00:32（北京时间）共 12 次 GET，11 次 HTTP 200、KCL 路径 1 次 HTTP 403。9 项离线断言全部通过。未读取模型归档、库存组件或文章文件，未完成正式准入或批准 G2。 [来源收据](source_receipts.json) · [实际检查](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_next/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_next/verify.py
```

复跑默认验证已保存收据。在线同日库存索引会按 NLM 的保留期限退出分发，后续不可达时保留本轮历史获取事实并使用新时间戳作另一次证据记录。
