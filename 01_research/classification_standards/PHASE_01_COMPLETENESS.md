# Phase 01 工程完整性检查

更新于 2026-12-10（北京时间）。覆盖 GPT 对比研究所列 14 套体系及相关机构案例。各体系保留独立的分类命名空间、原始代码、版本及源内定位。G1 一级分类决策开放，G3 规模化资源研究关卡尚未通过。 [任务追踪](../../TASK_TRACKER.json)

## 优先补档结果

| 材料 | 验收结果 | 具体证据或阻塞 |
| --- | --- | --- |
| GB/T 13745-2009 第 1 号修改单 | 已取得官方预览第 99 印刷页并逐条核对。2011-12-29 批准，2012-03-01 实施，14 项新增和 1 项删除。 | GB-AMENDMENT-1 由 GB-ONLINE 和 GB-PREVIEW-26 原件重建。 |
| GB/T 13745-2009 第 2 号修改单 | 已取得官方预览第 100 印刷页并逐条核对。2016-07-25 批准，2016-07-30 实施，新增二级代码 32032 及 6 个下级代码。 | GB-AMENDMENT-2 由同一官方预览的下一页重建。 |
| 中国图书馆分类法第五版正式详表 | 已确认纸本身份，正式详表未取得。 | 国图馆藏查询返回 HTTP 503，出版社 ISBN 搜索回到通用目录。期刊所引国图第五版 Web 站点遭 CONNECT 403，Wayback 有 2013-07-21 记录，三次页面回放均返回 HTTP 503。日本国立国会图书馆确认第 5 版 ISBN 9787501343935，1019 页正文和 18 页前置部分。复旦详表附件返回 200、有 65 页、文件元数据为 2005-06-30，文件未声明版次。 |
| Scopus ASJC 数字代码表 | 已取得官方在线数字表，与既有历史结构化结果逐一核对 334 个代码、名称及大类。 | 官方在线页最后更新 2024-08-15。历史快照为 2021-03-01，历史页最后更新 2020-05-27。工作簿仍遭代理 CONNECT 403，生产版本和生效日期未披露。 [官方补证复核](../../11_validation/audit_reports/indexing_classification_next/README.md) |

[第 1 号修改单](/workspace/LifeScience-AI4S/07_evidence/derived_documents/GB-T-13745/GB-103.png) · [第 2 号修改单](/workspace/LifeScience-AI4S/07_evidence/derived_documents/GB-T-13745/GB-104.png) · [机器可读变更](GB_AMENDMENTS.json) · [中图法官方馆藏记录](https://ndlsearch.ndl.go.jp/books/R100000002-Ia1000102476) · [Elsevier 数字表历史快照](https://web.archive.org/web/20210301124134id_/https://service.elsevier.com/app/answers/detail/a_id/15181/supporthub/scopus/)

## 各体系的原件和结构化范围

| 体系 | 主要证据及版本 | 结构化验收范围 |
| --- | --- | --- |
| GB/T 13745 | GB-2009、GB-ONLINE、GB-AMENDMENT-1/2 | 95 条目视核对的基础表条目，含 62 个一级代码。独立变更集有 22 条修改动作。基础表其他深层条目留在 OCR 复核清单。 |
| NSFC | NSFC-2026、NSFC-A 至 H 和 T 下各原图 | 9 个科学部，97 条经目视核对的图像代码，包括 C01–C22、H01–H35、T01–T05 和部分子代码。T 类按受理代码登记。 |
| 研究生教育学科专业目录 | MOE-PDF-HUDONG，2022 | 国内学科门类、一级学科及专业学位类别，共 195 个节点。 |
| 中图法 | CLC-REV5-PDF、CLC-ISBN-NDL、CLC-FUDAN 等 | 第五版高校简表 Q/R/S 共 43 条。出版方正式详表仍缺。 |
| OECD FORD | FORD-2015，Frascati Manual 表 2.2 | 48 条。2007 OECD-FOS 另保留 48 条。 |
| ANZSRC 2020 | ANZSRC-FOR-XLSX、ANZSRC-TOA、ANZSRC-SEO、ANZSRC-FORD-XLSX | FoR 2,203 条、ToA 4 条、SEO 987 条，按维度分别保留官方定义和层级。 |
| LCC | LCC-OUTLINE、LCC-PUBLISHED-Q/R/S/T | Q/R/S/T 正式分册全文 2,229 页已归档，现结构化大纲 52 条。 |
| Web of Science | WOS-CATEGORIES、WOS-AREAS | 官方 Core Collection 类别 254 条，Research Areas 158 条。 |
| Scopus ASJC | ASJC-WAYBACK-15181、ASJC-PUBLISHER-OVERVIEW | 历史表 334 个数字代码及 5 个表列大类。SUBJAREA 四字母检索字段独立保存。 |
| OpenAlex | OPENALEX-V2-RELEASE 与同 tag 四个 CSV，v2.0.0 | 4,798 个领域、学科、分支和主题节点，核对官方主题 CSV 的父级列。 |
| MeSH | MESH-2026、MESH-2027 | 两个发布年度的描述符、官方 ScopeNote 和树号。保留源内一树号对应多描述符情况。 |
| EDAM | EDAM-OWL，1.25-20260626T1230Z | 具名 OWL 类、定义、弃用状态和直接子类关系。 |
| GO | GO-BASIC，releases/2026-07-26 | 48,340 个术语和 57,456 条显式 is_a 关系。原件保留其他关系。 |
| NCBI Taxonomy | NCBI-TAXONOMY-LINEAGES、NCBI-TAXDUMP-README | 51 个 TaxID 的核验样本，包含选定动物、植物的完整祖先链。采集范围为分类记录，当前工作包为有界样本。 |

版本、发布者、覆盖范围、失败请求、有效 URL、获取时刻、源文件 SHA-256 与实际归档路径可回查。 [来源和状态](SOURCES.json) · [证据注册表](../../07_evidence/evidence_registry.json) · [结构化计数](normalized/summary.json)

## 复核与映射

- 双遍 OCR 检查覆盖国标全部 105 个预览页及基金委 27 张原图。国标表 1 的 84 页产生 4,072 个候选行，其中 1,843 行在同页同位置的两遍识别中得到一致代码。基金委产生 1,426 个候选行，其中 1,279 行代码双遍一致。候选独立保存并标为需目视复核，计数包含 OCR 疑似误读或重复。 [图像核验统计](image_review/audit.json)
- ABS 对照表已转为 173 条官方对应、110 条官方部分对应。两个 2020 旧 FoR 标签与 2025 工作簿不同，一条为 N/A。均逐行留存差异。另保留 8 条 GPT 跨体系研究候选等待科学复审。 [映射表](../../02_taxonomy/classification_mapping.csv) · [ABS 差异审计](../../11_validation/audit_reports/phase_01_abs_crosswalk.json)
- 六位 FoR 字段的 E、F 原列已另外导入 139 条明示纳入和 28 条明示排除。逐条登记 2020 对照书定位，并保留与规范化端点名称不同或缺失的记录。输入哈希、组级历史结果和两个导入模式已复跑。 [字段账本](normalized/anzsrc_ford_field_constraints.json) · [复跑报告](../../11_validation/audit_reports/authority_field_import_next/README.md)
- 数据结构、证据哈希、边引用、命名空间、代码与修订单，以及可复跑输出由程序检查。 [本轮程序化验收](../../11_validation/audit_reports/phase_01_followup_integrity.json) · [分项问题](../../11_validation/issue_registry.json)

国标已取得官方预览原件，独立 PDF 下载仍需验证码。基础版深层学科及基金委剩余子代码保留待目视核验状态，双遍 OCR 一致性只支持安排复核优先级。
