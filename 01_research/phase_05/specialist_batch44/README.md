# Phase 05 第44批 · 自然叶面邻接与化石距离边界

固定研究基线为 `bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649`。与第2–43批排重后，复核两项候选。原始 DREQ 和类型处置保留，新增一项范围证据。

| 候选 | 核实内容 |
| --- | --- |
| **DREQ-0140，自然叶表皮的细胞邻接** | **取得限定范围证据。** 姜属原著使用有凭证的野外植物，明确描述同一叶表皮中气孔相邻细胞在侧向和极向的位置，并将关系定位到公开图1G–L。证据支持可观察的几何邻接，完整逐细胞坐标、组织通信和功能效应仍未核实。 [PhytoKeys 原著、材料来源及图1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8901610/) |
| **DREQ-0215，演化距离与分类关系** | **继续待证。** 公开化石原著使用形态字符报告分类位置和权重树。另一原著注明其路径距离源自分子系统树，不能为同一纯形态参考提供距离证据。仍缺同一形态树的确切端点对、尺度和发表路径结果。 [PeerJ 化石研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC8162234/) · [距离证据来源例](https://pmc.ncbi.nlm.nih.gov/articles/PMC13686004/) · [第33批既有待证](../specialist_batch33/README.md) |

## 取证和复验

- [逐项表](adjudications.psv) 保存观测、评价、纳排与科学限制。[证据回执](evidence_receipts.json) 保存 3 份已读原著、6 处原文定位及响应哈希。
- [访问日志](retrieval_notes.json) 保存 27 次窄题录、替代或未采信访问，包括 HTTP 429、403、404 和超时。槭叶预印本题录含相对位置摘要，全文受限，其结果未计为实际几何证据。PeerJ 出版方入口受限时，使用同篇文章的 PMC 原文。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch44/verify.py` 可复跑 [独立核验](verification.json)。源响应按 `SOURCE_ID.fetch` 保存后可加 `--source-cache 原文件目录` 核对原件哈希。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 44` 复算 [跨批结果](scope_reconciliation.json)，累计补证 227 项，待补 222 项。
- 本批查阅公开论文和题录。未取得图像、细胞坐标、树、序列或科学数据载荷，未保存处理、观察或重建流程。正式准入为零，G2 待审。
