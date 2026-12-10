# Phase 05 第 76 批物理模拟档案与自然种群监测复核

基线 `e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4`。第 2–75 批排重后，本批补齐 3 项限定专业范围，累计 280/449 项有补证，169 项仍需补证。正式类型准入 0，G2 开放。

- `DREQ-0072` 核实普通液态水的实际分子动力学轨迹档案。Zenodo `6963217` 的同版说明确认位置、力和能量按模拟时间记录。未验证单帧索引、原始单位或精确采样值。另一个物理档案虽然也称轨迹，但原作者确认它用 Monte Carlo 近似过阻尼 Brownian 动力学，故作为排除例。[固定轨迹档案](https://doi.org/10.5281/zenodo.6963217) · [归档说明](https://zenodo.org/api/records/6963217/files/README.md/content) · [近邻反例方法](https://arxiv.org/abs/1602.07589v2)
- `DREQ-0075` 将体相液态水模拟的配置、计算时钟、输出时钟、向量投影和派生事件分别定位。论文链接的 Zenodo `7646486` 记录确认偶极向量和 H–H 向量的时序文件。后续 `8152491` 另行保存引用关系。公开档案说明没有独立确认可以读取全部原子轨迹。[原著](https://doi.org/10.1038/s41467-023-37069-9) · [论文引用档案](https://doi.org/10.5281/zenodo.7646486)
- `DREQ-0623` 以新陆地案例验证候选。原始作者报告无操纵时期狼（*Canis lupus*）与驼鹿（*Alces alces*）等共 40 年同期监测。另一研究说明捕食响应模型拟合于观察捕食率，保留关系方向和原研究尺度。两篇原著未核逐行对照，早期浮游案例仍缺同源逐边证据。NPS 现行公开页面包括后期重新引入阶段，只作目录层证据。[同期监测论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC1691575/) · [捕食关系论文](https://doi.org/10.1111/j.1365-2656.2005.00977.x) · [作者馆藏版本元数据](https://api.archives-ouvertes.fr/search/?q=halId_s%3Ahal-00093186&fl=halId_s%2CdoiId_s%2Curi_s%2Cversion_i&wt=json) · [公园公开目录](https://www.nps.gov/isro/learn/nature/wolf-moose-populations.htm)

筛查 `DREQ-0412` 时没有取得田间保护的对应效果及可信基线。第 74 批冻伤比较仅说明天气损伤，狼—驼鹿记录是生态关系。该候选本批无新增裁定。

`adjudications.psv` 保存完整纳排、观测单位和评测语义。`evidence_receipts.json` 保存响应回执、访问时间、哈希和原文锚点。`retrieval_notes.json` 保存限流、拦截和其他未采用的响应。`scope_reconciliation.json` 保存前后复算。`verification.json` 保存独立测试结果。本批未取独立科学数据文件、科学输出数值、运行配置或精确位置。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch76/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 76
```

验收时额外通过 `--source-cache /tmp/ai4s-b76` 核对 14 份公开文本或元数据响应的 SHA-256、字节数与关键证据字段。复验旧响应可按 `SOURCE_ID.fetch` 重用对应公开文档缓存。后续网页改版应分别保存新版本回执。
