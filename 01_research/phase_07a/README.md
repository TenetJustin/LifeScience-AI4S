# Phase 07-A 科学元数据研究

Phase 07-A 原研究版 **0.1.0** · 完整历史归档 **1.0.0** · 公开仓库版 **1.0.1-public**。

本目录收录 Phase 07-A 已完成的研究成果和 GPT Phase 05 V0.2 上游输入。公开仓库版整理版本、链接和证据留存范围。历史版本及字节散列见 [archive_provenance.json](history/archive_provenance.json)。

| 路径 | 用途 |
| --- | --- |
| [phase07a_v0.1.0](phase07a_v0.1.0/) | [完整报告](phase07a_v0.1.0/phase07a_research_report.md)、[标准注册表](phase07a_v0.1.0/metadata_standards_registry.json)、[字段字典](phase07a_v0.1.0/common_metadata_dictionary.json)、[字段映射](phase07a_v0.1.0/standard_field_mapping.csv)、六个 JSON Schema、验证器、用例、历史结果及决策日志。 |
| [upstream/phase05_v0.2](upstream/phase05_v0.2/) | Phase 05 原始 ZIP 和展开的 16 个原字节成员。V0.1 基线、V0.2 修订及候选证据锚点随原包保存。目录名和压缩包内路径均标记为上游候选研究版。 |
| [evidence](evidence/) | 来源索引和字段证据索引。记录源 URL、版本、散列、状态、定位和必要摘录。完整原始响应的留存政策见 [公开提交检查](review/publication_review.md)。 |
| [history](history/) | 原研究与历史归档的标识、散列和修订溯源。 |
| [review](review/) | 冲突及未解决问题、历史独立复验、公开仓库独立复验、执行日志和任务状态。 |
| [research_originals](research_originals/) | 历史生成脚本和原归档审计脚本。脚本按当时的本地路径和全量归档编写，仓库复验采用以下入口。 |

## 运行验证

依赖 Python 3.12、jsonschema 4.26.0 和 referencing 0.37.0。在本目录执行，已安装依赖时无需联网。

```bash
python -B review/verify_repository.py
python -B phase07a_v0.1.0/validate.py
```

原研究的结构化测试报告和完整归档独立复验各自保留。当前仓库的复验另存 [repository_verification_report.json](review/repository_verification_report.json)，其注册表输入散列对应公开版。

## 合并依赖

- **Phase 03 与 Phase 06** 提供经科学签核的 A/E 分类树版本和正式编码规范。分类字段以独立引用接入，确认正式版本前保持待挂载。
- **Phase 05** 当前上游 V0.2 的 698 条记录是候选需求。等待正式数据类型目录后，按稳定 ID 和发布版本建立类型映射。本次测试采用的五条候选只是研究验证输入。
- **证据与权利** 以数据版本、字段指针和作用范围挂接。OpenNeuro 许可表述冲突，以及 HCA 发育阶段标签未复核，均见 [冲突清单](review/conflicts_and_open_issues.md)。专业载荷原生格式和逐用途授权需要按具体资源审查。
