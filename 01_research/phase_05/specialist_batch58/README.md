# Phase 05 第 58 批 · 野生鸟类社会亲代与湖泊营养关联

固定基线 `6a01d284fbcc287932370aaa5b96f341f60da774`。与第 2–57 批排重后复核两条原 DREQ。社会亲代记录的限定子范围获得补证，湖泊时序中的逐边关联仍待证。分类路径、正式准入与 G2 均未调整。

- **DREQ-0019** 公开作者原著说明依据自然巢观测识别成鸟，并建立野生大山雀社会谱系。Dryad `10.5061/dryad.79cnp5jcc` 第 3 版的作者字典标出个体、母和父字段，以及未知亲代。固定版目录确证 `puned_ped.csv` 的实际成员身份和发布者所列 SHA-256。这些证据支持 0019 的社会亲代关系子范围。原文讨论的生物学亲子假设不能直接赋予社会关系遗传含义。未读取个体记录、巢位、数据行或其他生物信息。 [作者原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC13823961/) · [作者数据字典](https://api.datacite.org/dois/10.5061/dryad.79cnp5jcc) · [固定版成员元数据](https://datadryad.org/api/v2/versions/459263/files)
- **DREQ-0623** 自然湖泊原著报告持续浮游生物监测。另一篇论文有实际发布的营养网络模型第 8 版，作者明确该模型论文没有新增实测数据。更早的作者摘要确认用季节实测动态比较整体模型拟合，但所读来源仍缺各边与观测窗口的可复查对应。单独发布的 IGB 生物量目录仅有独立身份，未证是模型中实际使用的同一观测输入。保留普通浮游类群的实测、模型预设边和整体拟合三个独立层次，未把共现当作直接互作。 [监测原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC12974454/) · [早期作者摘要](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=22513046&retmode=xml) · [模型原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC10034489/) · [固定模型版本](https://datadryad.org/api/v2/versions/255356)

## 数据及复跑

- `adjudications.psv` 保存原 DREQ、关系或观测单位、纳排范围、用途和未证条件。
- `evidence_receipts.json` 保存九份采用的公开响应、十一个原证锚点及两个确定发布身份。发布者所列远端文件哈希与本次公开响应哈希分别登记。本批未下载科学载荷。
- `retrieval_notes.json` 保存十二次未采用的索引和备选响应。能公开看到元数据的相近研究未被拼接为当前研究数据。
- `verification.json`、`scope_reconciliation.json` 及 `verify.py` 保存排重、状态和复跑证据。候选范围补证从 246/449 增至 247/449，余 202 项。正式准入为零，G2 保持开放。

在仓库根目录执行。可用 `--source-cache` 提供本次引用的本地元数据响应，额外校对字节及哈希。

```sh
python -B 01_research/phase_05/specialist_batch58/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 58
```
