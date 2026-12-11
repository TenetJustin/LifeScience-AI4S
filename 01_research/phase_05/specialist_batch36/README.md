# Phase 05 第36批 · 普通物性、结构标识与跨域图谱边界

以 `5c1025d6987cca7ecfe257d4dd4e000fdf4f357b` 为固定基线。对尚缺范围证据的 237 项排重后，本批复核 A02 的三项普通化学条目和 A00 的一项既有待证图谱条目。原始 DREQ 与类型处置建议保留。

| 候选 | 本批裁决 |
| --- | --- |
| **DREQ-0092 普通化学结构标识** | **取得范围证据。** ChEBI:17992 的实际条目含有非空的标准结构表示及结构标识字段，本次读取的 OLS 发行记录为 258。PubChem CID 5988 的相应结构标识与之完全一致。保留字段定位、版本和核对结果。 [ChEBI 条目](https://www.ebi.ac.uk/chebi/searchId.do?chebiId=CHEBI:17992) · [OLS 发行信息](https://www.ebi.ac.uk/ols4/api/ontologies/chebi) · [PubChem 标识元数据](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/5988/property/InChIKey/JSON) |
| **DREQ-0093 普通物性** | **取得范围证据。** NIST 的蔗糖条目实际列有固态定压热容、相态和计量单位，并引用历史研究。出版者全文返回 403。证据范围为官方汇编及书目定位，未采理化数值或操作资料。 [NIST 固态物性](https://webbook.nist.gov/cgi/cbook.cgi?ID=C57501&Mask=2) · [历史论文 DOI](https://doi.org/10.1021/ja01164a503) |
| **DREQ-0095 结构与物性配对** | **待证。** ChEBI、PubChem 与 NIST 都关联 CAS 57-50-1。ChEBI 和 PubChem 的完整规范结构标识一致，NIST 的第一块一致、第二块不同。尚无原证解释差异或证明两端可按同一具体结构连接；物性按 NIST 原条目的固态来源保存。 [NIST 化学条目](https://webbook.nist.gov/cgi/cbook.cgi?ID=C57501&Mask=2) · [ChEBI 条目](https://www.ebi.ac.uk/chebi/searchId.do?chebiId=CHEBI:17992) · [PubChem 标识元数据](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/5988/property/InChIKey/JSON) |
| **DREQ-0690 跨一级综合科学图谱** | **继续待证。** FoodKG 是实际发表的科学知识产品，食品、营养和外部术语具可追查来源。已证食物主题在 A 轨属 A14、E 轨属 E04。尚无固定交付版的第二个实质科学一级，以及保留关联后拆分不能恢复共同用途的证据。 [FoodKG 论文](https://doi.org/10.1007/978-3-030-30796-7_10) · [项目来源说明](https://foodkg.github.io/foodkg.html) |

DREQ-0556 本批未取得足以重判的逐事件档案，沿用待证。 [第32批档案核验](../specialist_batch32/README.md)

## 证据与复验

- [逐项表](adjudications.psv) 保存观测与评测单位、范围和限制。[证据回执](evidence_receipts.json) 包含 8 份已读来源、15 条定位，双方结构字段只保存路径和一致性布尔结果。
- [访问日志](retrieval_notes.json) 保存 10 次替代或未采信访问。科学史料区分出版者、书目 DOI、权威汇编及实际测量。FoodKG 只核研究原文和项目公布的交付说明。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch36/verify.py` 复跑 [独立验证](verification.json)。用 `--source-cache 原文件目录` 可复核响应哈希和三端结构字段。复验只报告字段一致性。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 36` 可复算 [跨批结果](scope_reconciliation.json)，累计补证 214 项，尚缺 235 项。
- 未下载结构文件、物性数据集或图谱载荷。正式准入为零，G2 待审。
