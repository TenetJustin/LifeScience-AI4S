# Phase 05 第 56 批 · 宏观环境图谱与化石记录

固定基线 7a1759e7131953540e0ce4be7e1f23078ebbac43。复查三条原 DREQ，分别登记一项续审及两项独立附注。公开出版页、固定发布题录和既有结论分别保留。 [证据与取证回执](evidence_receipts.json)

| 原始 ID | 本批实际证据及状态 |
| --- | --- |
| DREQ-0690 · 跨一级领域综合科学图谱 | Figshare 确认 KnowWhereGraph Seed Graph Repository 的 v1 DOI 及同版一个分发条目。可区分研究项目、种子资料和实际分发。固定发行元数据尚未证明可回查的跨域事实关系、共同科学用途及按主题拆分后无法恢复该用途，保持待证。 [Figshare v1](https://api.figshare.com/v2/articles/28422698/versions/1) · [既有科学边界](../../../02_taxonomy/science_review/g2_batch17/README.md) |
| DREQ-0220 · 古生物地层年代及分布记录 | 同一 2016 年正式论文在摘要和系统古生物章节确认正模记录 MCF-PVPH-411 及其 Sierra Barrosa Formation、Turonian–Coniacian 报告范围。保留原作者的地层及年代范围，实物、附表和独立记录发行另验。该项原基线已有重点范围，本轮为附注再核。 [原论文摘要及正模](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0157973#sec009) |
| DREQ-0215 · 演化距离与分类关系 | 新的化石研究明确用跨树样本的平均 patristic 距离形成共识。证据限定于形成共识使用的聚合量，未获得同一固定树中两端可核的路径值及精度。该附注与并行批次各保留出处，本批未新增裁定。 [正式论文方法](https://www.nature.com/articles/s41598-026-53133-y#Sec7) · [原待证](../specialist_batch50/README.md) |

## 执行与核验

三个公开文档均得到 HTTP 200，逐字节复验三份记录及八个定位。一次限定的文献索引查询无结果，放宽查询后仅用标题定位候选。一篇文章的全文索引请求超时，由出版方页面补证。只读取公开论文或元数据，未访问记录载荷、附件、样本数据、精确地点或执行模型。 [访问日志](retrieval_notes.json) · [原件复验](source_snapshot_replay.json)

主表只登记 DREQ-0690 待证，其他两个索引独立保存。第 56 批新增重点范围 **0 项**，跨批累计 **245/449**，仍待深化 **204 项**，正式准入为零。 [主裁定](adjudications.psv) · [附注复查](independent_rechecks.psv) · [跨批对账](scope_reconciliation.json)

从仓库根目录，以 Python 3.9 或以上和固定 Git 对象复跑。默认核对已保存回执，可选同字节本地公开来源文件核对定位。摘要不同的当前页面需另存回执。

~~~sh
set -o pipefail
report_dir=01_research/phase_05/specialist_batch56
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
python -B 09_scripts/phase05/verify_scope_batches.py --through 56 |
  cmp - "$report_dir/scope_reconciliation.json"
~~~

本轮执行了额外的原件验证，现有快照位于临时目录。

~~~sh
python -B "$report_dir/verify.py" --source-cache /tmp |
  cmp - "$report_dir/source_snapshot_replay.json"
~~~
