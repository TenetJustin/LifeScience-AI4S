# 分类、标准与 Schema 的修订记录

| 对象 | 版本与关联文件 |
| --- | --- |
| Phase 05 候选研究 | [V0.1 基线](../upstream/phase05_v0.2/phase05_batch02/baseline/) 和 [V0.2 研究注册表](../upstream/phase05_v0.2/phase05_batch02/data_demand_registry_v0.2.csv) 保持原字节。两版分别有 698 个唯一 ID，161 条内容修订，A/E 路径列一致。 [候选分类决策](../upstream/phase05_v0.2/phase05_batch02/classification_decisions_batch02.csv) · [类型修订](../upstream/phase05_v0.2/phase05_batch02/data_type_refinement_batch02.csv) |
| 标准版本 | DataCite 4.6、4.7 分别作为对照及采用基准。ISA 模型 1.0 和 v1.1 文档，REMBI 论文和仓库模型 1.5，BIDS 1.11.2 与测试资源自报 1.0.0，分别记录。Darwin Core 检测状态和 MIxS、MIAPPE 适用版本见注册表及原证索引。 [标准注册表](../phase07a_v0.1.0/metadata_standards_registry.json) · [来源索引](../evidence/source_index.json) |
| Schema 0.1.0 | 分类号独立持有，拒绝 DREQ 候选号。访问范围、政策与访问观察有独立字段。现场检测、归包、资产版本、衍生及生成分开建模。日期与 URI 检查和负例修订来自原开发记录。 [原决策日志](../phase07a_v0.1.0/decision_log.md) |
| 历史归档 1.0.0 | 在原始 0.1.0 的基础上增加输入档案索引、原始响应留存、冲突清单和独立复验。原归档内 10 个机器可读文件经过逐字节重建。中间草稿未保存为独立的工程发布。 [归档溯源](archive_provenance.json) · [历史独立复验](../review/independent_verification_report.json) |
| 公开仓库版 1.0.1-public | 增加上游原件的可浏览副本、公开来源索引及仓库复验，将四个历史跳转改为固定入口。版本号为仓库留存版，Schema 版本仍为 0.1.0。 [公开提交检查](../review/publication_review.md) |
