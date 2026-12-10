# Phase 05 第 86 批自然暴雨电位响应与林带实测对照复核

固定基线 `522949b5f52a1d10c98dbf1425697962caf42350`。与第 2–85 批排重后，本批两项限定补证，累计 294/449 项，余 155 项。科学验收和正式准入仍待办，G2 开放。

- `DREQ-0091`。原作者报告在浅层河岸含水层对同一自然暴雨过程连续测量氧化还原电位，并以 mV 报告。制图和过程解释单列。CUAHSI HydroShare 独立档案列水位和氧化还原观测，登记未明确与论文逐行对应，未把二者当成一个已核版次。出版社全文入口受限，精确时钟、观测位置、单点读数与因果均未验证。[正式论文](https://doi.org/10.1016/j.jhydrol.2021.126035) · [作者摘要](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.jhydrol.2021.126035?fields=title,abstract,externalIds) · [独立档案](https://doi.org/10.4211/hs.4d3f5cbbc1cd480cb9ca4f0d56240e4f)
- `DREQ-0412`。第 84 批的林带案例缺实际对照资料。本批另一篇论文原作者明确报告同一既有林带各样地内及迎、背风方向的风速实测，并给出无量纲相对结果。只补样地级物理参照，原摘要未说明绝对风速量纲，也未证明逐秒同步、随机对照、因果或成套数据已公开。[原作者摘要及版本](https://link.springer.com/article/10.1007/s10457-012-9540-6)

`adjudications.psv` 保存观测单位、纳排和裁定。`evidence_receipts.json` 保存来源版次、获取日期、响应哈希与原文字段。`retrieval_notes.json` 保存失败、未采用及合法替代路径。`scope_reconciliation.json` 和 `verification.json` 分别保存跨批排重和本批工程核验。未获取科学载荷、精确地点、个人记录、操作或实验参数。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch86/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 86
```

验收还用 `--source-cache /tmp/ai4s-b86` 复验 6 份文档响应的哈希、字节数及关键领域字段。可把同批历史响应按 `SOURCE_ID.fetch` 命名回放。
