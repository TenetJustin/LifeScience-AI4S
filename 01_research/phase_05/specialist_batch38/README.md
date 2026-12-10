# Phase 05 第38批 · 普通化学组成、构象和液态物性

固定基线 `21890db6a9d2ee24143896adfbdd0717abe16a60`。本批在 A02 补齐三项限定范围证据，保留原始 DREQ、类型处置和既有争议。两项为首次研究，一项为前批待证的追加核验。

| 候选 | 核验范围 |
| --- | --- |
| **DREQ-0083 普通食品糖类组成** | NIH 的原作者摘要明示普通饮料样品在独立实验室实际测量了糖谱。组成结果与标签声明角色不同。已证范围为研究样本及组分，未取得个体样本明细或原测量值。 [NIH 原摘要 XML](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=24985013&retmode=xml) |
| **DREQ-0094 同一小分子的多个构象** | 原出版者摘要明确报告了普通甘氨酸两种构象的实测转动跃迁。该证据支持分别登记构象观测与其解释，不延伸到其他相态或条件。 [原出版方论文摘要](https://doi.org/10.1086/309844) |
| **DREQ-0095 结构与物性对应** | ChEBI 258、PubChem 和 NIST 已读条目的乙醇完整规范结构标识一致。NIST 同一化学实体条目另列液态定压热容、单位及可回查原测量文献。此关联限于明确化学实体及液相，尚无同一实物样本的证据。蔗糖跨源标识的差异仍为反例，原待证记录保留。 [ChEBI 发行版](https://www.ebi.ac.uk/ols4/api/ontologies/chebi) · [PubChem 702](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/702/property/InChIKey/JSON) · [NIST 液态物性及文献](https://webbook.nist.gov/cgi/cbook.cgi?ID=C64175&Mask=2#ref-10) · [蔗糖反例](../specialist_batch36/README.md) |

DREQ-0556 和 DREQ-0690 沿用既有待证结论。本批未重新评价历史逐事件日志或跨一级科学图谱。 [第32批记录](../specialist_batch32/README.md) · [第36批记录](../specialist_batch36/README.md)

## 执行与复验

- [逐项表](adjudications.psv) 保存观测单位、纳排、公开证据粒度及待证边界。[证据回执](evidence_receipts.json) 登记 7 份已读来源、13 处定位和结构标识一致性的布尔结果。没有保存结构字段的内容或物性值。
- [访问日志](retrieval_notes.json) 记录 25 次替代或未采信访问。部分出版商入口和书目请求返回 403 或超时。预估的 PMC/PubMed 标识因身份不符排除，后以精确 DOI 核定 PubMed 原作者摘要。甘氨酸采用可访问的原出版方摘要，ADS 镜像的 503 原样留账。
- 从仓库根目录运行 `python -B 01_research/phase_05/specialist_batch38/verify.py` 复跑 [独立结果](verification.json)。源响应按 `SOURCE_ID.fetch` 存放后可加 `--source-cache 原文件目录` 核对哈希及三端结构字段一致性。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 38` 复算 [跨批结果](scope_reconciliation.json)，累计补证 218 项，尚缺 231 项。
- 未获取结构文件、光谱、个体或样品级数据载荷。正式准入为零，G2 待审。
