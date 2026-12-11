# Phase 05 第108批专业证据复核

固定基线为 `db7de5532c463cc47d5a8c5e5722845a694636cd`，选题按第107批待证队列排重。两项取得范围原证，关键条件仍待核实。累计补证 313/449 项，余 136 项。正式数据类型准入为零，G2 开放。

- **DREQ-0008**　ENA 文档明示可以归档完整组装的细胞器组件。字段字典进一步区分记录本身的来源与版本，以及整体组装的覆盖和完整度。相较第107批新增明确的归档组件类别及其与整体组装的字段边界。实际单组件完整度仍待证。 [ENA 类别定义](https://ena-docs.readthedocs.io/en/latest/submit/assembly/genome.html#chromosome-assembly) · [组件记录字段](https://www.ebi.ac.uk/ena/portal/api/returnFields?result=sequence) · [组装字段](https://www.ebi.ac.uk/ena/portal/api/returnFields?result=assembly) · [DDBJ 字段说明](https://www.ddbj.nig.ac.jp/ddbj/flat-file-e.html)
- **DREQ-0484**　USGS 2023 年 7 月 12 日通告记录 Landsat Collection 2 质量评价后实际完成的一次档案更正，并说明修订会更新产品标识的处理日期。可验证地球观测档案的一次评价到更正事件。原领域生产评价及反馈记录仍待证。 [已执行事件通告](https://www.usgs.gov/landsat-missions/news/landsat-9-reprocessing-changes-thermal-data) · [事件总目录](https://www.usgs.gov/landsat-missions/landsat-collection-2-reprocessing-events)

`adjudications.psv` 保存原始 DREQ ID、观察与评价语义、纳排和未决条件。 `evidence_receipts.json` 保存队列与证据定位、响应字节和哈希。 `retrieval_notes.json` 保存失败及替代路径。 `verification.json` 与 `scope_reconciliation.json` 保存独立复验和跨批结果。本批仅使用正式公开字段说明和归档事件公告，未获取个体记录、运行参数、载荷或坐标。

从仓库根目录复验。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b108` 可校验响应和原始文本锚点。动态原文再次获取的哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch108/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 108
```
