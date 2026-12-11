# Phase 05 第120批专业证据复核

固定基线为 `f9b63038907b83980ac9e41fffe893c5195e274a`。本批复核 DREQ-0078，仍待证。累计限定补证维持 315/449 项，余 134 项。正式准入为零，G2 开放。

2016 年原著表1确认同一野外采样轮的天然滴水和新形成固相含独立钙同位素实测，差值另列，空缺行按原表区分。2024 年另一原著说明固相测量代表积累区间的平均信号，并另外提到滴水钙浓度测量。新证据确认同轮两相实测的对照范围。具体溶解前体浓度与同一次形成事件中确证产物的独立配对仍未核实。 [2016 年原稿与出版书目](https://ora.ox.ac.uk/objects/uuid:66730410-5fd0-44bc-983d-f553ee3f16a8) · [2024 年合法原文归档](https://uknowledge.uky.edu/ees_facpub/53)

`adjudications.psv` 保存原 ID、观察和评价单位、纳排及未决。 `evidence_receipts.json` 保存原文定位与响应哈希。 `retrieval_notes.json` 记录期刊入口 403 和一次截断，并记录实际采用的完整机构归档。 `verification.json` 与 `scope_reconciliation.json` 保存复验及累计对账。未获取研究数据文件或保存观测值与地点。

从仓库根目录复验。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b120` 可核响应字节和原文锚点，需要 `pdftotext`。

```sh
python -B 01_research/phase_05/specialist_batch120/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 120
```
