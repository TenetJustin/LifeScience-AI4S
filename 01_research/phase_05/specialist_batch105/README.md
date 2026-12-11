# Phase 05 第 105 批 · 参考注释与样本观测的边界

以 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef` 为基线。仓库的待证队列是第 103 批前的清单快照，选题时结合后续判定排重。两项新增证据分别覆盖参考结构归档和转录本目录说明。

- **DREQ-0002 基因组结构与坐标注释。** 已核 GFF3 正式规范的参考对象、区间基准、方向与父项字段。规范允许多父项，保留原始关系。NCBI 说明另有参考组装的版本及注释日期、来源字段。此项达到参考元数据的限定补证范围，单条实际坐标或生物结构不在本次核验范围内。[固定 GFF3 规范](https://raw.githubusercontent.com/The-Sequence-Ontology/Specifications/fe73505276dd324bf6a55773f3413fe2bed47af4/gff3.md) · [NCBI 官方字段说明](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/file-formats/annotation-files/about-ncbi-gff3/)
- **DREQ-0044 RNA 剪接异构体与剪接事件。** GENCODE 官方文件格式及 FAQ 支持区分目录标识、标识版本和模型支持等级。样本级剪接事件及覆盖需另有真实观测记录，本次仅核目录侧，继续待证。[GENCODE 格式说明](https://www.gencodegenes.org/pages/data_format.html) · [GENCODE 官方 FAQ](https://www.gencodegenes.org/pages/faq.html)

GFF3 规范文档 1.26 的固定提交与主分支文档按字节核对一致。两个备用来源读取超时，实际替换为 GENCODE 官方说明，定位和哈希均已保存。未收集生物对象实例、序列、具体坐标、样本或研究载荷。

- `adjudications.psv` 逐项保存原 ID、科学边界、正式处置建议与出处。
- `evidence_receipts.json` 保存四个正式来源的版次、访问状态、哈希及七处正文定位。
- `retrieval_notes.json` 保存实际超时和经过核验的替代原文。
- `verification.json` 保存批内结果，批间核验覆盖到第 105 批。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch105/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 105
```

本批重点范围补齐 1、保持待证 1。正式准入 0，G2 开放。
