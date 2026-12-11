# Phase 05 第114批专业证据复核

固定基线为 `8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4`，选题按第113批待证队列排重。新增一项限定范围补证，累计补证 314/449 项，余 135 项。正式数据类型准入为零，G2 开放。

**DREQ-0160**　原作者摘要明确写明在一项排出评价事件中先客观估计排出前容量，随后取得对应的实际排出体积。摘要另外列出排出后的观察量。该证据补足第97批缺失的同事件排出前容量，只计这一可界定的器官观察范围。另一临床原文中的派生比例单独列作语义对照。本批保留待定的通用器官分类边界，也未核逐人数据或精确时间戳。 [原作者公开摘要](https://pubmed.ncbi.nlm.nih.gov/30325783/) · [书目及正式刊期](https://api.crossref.org/works/10.1097/SPV.0000000000000645) · [派生指标资料](https://doi.org/10.4081/aiua.2022.1.51)

`adjudications.psv` 保存原始 DREQ ID、观察单位、纳排和剩余缺口。 `evidence_receipts.json` 保存固定输入队列、公开摘要和书目定位、响应哈希。 `retrieval_notes.json` 记录原出版入口的 HTTP 402 及另外两条实际检索失败和可读替代。 `verification.json` 和 `scope_reconciliation.json` 保存独立复验和跨批复算。本批没有获取个人数据、诊疗细节、数据载荷或坐标。

从仓库根目录复验。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b114` 可核字节和源字段。动态摘要接口重新获取后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch114/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 114
```
