# Phase 05 第 88 批净碳收支与商业包装品质证据复核

固定基线 `8c36807a0e40f68a2c81b5d6d4cbb816a151fbec`。与第 2–87 批排重后，本批新增两项限定证据，累计 298/449 项，余 151 项。正式类型准入 0，G2 开放。

- `DREQ-0504`。已恢复湿地的原始研究区分实际生态系统气体通量与年度净生态系统碳收支（NECB）估计。作者的 NECB 为 NEE、甲烷碳通量和水体碳输出之和，正值为生态系统碳输出，单位 `g C m⁻² yr⁻¹`。颗粒有机碳输出等通道未纳入。Dryad 版本 3（内部记录 357227）明确区分原始与缺口填补数据，并分别显示 `submitted`、`Published` 和 `public` 三个状态字段。未核底层读数或恢复因果。[论文 §2.4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11979567/) · [固定档案元数据](https://datadryad.org/api/v2/versions/357227)
- `DREQ-0683`。UC 的商业甜樱桃研究记录同一包装队列的前后抽样，以及凹痕和压伤的聚合品质结果。若 `p` 为相应阶段损伤份额，归一结果为 `(p_after − p_before)/(1 − p_before)`，百分比另乘 100。只证队列级配对，逐果配对和底层记录未核。另查的番茄资料未建立同批质量配对，未计入证据。[UC 出版原文](https://californiaagriculture.org/article/109956.pdf)

`adjudications.psv` 保存观测单位、纳排和裁定。`evidence_receipts.json` 保存来源、版次、哈希及原文定位。`retrieval_notes.json` 记录受限及未采用来源。`scope_reconciliation.json` 记录前后累计。`verification.json` 保存独立工程核验结果。未获取科学数据载荷、设备或操作参数、精确位置和个体记录。

从仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch88/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 88
```

验收时加 `--source-cache /tmp/ai4s-b88` 复验 6 份文档或元数据响应的 SHA-256、字节数和原文字段。缓存可按 `SOURCE_ID.fetch` 命名，含公开原始论文 PDF 的核验使用 `pdftotext`。
