# Phase 07-A 决策与执行记录

2026 年 12 月 10 日 · 中国标准时间

| 决策 | 依据与处理 |
| --- | --- |
| 07A-01 独立目录 | 工作区没有可用的 Git 工作树，成果写入 /workspace/phase07a。Phase 05 附件只读，记录 ZIP 及累计 CSV 的 SHA-256。 |
| 07A-02 标准映射 | FAIR、DataCite、DCAT、PROV 与各专业剖面有独立用途和基数。Registry 保存适用版本和证据，CSV 保存转换、条件和损失。 [FAIR](https://www.nature.com/articles/sdata201618) · [DataCite 4.7](https://schema.datacite.org/meta/kernel-4.7/) · [DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) · [PROV-DM](https://www.w3.org/TR/prov-dm/) |
| 07A-03 身份与类别 | 目录 ID、引用 DOI、资产版本、术语版本和 A/E 编码分别管理。分类字段等待正式版本提供编码，禁止 DREQ 进入分类字段。 |
| 07A-04 访问与权利 | OpenNeuro 固定标签的两个文件分别声明 CC0 与 PDDL v1.0。冲突留在资产级内部政策，正式样例发布元数据域的实际访问检查。 [固定版元数据](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/dataset_description.json) · [固定版 README](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/README) |
| 07A-05 逐字段发布 | 证据目标采用记录类型、ID 和 JSON Pointer，单位和转换有独立记录。正式门禁只接受已核验的来源依据或实际观察，保留冲突裁决引用。 |
| 07A-06 关系语义 | PROV 述处理及版本；实验测量、现场检测、预测与因果陈述分别表达。实验或模型等上下文需要指向同一包中存在的节点。 [PROV-O](https://www.w3.org/TR/prov-o/) · [Darwin Core occurrenceStatus](https://dwc.tdwg.org/terms/#dwc:occurrenceStatus) |
| 07A-07 调查状态与统计时点 | GBIF 的 DETECTED 按单条调查记录映射。将未调查、未检测和数据缺失保留为不同含义。API 总数保存查询时点、筛选和实际计量单位。 [出现记录](https://api.gbif.org/v1/occurrence/1195119796) |
| 07A-08 归包与计算 | NEON 区分归包、发行版和计算衍生。产品概念边说明归包，正式包的发行 DOI 单独识别。 [NEON 通量](https://data.neonscience.org/api/v0/products/DP4.00067.001) · [NEON 捆绑](https://data.neonscience.org/api/v0/products/DP4.00200.001) |
| 07A-09 未复核的发育标签 | HCA 查询端点返回 404。内部记录此次访问状态，公开样例仅发布 BioStudies 可独立支持的胚胎日龄和论文关联。 [BioStudies](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-6967) · [HCA 查询端点](https://service.azul.data.humancellatlas.org/index/projects/1defdada-a365-44ad-9b29-443b06bd11d6?catalog=dcp49) |
| 07A-10 离线验证 | Schema 使用本地注册。日期、URI、跨记录引用和发布语义由验证程序检查。报告记录依赖版本、输入散列、实际诊断和交付物一致性。 |
| 07A-11 缺失政策如何建模 | 内部政策可以先有范围，以便保存资料查询和冲突。正式政策至少含一项经证实的访问或权利陈述。 |
| 07A-12 版本锚点 | 采用官方发布和可回查快照。NCBI 档案目录显示 2026-12-01 的经典税表；GO 报告实际获取的文件头。REMBI 原论文与仓库模型独立登记，ISA 文档 v1.1 与模型引证 1.0 分别保留。 [标准注册表](metadata_standards_registry.json) |

## 实际执行

- 检查 ZIP 的文件目录、README、验证回执、候选累计表和证据锚点。以 CSV 行及唯一 ID 重新计数，确认 698 项候选。使用所选 5 项的源字段设计用例。附件里的脚本未执行。
- 获取规范及资源元数据，核对版本标签、文件头、法律文本、字段定位、HTTP 状态与响应体。有些 NCBI 网页返回验证码 HTML，NCBI Taxonomy 改用官方 FTP 的 HTTPS 归档索引和说明，MINSEQE 及 MIAME 改用 FGED 清单并结合原论文。试探性查询中未获取正文的入口不承担标准事实举证。
- 检查 Schema 相对引用、字典字段路径及注册表和 CSV 映射对应。首次日期负例发现环境未注册日期时间格式检查，补充显式检验后重跑。再增加 URI、样本循环、模型引用、动作冲突及公开许可冲突负例。
- 正式样例覆盖 4 组资源及 6 个概念或版本资产，逐叶证据共 207 条。35 个用例全部符合预期，包含 7 个通过样例和 28 个应拒绝的用例。通过样例中的合成知识关系对照只测试结构。 [验证结果](validation_report.json)
- 使用四个正式候选包独立运行 CLI 导出。输出内容逐份等于对应输入，三个内部候选包均得到 release_profile 拒绝，且未产生导出文件。
