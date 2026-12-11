# Phase 05 第42批 · 参考谱与实测运行边界

固定基线 `d05e2d69328a0627fbbcd667012827f329df6fb9`。复验 698 项原始 DREQ 和第2–41批的证据状态，确认已补 224 项，仍缺 225 项。本批新增范围证据为零。原 DREQ 及待证状态保持。

| 候选 | 实际发现与拒计依据 |
| --- | --- |
| DREQ-0080 代谢物原始光谱 | NIST 蔗糖条目提供参考谱入口。nmrML 分别记录原始时域信号、处理后光谱和单参考物光谱的不同交付角色，单参考例也列原始信号链接。没有取得兼有真实样本、实际运行标识和谱产品粒度的合格发布证据。 [NIST 参考条目](https://webbook.nist.gov/cgi/cbook.cgi?ID=C57501) · [nmrML 官方实例](https://nmrml.org/examples/) · [EMBL-EBI MetaboLights 范围](https://www.ebi.ac.uk/training/online/courses/metabolights-quick-tour/) |
| DREQ-0096 化学探针识别与性质 | 普通化学品的实体索引和参考谱入口支持其计量角色。缺少同一条目的探针用途及相应评价范围证据。 [NIST 参考条目](https://webbook.nist.gov/cgi/cbook.cgi?ID=C57501) |
| DREQ-0509 组学标准参考样本及测量 | 已读资料确认单参考物和代谢组实验的角色差别。仍缺组学参考批次、独立证书与实际测量运行的联合原证。 [nmrML 官方实例](https://nmrml.org/examples/) · [BMRB 归档范围](https://bmrb.io/metabolomics/data_policy.shtml) |

A10 的其他未补项仍涉及组学、序列、分子模拟或历史逐事件记录。A14 的五项未补候选属于微生物、加工或发酵，超出本次普通理化与科研资料范围。DREQ-0086 和 DREQ-0188 已补，不重复计；DREQ-0556 与 DREQ-0690 沿用既有待证。 [余项与范围核对](scope_audit.json)

## 证据与复验

- [拒计记录](boundary_reviews.psv) 保留原观察单位、实际证据和可续核条件。与正式补证统计相接的 [裁决表](adjudications.psv) 没有新增数据行。
- [证据回执](evidence_receipts.json) 保存 4 份已读资料、7 处定位和响应哈希。[访问日志](retrieval_notes.json) 记录其余 12 次替代或未采信访问。三处目标路径返回 403，另有仅返回入口或与原单位不符的响应。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch42/verify.py` 可复跑 [独立验证](verification.json)。若保留源响应，按 `SOURCE_ID.fetch` 存放后可加 `--source-cache 原文件目录` 检查 SHA-256。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 42` 复算 [跨批结果](scope_reconciliation.json)，224 项已补、225 项待补维持原值。
- 本批只读公开文档和索引，未访问原始信号、谱数据载荷或参考操作。正式准入为零，G2 待审。
