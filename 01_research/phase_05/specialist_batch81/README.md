# Phase 05 第 81 批自然视瞳观察与炎症恢复复核

基线为 `6e311a712dc98ae163c56b5e1f15ceda26a44e16`。北京时间 2026 年 12 月 11 日实际获取观察原文和一份期刊正式摘要。两项均新增可定位证据，原条整体仍待证，重点补齐 0，正式准入 0，G2 开放。

| DREQ | 补证及待证边界 |
| --- | --- |
| DREQ-0160 | 自然环境观察实证同一受观察者的近眼光暴露与瞳孔记录可同步；研究明确区分近眼物理读数、瞳孔图像和由图像估计的毫米直径。实际个人负荷已在眼瞳孔子范围内定位，其他剩余器官边界待验证。室内外场景层比较用于界定组级证据的限度。 [同步记录原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13401600/) · [瞳孔计量原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11295891/) · [自然场景对照](https://pubmed.ncbi.nlm.nih.gov/41946222/) |
| DREQ-0587 | 原研究明确记录自然赛事前及后续两次随访，图题和正文说明实际报告了个体炎症标志变化。组级回归基线的表述不提供逐人恢复判定，仍保留待证。 [随访原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC5005625/) |

`adjudications.psv` 保存观察与评测单位、纳排条件、实测及派生区分和补证缺口。`evidence_receipts.json` 保存实际 HTTP 回执哈希、发布版本、取证时间和定位。`retrieval_notes.json` 记录预印本路径 403 及可用正式摘要，视瞳与复访观察证据按正式可访问原文保存。未获取人体图片、病例、个人记录、原始光谱、炎症原始轨迹或研究操作细节。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch81/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 81
```
