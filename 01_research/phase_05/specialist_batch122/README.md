# Phase 05 第122批专业范围复核

本批继承 GitHub 提交 `99b40298684e2d1bf35ca74f30259591c37f5e72`。复核 DREQ-0272 的直接组织功能端点分支，保留按观测单位或证据类型拆分的裁决。449 项待补候选中的重点范围补证从 315 项增至 316 项，余 133 项。正式准入仍为零，G2 开放。

原作者摘要确认乳腺组织局部氧分压为直接观测量，单位为 mm Hg，并分别报告肿瘤、纤维囊性病变和正常组织的组级分布。一次可定位的组织端点观测与发表的组级统计对应不同层级。当前证据范围仅覆盖功能端点分支，患者级连接、观测时间关联和因果机制均未核实。独立原著的灌注影像和组织血管密度用作排除边界，保留各自变量语义。[原作者摘要与题录](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=2040005&retmode=xml) · [独立对照原著](https://doi.org/10.3174/ajnr.A0903)

`adjudications.psv` 保存原 DREQ ID、范围和裁决。`evidence_receipts.json` 保存成功原件、响应散列和定位锚点，`retrieval_notes.json` 保存访问失败。核对发行日使用 NIH 的印刷期号，Europe PMC 档案用于题录交叉确认。`verification.json` 和 `scope_reconciliation.json` 保存批内检查及跨批计数。证据文件只引用公开题录与作者公开结论。

从仓库根目录复跑。

```sh
python -B 01_research/phase_05/specialist_batch122/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 122
python -B 09_scripts/phase05/verify_scope_batches.py --through 123
```

已有当轮响应缓存时，将 `--source-cache <目录>` 加至第一条命令以复验响应散列和正文锚点。缓存不属于仓库交付。
