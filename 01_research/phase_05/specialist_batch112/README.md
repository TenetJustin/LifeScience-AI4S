# Phase 05 第112批专业证据复核

固定基线为 `0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52`，按第111批待证队列选题。本批取得 DREQ-0078 的新自然观察原证。累计限定补证维持 313/449 项，余 136 项。正式数据类型准入为零，G2 开放。

**DREQ-0078**　2022 年 Geologica Carpathica 原著正文报告同期野外调查中的天然流水和新形成的固相碳酸盐，分别明确水体和固相的同位素观测。相较第104批海冰案例，新增了同期自然流水调查中两相各自直接观测量的明确定义。水的同位素提供环境测量，原需求所需的具体溶解底物与对应产物的同事件直接配对仍未核实，继续待证。 [供公众阅读的机构归档](https://real.mtak.hu/162809/) · [正式出版 DOI](https://doi.org/10.31577/geolcarp.73.5.6)

`adjudications.psv` 保存原始 ID、观测范围、纳排和剩余缺口。 `evidence_receipts.json` 保存队列、原文定位、响应版本和哈希。 `retrieval_notes.json` 记录两个无法获取的出版物入口及一个截断响应，并记录实际采用的合法机构完整原文。 `verification.json`、`scope_reconciliation.json` 保存离线及跨批复验。项目只保存文章和编目证据的定位，未获取数据载荷、单独图件或归档坐标。

在仓库根目录执行以下命令。持有当次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b112` 可核响应字节及原文定位，此模式需 `pdftotext`。重新获取网页后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch112/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 112
```
