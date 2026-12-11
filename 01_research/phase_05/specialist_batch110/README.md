# Phase 05 第110批专业证据复核

固定基线为 `b0349fca23a58585c837fd567f76f5334196ceea`。按第109批待证队列开展首次复核，累计范围补证维持 313/449，余 136 项。正式数据类型准入为零，G2 开放。

- **DREQ-0015**　dbVar 和 DGVa 的官方原著明确区分研究、区域判读与支持观察三类可定位对象，支持观察可作为汇总判读依据。已证范围限历史归档的关系定义。当前数据模型入口停在验证页，现行版未核。原定义所需一项实际判读及一项独立来源的配对继续待证。文章于 2012 年 11 月 26 日线上发表，正式刊期为 2013 年 1 月。 [合法原文归档](https://pmc.ncbi.nlm.nih.gov/articles/PMC3531204/) · [正式 DOI](https://doi.org/10.1093/nar/gks1213)
- **DREQ-0078**　检查了新的天然沉积资料入口。一次检索遭限流，出版页返回 403，可用摘要未提供同一次事件的具体溶解底物与天然矿物直接观测配对。沿用原待证裁决。

`adjudications.psv` 保存原始 ID、可证边界、纳排和未决。 `evidence_receipts.json` 保存固定输入队列、来源、定位及响应哈希。 `retrieval_notes.json` 保存失败与实际替代。 `verification.json` 和 `scope_reconciliation.json` 保存复验结果。只核公开文档和书目，未获取实际记录、数据载荷、坐标或处理方法。

从仓库根目录运行以下命令。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b110` 可核字节与原文锚点。动态出版页重新获取后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch110/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 110
```
