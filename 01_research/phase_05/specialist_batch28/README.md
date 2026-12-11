# Phase 05 第28批 · 文献评测与研究记录版本

固定基线 `84eaf727bad9cda65232a0d6c3aee89d8f3a2bd4`。本批复核八项 DREQ，两项来自原待深化范围，六项已在原注册表重点记录。新增重点一项，新增待证一项。六项独立复核另存，未计入新增重点。保留原始编号和候选状态，与第 2–27 批排重。

## 新增范围核验

- **DREQ-0555 文献筛查对照**具备历史实证。NIST 会议报告记载既定语料和主题、由系统揭示的相关性标签、实际提交及评价口径。由此可区分真实提交、评价中模拟的反馈及预先参考。 [TREC 2016 原报告，第 1–2 页](https://trec.nist.gov/pubs/trec25/papers/Overview-TR.pdf) · [ASReview 模拟资料说明](https://asreview.readthedocs.io/en/latest/lab/simulation_overview.html)
- **DREQ-0556 选择与反馈轨迹**继续待证。原报告定义了依序提交和给出反馈的机制。未读到同一次历史运行的逐事件日志，无法复核具体选择序号、当时可用反馈或缺失记录。 [TREC 2016 原报告，第 1–2 页](https://trec.nist.gov/pubs/trec25/papers/Overview-TR.pdf)

## 既有重点的独立复核

| 原编号 | 新读取原证支持的边界 |
| --- | --- |
| DREQ-0220 | ICS 2024/12 的正式地层单元边界与可修订的数值年龄分别记录。具体标本仍需采集层位及鉴定证据。 [ICS 2024/12 原图表](https://stratigraphy.org/ICSchart/ChronostratChart2024-12.pdf) |
| DREQ-0548 | ScholarQABench 的出版说明支持将开放式科研文献任务登记为评测资产。实际任务及运行只保留书目层证明。 [Ai2 发布说明](https://allenai.org/blog/openscilm) |
| DREQ-0549 | SciFact 将检索到的证据、判定及支撑理由作为不同评价对象。 [ACL 官方论文](https://aclanthology.org/2020.emnlp-main.609/) |
| DREQ-0552 | RO-Crate 明确静态参数是可复用工作流的潜在输入输出，实际值须靠运行记录确认。 [RO-Crate 1.1](https://www.researchobject.org/ro-crate/specification/1.1/workflows.html) · [Bioschemas 工作流 1.0](https://bioschemas.org/profiles/ComputationalWorkflow/1.0-RELEASE) |
| DREQ-0562 | DataCite 有方向的资源关系和 PROV-DM 的实际实体派生需要各自证据。 [DataCite 4.6 RelatedIdentifier](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/relatedidentifier/) · [W3C PROV-DM §5.2.1](https://www.w3.org/TR/prov-dm/) |
| DREQ-0566 | CORDEX 两个确切版本 DOI 共享概念 DOI。v1 的发布页显示版次，版本 API 对该条记录未给版次。两种证据均保存，未认定具体科学内容发生更正。 [Zenodo 版本列表](https://zenodo.org/api/records/15268192/versions) · [CORDEX v1](https://zenodo.org/records/15199302) · [CORDEX v2](https://zenodo.org/records/15268192) · [DataCite 版本规则](https://support.datacite.org/docs/versioning) |

## 执行和复验

- [新增逐项表](adjudications.psv) 与 [既有重点复核表](baseline_rechecks.psv) 分开存储。本批 14 份读取来源和 19 处原文锚点，以及结构化 CORDEX 版本观察，见 [证据回执](evidence_receipts.json)。
- [访问日志](retrieval_notes.json) 保存另 21 次替代或未采信访问。旧工具或规范路径出现 HTTP 404。输入概念级版本标识后返回 v2，随后依据 API 分别读取了两个记录。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch28/verify.py`，结果见 [verification.json](verification.json)。各响应保留为 `SOURCE_ID.fetch` 后，可加 `--source-cache 原文件目录` 核对 SHA-256。网页更新后的响应须在版本回执中另存。
- 本批只查已发布元数据和文献。没有启动 Agent、工具调用评测或历史任务重放，没有下载实际科研载荷。G2 待审，正式准入为零。
