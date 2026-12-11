# Phase 05 第 111 批 · 运行归档及参考区域关系

按基线 `b0349fca23a58585c837fd567f76f5334196ceea` 的待证队列复核两项。本批只核公开定义和元数据结构，两项原科学范围仍待证。

- **DREQ-0048 RNA 原始测序读段。** NCBI 和 ENA 正式文档分别定义研究、样本、配置对象和归档运行。ENA 的机器可读字段表独立列出四类标识及公开、更新日期。已直接核对字段及类型，仍缺一个同样本的原始观测或合法单对象定位。[NCBI 归档说明](https://www.ncbi.nlm.nih.gov/sra/docs/submitmeta/) · [ENA 元数据模型](https://ena-docs.readthedocs.io/en/latest/submit/general-guide/metadata.html) · [ENA 字段清单](https://www.ebi.ac.uk/ena/portal/api/returnFields?result=read_run)
- **DREQ-0223 比较基因组共线性及演化差异。** Ensembl release 116 的正式定义和 Schema 将区段关系、成员区域及相对方向分别登记。已核归档结构的官方出处，尚未核实际共线块、参考匹配或演化差异。[Ensembl 共线性说明](https://www.ensembl.org/info/genome/compara/synteny.html) · [同版 Schema](https://www.ensembl.org/info/docs/api/compara/compara_schema.html)

`adjudications.psv` 保留原 ID 及逐项纳排、观测单位与尚缺条件。`evidence_receipts.json` 记录五个正式来源的版本、访问时间、响应哈希及七个定位。`retrieval_notes.json` 中无来源访问失败。本批未获取具体对象、实际元数据记录、操作方法或研究载荷。

批内及跨批复验：

```bash
python 01_research/phase_05/specialist_batch111/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 111
```

另对正式 ENA 字段表的原始响应运行了 `verify.py --field-file`，验证回执哈希、表头和六个字段的类型。实际批内一致性结果保存于 `verification.json`。本批重点范围补齐 0，正式准入 0，G2 开放。
