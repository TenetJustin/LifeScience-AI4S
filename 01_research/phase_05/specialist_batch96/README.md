# Phase 05 第96批专业证据复核

固定基线为 `ba93acc0241adab029fa39d63a191a3f1f374402`。按原始 DREQ ID 复核三项，新增一项范围补证，另两项维持待证。前95批已核实 307/449 项，本批后为 308/449 项，仍有 141 项待补。正式数据类型准入为零，G2 仍开放。

- **DREQ-0212**　《Scientific Data》原文资料说明及参考文献第41条将专家核定的植物身份、实体凭证及鉴定依据指向同一 GBIF 发行条目。独立目录确认 DOI 及版次 1.5。此处已证单位是发行条目，仍缺逐标本匹配的独立复核。第94批的名称模式候选仍按历史原记录保留。 [发表原文](https://www.nature.com/articles/s41597-024-04161-8) · [GBIF 官方发行元数据](https://api.gbif.org/v1/dataset/6b9f8685-e080-4330-a211-e61ad6bdbe64)
- **DREQ-0078**　自然洞穴档案第1版并列水体与矿物观察，编目未显示同一现场事件的前体与产物配对。另有原著以水体资料推断此前的矿物现象，证据角色为推断。 [自然档案第1版](https://data.mendeley.com/datasets/w75ps3h7hp/1) · [推断角色原著](https://www.nature.com/articles/s43247-024-01648-5)
- **DREQ-0130**　NEON 公开产品只用于界定重复观测整株物候的近邻单位。候选所需同一对象时间与归属联合关系仍待证。 [NEON 官方产品说明](https://data.neonscience.org/api/v0/products/DP1.10055.001)

`adjudications.psv` 保存逐条观察对象、候选数据类型与证据状态。 `evidence_receipts.json` 保存版次、网页定位及响应收据，`retrieval_notes.json` 记录取证限制，`verification.json` 保存离线复验，`scope_reconciliation.json` 保存跨批去重复算。项目目录只保存文献或编目证据，未获取数据载荷。

从仓库根目录运行以下命令。持有本次临时响应缓存时，追加 `--source-cache /tmp/ai4s-b96` 可核原始响应字节与字段锚点。重新获取动态网页可能产生不同的响应哈希。

```sh
python -B 01_research/phase_05/specialist_batch96/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 96
```
