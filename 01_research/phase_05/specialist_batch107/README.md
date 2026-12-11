# Phase 05 第 107 批 · 组件归档和同源关系元数据

基线 `6860dccbf508e705a2187e552bc996d23d164296`。根据第 105 批后的差异及在库判定选取两项未补齐需求。只核正式规范中的字段和科学语义。

- **DREQ-0008 线粒体及叶绿体基因组序列。** NCBI Datasets v2 的组装与归档报告定义组件类别、归档标识和组装单位。INSDC 11.4 分别登记线粒体和叶绿体词汇。NCBI 定义的整组装完整度有明确层级，仍缺可确认每个细胞器记录自身完整度的证据，本项继续待证。[组装报告](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-reports/genome-assembly/) · [归档报告](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/data-reports/genome-sequence/) · [组装术语表](https://www.ncbi.nlm.nih.gov/assembly/help/) · [INSDC 受控来源词汇](https://www.insdc.org/submitting-standards/feature-table/)
- **DREQ-0222 跨物种同源序列与正交基因。** Ensembl 116 的正式关系定义和 Schema 确认正交、旁系、关系成员引用和置信声明分别有独立语义。达到知识关系归档的限定补证范围。具体同源关系、参考对象实例及其置信数值未核验。[Ensembl 关系类型](https://www.ensembl.org/info/genome/compara/homology_types.html) · [正式 Schema 说明](https://www.ensembl.org/info/docs/api/compara/compara_schema.html)

`evidence_receipts.json` 保存 6 个正式来源的获取时间、哈希、所见版次及 7 个原文定位。`retrieval_notes.json` 保存两个 404 和一个只返回归档通用页面的备用入口，以及实际使用的正式替代。`adjudications.psv` 保存原 ID、纳排、关系及适用范围。取证未使用单条生物实例或数据载荷。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch107/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 107
```

`verification.json` 保存实际批内结果。本批补齐限定范围 1，保持待证 1，正式准入 0，G2 开放。
