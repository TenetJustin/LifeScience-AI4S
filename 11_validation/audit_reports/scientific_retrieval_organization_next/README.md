# Phase 12 · 科学知识图谱与 RAG 数据组织

主计划 12.07 本批研究如何从开放书目及获准证据片段构建可审查的科学关系和引证。核验 7 项原典或官方资料、23 处定位，保留获取时点、响应状态和原件摘要。 [结构化研究与原证回执](retrieval_organization.json)

| 数据层 | 需要记录与核查的内容 |
| --- | --- |
| 书目及版次 | 保存作品标识、实际版次、发布或更新时间、关系方向和来源状态核验时刻。Crossref 撤回通知的 `update-to` 指向受影响文章。纠正、关注声明、撤回和未核分别记录。Crossmark 和撤回索引为空时保留覆盖不确定性。 [DataCite 关系类型](https://schema.datacite.org/meta/kernel-4.7/include/datacite-relationType-v4.xsd) · [Crossref Retraction Watch](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) · [Crossmark](https://www.crossref.org/services/crossmark/) |
| 片段及来源 | 冻结文本版次与摘要，保留原文短语或位置、上下文、处理活动及版本。来源镜像分别保留获取路径，同一源信息只作为一项独立贡献。索引、引文和内容转发的权利分别核查。 [W3C 文本定位](https://www.w3.org/TR/2017/REC-annotation-model-20170223/#text-quote-selector) · [PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom) |
| 科学陈述与关系 | 书目引文、作者陈述、派生关系、证据支持或反驳及模型推断分别保存。限定时间、地理对象、条件和分母。发现同范围支持和反驳时保留冲突记录，不以结果数量补足独立性。 [04.10 科学证据研究](../phase04_knowledge_methods_next/README.md) |
| 检索及回答 | 冻结评估时点可用及有权使用的语料，逐主张复查引证能否支持科学表述。对不能回答或有争议的问题保存拒答、冲突或附条件归因。检索相关性、片段覆盖和回答支持率要分开记录分母。 [NIST AI 600-1 §2.2 与 MS-2.5-003](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=35) · [TREC 2024 RAG 评测目录](https://trec.nist.gov/data/rag2024.html) |

对公开作品保留取得时戳、来源与授权范围。需要直接转引时核对实际片段权利，可提示读者查看获准展示的题录链接。新来源、不同发布及截止日之后的资料经条件复核，再纳入相应答案。可回查地保留历史更正和撤回，当前事实判断采用适用且已核范围。 [Phase 11 许可与用途研究](../training_rights_research_next/README.md) · [Phase 12 测试约定](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

## 复验与验收

按 `retrieval_organization.json` 所列官方 URL 和版本核对取证回执、摘要与定位。NIST PDF 的页码为物理顺序，可用 `pdftotext -layout` 核对。执行 `python -B 11_validation/audit_reports/scientific_retrieval_organization_next/check_examples.py -v` 可重跑 10 个合成用例。覆盖引文定位漂移、更正或撤回、未来证据、索引与转引权、作者陈述、证据不足、不同范围与同范围冲突，以及重复发布的证据计数。用例全部通过。 [实际回执](verification.log)

建议按独立研究范围验收 12.07。此次只核验规范和合成条件，无语料获取、模型训练或部署，真实检索效果、当前状态持续监测、权利与科学证据仍需按后续应用复核。
