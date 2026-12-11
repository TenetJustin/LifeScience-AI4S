# Phase 05 第十九批 A00 综合与知识表示

固定基线为 `763ad1a7f47398a0f6e035f47cd6ad86e6fc9dd7`。A00 尚待的 DREQ-0690 至 DREQ-0695 已逐项复核。5 条取得明确范围证据，DREQ-0690 保留待证。各条保留原 DREQ、处置、观察和评测单位、纳排、独立资产条件、相邻语义及局限。

- **图谱、实体和尺度。** DCAT 与 STAC 区分数据集合、各观测层和分发表现。SOSA 与 OGC 区分科学对象、样本、实际测量和有效时间。OME-Zarr 与 OGC 的正式格式给出多尺度及坐标对应语义。实际资料是否在科学上不可无损分离，仍由资产本身的必要数据及变换验证。DREQ-0690 欠缺有统一科学主语和明确独立边界的实际交付，继续保留待证。
- **书目及内容许可。** Crossref 和 DataCite 支持分别登记书目身份、版本关系及更新。PMC、PLOS 和 JATS 支持按文献和部件核查许可。图表、附加数据与论文正文分别审查，保留第三方权利和例外。
- **标注与证据。** Web Annotation 和 PROV-O 支持目标、位置、标注及出处分离。结构化引用可以核查，科学证明及其支持方向仍需独立复核。

| 文件 | 内容 |
| --- | --- |
| `adjudications.psv` | 六条逐项定义、候选处置、证据限度和 AI 使用条件 |
| `evidence_receipts.json` | 15 个公开原规范及 23 处准确定位、版本、访问回执和原件哈希 |
| `retrieval_notes.json` | 一个未成功请求及其实际响应和官方替代证据 |
| `verify.py`、`verification.json` | 基线、历史排重、证据引用和可重复输出 |
| `scope_reconciliation.json` | 固定基线及纳入并行批次时的跨批复算快照 |

执行日期为 2026-12-11（北京时间）。取得 15 个纳入的公开规范、正式机构术语或许可说明。Crossref 的关系介绍旧路径返回 404，版本关系已在 DataCite 4.6 正式文档核对。未采集科学正文语料或实际观测资料，仓库只保存规范和检索凭证。

在项目根目录执行。

```bash
python 01_research/phase_05/specialist_batch19/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 19
```

本批净增范围说明 5 项，A00 剩余 1 项。正式准入 0 条，G2 保持开放。
