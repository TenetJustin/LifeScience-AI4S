# Phase 05 第 115 批 · 多主题粮食系统统计

按基线 `8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4` 复核 DREQ-0690。Food Systems Countdown Initiative 2023 年正式论文与项目出版索引共同确认发布身份。论文有农业生产与人群营养两类独立统计，并实际报告跨指标联合比较。各国指标各自标记参考年份，预设共同国家键时仍需核对时间和指标口径。原作者明确保留多项指标，没有把跨主题关联合成单一指数。[正式论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10730405/) · [项目出版索引](https://www.foodcountdown.org/publications)

本批较前面的地球观测、热健康及其他农业用例增加了已发表的跨主题统计比较和年度口径限制。仍缺在保留关系键后重建同等结果的拆分对照，以及 A/E 两轨的正式范围验收。DREQ-0690 保留待证，新增重点范围补齐 0，正式准入 0，G2 开放。

- `adjudications.psv` 保留原 ID、观测及评估单位、已证范围和未决条件。
- `evidence_receipts.json` 保存两个正式来源的版次、时间、响应哈希和七处原文定位。
- `retrieval_notes.json` 记录另一产品 Food Systems Dashboard 的两个 403 和一次 429。核验采用上述独立原始研究，没有将两个机构产品视为同一发行。
- `verification.json` 保存实际运行结果。取证未获取数据文件。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch115/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 115
```
