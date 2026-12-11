# Phase 05 第106批专业证据复核

固定基线为 `6860dccbf508e705a2187e552bc996d23d164296`，选题依据第105批待证队列。新增一项限定范围补证，另一项仍待证。累计补证 312/449 项，余 137 项。正式数据类型准入为零，G2 开放。

- **DREQ-0040**　RNAcentral 的正式 28.0 归档与发行说明确认发布版本和上游交叉引用。官方说明分别定义稳定参考身份、物种限定、上游权威出处以及人工和自动注释的来源区分。补证范围限版本化参考元数据。发行说明日期保留原文 `07/10/2026`，未用目录修改时间替填发布日期。 [固定版说明](https://ftp.ebi.ac.uk/pub/databases/RNAcentral/releases/28.0/release_notes.txt) · [身份说明](https://docs.rnacentral.org/identifiers.html) · [来源说明](https://docs.rnacentral.org/expert-databases.html) · [注释出处](https://docs.rnacentral.org/gene-ontology-annotations)
- **DREQ-0475**　NOAA QARTOD 1.2 表2定义海洋观测的合格、未评价、可疑、失败与缺失标记。Argo 项目也把观测读数和品质状态拆分记录。原需求中独立验证的有效科学阴性仍待证。 [NOAA 原始手册](https://cdn.ioos.noaa.gov/media/2020/07/QARTOD-Data-Flags-Manual_version1.2final.pdf) · [Argo 项目旗标](https://argo.ucsd.edu/data/how-to-use-argo-files/) · [Argo 手册书目](https://doi.org/10.13155/29825)

`adjudications.psv` 保存原始 DREQ ID、观察与评价语义、纳排和待证条件。 `evidence_receipts.json` 保存固定队列、响应哈希与来源定位。 `retrieval_notes.json` 保存失败和可查替代。 `verification.json` 和 `scope_reconciliation.json` 保存复验与累计计数。本批只使用官方元数据和说明，未获取实际记录、载荷、序列或坐标。

从仓库根目录复验。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b106` 可核响应字节与文档锚点，此模式需要 `pdftotext`。重新读取动态网页的哈希可能改变。

```sh
python -B 01_research/phase_05/specialist_batch106/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 106
```
