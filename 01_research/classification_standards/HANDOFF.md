# Phase 01 工程交接

GPT 的权威体系对比研究已归档。2026-12-10 补档、逐项状态和剩余缺口见 [最新完整性检查](PHASE_01_COMPLETENESS.md)。所有条目应按源体系、版本和证据定位引用。一级分类由 G1 确认，规模化数据资源研究待 G3。

## 查找与复核资料

- [官方来源、版本及覆盖范围](SOURCES.json)
- [原件路径、精确 URL、哈希与获取时间](../../07_evidence/evidence_registry.json)
- [结构化节点和关系计数](normalized/summary.json)
- [开放问题和观察](../../11_validation/issue_registry.json)
- [本轮验收报告](../../11_validation/audit_reports/phase_01_followup_integrity.json)

| 体系或案例 | 可用于研究的工程产出 | 覆盖说明 |
| --- | --- | --- |
| GB/T 13745-2009 | SAMR 标准登记、105 页在线预览原始组成以及表 1 节选 | PDF 下载页要求验证码。已保存预览资产、两份官方修改单和核验后的 22 个变更动作。 |
| NSFC 2026 | 年度指南、申请索引、九部门全部 27 张官方代码图 | 部门索引、C/H 全部一级申请代码、T 全部受理代码及部分下级条目已核对。 |
| 中国图书馆分类法 | 国家图书馆作者的第四版、第五版述要。第五版于 2010 年正式出版 | 第五版述要及复旦大学、上海第二工业大学简表已归档。复旦简表 Q、R、S 条目已结构化，正式详表与最新版本状态待核验。 |
| OECD | 2015 Frascati Manual 表 2.2，以及 2007 FOS 工作文件 Annex 1 | 分别保留 FORD 和 FOS 的原生两级分类编号和名称。 |
| Web of Science | Clarivate Core Collection 分类和 Research Areas 两个官方表 | 各自保留表格位置及页面修订时刻。Research Areas 的五列提供来源内层级。 |
| Scopus | Elsevier 官方支持页中 SUBJAREA 的 4 组及 26 个四字母检索代码 | 另取得 Elsevier 历史数字表，334 个编码已核验。当前工作簿直连受阻。 |
| MeSH | NLM 2026、2027 发布年度描述符和树号 | 按版本保存位置、描述符和关系。2026 共用树号情况见问题注册表。 |
| EDAM | 1.25-20260626T1230Z 官方 OWL 和发布元数据 | 保留具名分类项、弃用属性和库内显式子类关系。 |
| 机构案例 | 北大生命科学学院、中科院生物物理所、MIT Biology、EMBL、剑桥和 NIH | 院系自述或官网科研单元快照。 |
| 教育部、ANZSRC、LCC | 教育部 2022 目录、ANZSRC 2020 FoR 等工作簿、LCC Q/R/S/T 官方大纲 | 教育部与 ANZSRC FoR 保留原代码和上下级；LCC 大类与子类已提取。 |
| OpenAlex、GO、NCBI Taxonomy | 官方文档原件 | 同时增加 OpenAlex 官方 v2 分类 CSV、GO 原始 OBO 和 NCBI Taxonomy 有界祖先链。 |

## 合并入口

1. 核对 GPT 原文与已完成的工程证据审查。 [审查记录](GPT_REVIEW.md)
2. 将经共同审查的对应关系写到映射表，保留源与目标版本、关系类型、证据、理由和复核人。 [映射表](../../02_taxonomy/classification_mapping.csv)
3. 对边界差异、未能支持的关系和应补原件登记 issue。四项建设目标对应的科学分类原则由 GPT 审查后进入 Phase 02。

归档原文及其索引只需 Python 3.12 与 curl 复跑采集。结构化还需要 pdftotext 和 Python 的 openpyxl，完整性验证需要 Python 的 jsonschema。来源站点内容可变化，依照已保全快照可离线重算本轮产出。
