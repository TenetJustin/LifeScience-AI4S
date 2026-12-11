# Phase 05 第 82 批物理水监测及历史阶段配对复核

固定基线 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`。与第 2–81 批排重后，本批完成两项限定证据并延续一项待证。累计 289/449 项，余 160 项。科学验收与正式数据类型准入 0，G2 开放。

- `DREQ-0507`。美国垦务局档案列出水库的出流量与出流体积时序。USGS Data Series 251 的原作者摘要描述独立采集的下游河道及支流水温。两类观测的对象和出版机构可分别定位。未读科学记录，未证完整的时钟、单位及逐时点对应。[水库运行资料](https://www.usbr.gov/uc/water/hydrodata/reservoir_data/919/dashboard.html) · [水温出版登记](https://doi.org/10.3133/ds251) · [作者摘要镜像](https://api.openalex.org/works/https://doi.org/10.3133/ds251)
- `DREQ-0508`。另一个水库历史研究的作者按明确的实际管理阶段比较悬移质浓度和粒度，并保留无坝参考。阶段级绑定由同一原作者摘要支持。所读摘要不能验证具体单次出流和现场样本的一对一关系、底表量纲或因果。USGS 正式全文入口受限，保留访问失败。另篇期刊原著解释其流量和水温比较为下游代理观测，未直接评价操作规则，由此排除按相关直接认定事件配对。[USGS 出版登记](https://doi.org/10.3133/sir20225081) · [作者摘要镜像](https://api.openalex.org/works/https://doi.org/10.3133/sir20225081) · [代理观测反例](https://doi.org/10.3390/w10070951)
- `DREQ-0074`。新增普通 β-吡喃葡萄糖的同一羟甲基组比例推断和原作者所述模型时域转向。还未核转移的具名起讫状态和单次记录时钟。沿用待证。[原作者摘要](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=16471832&retmode=xml) · [论文](https://doi.org/10.1021/jp052993z)

`adjudications.psv` 保存观测单位、纳排和裁定。`evidence_receipts.json` 保存正式来源、访问日期、响应哈希及原文定位。`retrieval_notes.json` 保存 403、未采用和替代路径。`scope_reconciliation.json` 保存前后排重与累计。`verification.json` 保存本批工程核验结果。未获取逐行科学记录、数据文件、位置及运行条件。工程核验、限定专业证据、后续科学验收分开记录。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch82/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 82
```

验收还用 `--source-cache /tmp/ai4s-b82` 复验 10 份公开文档、原作者摘要或题录响应的 SHA-256、字节数及关键原文字段。使用同批 `SOURCE_ID.fetch` 旧响应可复验缓存；更新的网页应另存版本和访问日期。
