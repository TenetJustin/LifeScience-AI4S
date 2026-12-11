# Phase 05 第 72 批 · 林木母系档案与长期水体关联

固定基线 `07cb124ce765d277cece1598f916a35cef514774`。与第 2–71 批排重后复核两条原 DREQ。林木母系家系的档案结构获得限定范围补证，天然水体的具体关联仍待证。只保存官方元数据与合法公开原文中的证据位置。无科学载荷、敏感坐标、个体信息、实验流程或操作材料。正式准入为零，G2 保持开放。

- **DREQ-0450** World Agroforestry Dataverse 正式发布 `10.34725/DVN/25141` 对应的版本 2.0，明确普通木本材料为开放授粉母树来源，作者把同一母树的后代定义为一个家系。实际家系单位可回查，母树与宽泛地理种源区不能替代。只补档案中的母树—家系关系层，未取得逐母树对应、后代个体表、具体父本或遗传测量。 [发布方正式元数据](https://data.worldagroforestry.org/api/datasets/:persistentId/?persistentId=doi%3A10.34725%2FDVN%2F25141) · [DOI 注册记录](https://api.datacite.org/dois/10.34725/dvn/25141)
- **DREQ-0623** MARSS 官方说明区分 Lake Washington 的实际长期监测资料和 Ives 的另一份数据。Hampton 论文的公开作者摘要称其对长期数据做综合分析，无法就每一条命名关系统一确认同源观测窗及证据。R Journal 的 Ives 示例虽有明确统计边，正式作者文档确认该数据含试验输入，故排除该示例作为本批天然观测。没有跨研究拼接关系，维持第 58 批待证。 [实际监测来源说明](https://cran.r-project.org/web/packages/MARSS/refman/MARSS.html) · [CRAN 版本](https://cran.r-project.org/package=MARSS) · [原作者摘要索引](https://api.openalex.org/works/https://doi.org/10.4319/lo.2006.51.5.2042) · [被排除的演示研究](https://journal.r-project.org/archive/2012/RJ-2012-002/index.html)

## 文件与复跑

- `adjudications.psv` 固定原需求号、观察或关系单位及证据层级，明列适用范围和排除条件。
- `evidence_receipts.json` 保存六份实际采用的公开响应、十个锚点、来源版本身份及无法核验的关联。`retrieval_notes.json` 保存 33 次逐级定位或未采用访问的实际结果。
- `verify.py`、`verification.json` 和 `scope_reconciliation.json` 保存独立复验、历史待证及跨批累计对账。候选范围补证由 271/449 增至 272/449，余 177 项。

在仓库根目录执行。使用 `--source-cache` 可核本次已取得的公开响应字节和哈希。

```sh
python -B 01_research/phase_05/specialist_batch72/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 72
```
