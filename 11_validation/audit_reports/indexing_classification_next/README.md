# Phase 01.06 文献索引分类研究验收

沿用 `8022d4da6bb323c375c28c67998388efd4069b7b`。本轮核对了 12 件留存原件的字节数和 SHA-256。线上取得 6 条 HTTP 200 回执，另保留 3 条代理连接失败。Elsevier 官方支持站新增可读取的数字表，已与既有历史网页逐条对照。 [原证与验证回执](verification.json)

## Web of Science

- **Subject Categories** 是 Core Collection 所列的来源出版物类别。一个来源可同时分到多个类别，来源中的文献记录继承这些类别。适合做文献检索与来源版图的参考。官方文章 27505726032017 的在线表和留存表逐行一致，已核对 254 个类别。 [Clarivate 类别官方原文](https://webofscience.zendesk.com/hc/en-us/articles/27505726032017-Web-of-Science-Subject-Categories)
- **Research Areas** 是各 Web of Science 产品数据库共享的主题检索方案，支持跨库检索和分析。原文表 38543541713169 复核 5 个大类与 153 个细类，其中有 Life Sciences & Biomedicine。Core Collection 的 Ecology 与 Research Areas 的 Environmental Sciences & Ecology 展示了同一主题词所在聚合范围的差异。两套数据各保留原命名空间，网页 `updated_at` 保存文章更新时间，正式发行号未公布。 [Clarivate Research Areas 官方原文](https://webofscience.zendesk.com/hc/en-us/articles/38543541713169-Research-Areas)

## Scopus ASJC

Elsevier 说明 ASJC 对 Scopus 收录的连续出版物题名分类。内部人员在设置收录时根据出版物宗旨、范围与刊载内容赋类。项目可把 ASJC 用于来源和题录主题参照。具体数据资产的主题、观测对象及用途需要独立证据。官方 Advanced Search 的 `SUBJAREA` 字母代码是独立检索命名空间，例如生命科学检索组的 AGRI、BIOC、IMMU、NEUR、PHAR。数字分类表将 1100、1300 归入 Life Sciences，2700、3400 分别为 General Medicine、General Veterinary，归入 Health Sciences。对生物学与医疗主题存在多个参照入口，可保留源语义。 [赋类机制](https://www.elsevier.support/scopus/answer/what-are-scopus-subject-area-categories-and-asjc-codes) · [检索字段说明](https://www.elsevier.support/scopus/answer/how-can-i-best-use-the-advanced-search)

本轮沿官方主题说明的「Related answers」进入 Scopus ASJC 完整学科表。该页实时 HTTP 200，网页标注 2024 年 8 月 15 日更新。表列为 Code、ASJC category、Subject area。早期独立登记的 Elsevier 答文 15181 于 2020 年 5 月 27 日更新，Wayback 于 2021 年 3 月 1 日留存。逐条比对两页的代码、名称和大类，均为 334 个唯一四位数字码与 5 个大类，本轮未见增、删、改。2024 页面更新时间是可验证的文档属性，所附 ASJC1.xlsx 和开发者数字表因代理 CONNECT 403 仍不可读取，生产投放版本编号或生效时间继续待证。 [Elsevier 当前可访问支持页](https://www.elsevier.support/scopus/answer/what-is-the-complete-list-of-asjc-subject-areas-in-scopus) · [历史答文 15181 的归档](https://web.archive.org/web/20210301124134id_/https://service.elsevier.com/app/answers/detail/a_id/15181/supporthub/scopus/)

## OpenAlex 对照

OpenAlex 正常运作时把预测主题分配给作品。官方主题说明中，有足够元数据的作品可获至多三个预测主题，另有未能赋类的情况。归档发布 v2.0.0 的标签 CSV 核对 4 个 domain、26 个 field、252 个 subfield、4,516 个 topic，合计 4,798 个节点。该发布说明讨论 2026 年 10 月模型替换，项目固定使用发布标签文件。其后官方帮助页单独记录 2026 年 11 月主题名称和父级迁移，持续核查时分别记录分类器版本与分类结构快照。可使用 topic 或父级帮助定位候选，正式数据主路径仍由科学内容与证据支持。 [OpenAlex 主题说明](https://help.openalex.org/data/topics/) · [OurResearch v2.0.0 发布](https://github.com/ourresearch/openalex-topic-classification/releases/tag/v2.0.0)

## 验收建议与复跑

建议将 01.06 研究任务登记完成。已有可回查的原证覆盖赋类对象、组织用途、生命科学入口、不同源版和项目应用边界。01.09–01.11 的资料缺口、正式版本核验、全量结构化及跨标准语义验收照原约定继续。

1. 从证据索引授权位置读取外置原件，用 `sha256sum` 和 `wc -c` 比较回执。用两条官方 Clarivate 文章 API 解码 JSON 中的 `article.body`，比较实时与留存分类表。
2. GET Elsevier 当前可访问支持页，提取标题为 Code、ASJC category、Subject area 的 HTML 表。对历史答文中间表头 Field 按列对照，规范化单元格空白后比较 `code → [label, area]`。对照表按代码排序、以紧凑 JSON 形式生成 SHA-256，存于回执。HTML 动态包装变动时以表内逐行结果为准。
3. 在指定标签读取 OpenAlex 四级 CSV，以 ID 集合核查项目 `normalized/nodes.jsonl.gz` 对应分层。线上帮助页的后续迁移说明单独登记。
