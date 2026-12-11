# Phase 05 第 97 批 · 常规临床功能与复测判据

根据基线 `ba93acc0241adab029fa39d63a191a3f1f374402`，复核两项未完成需求。两项均取得新的范围证据，保持待证。

- **DREQ-0160 其他器官功能与负荷响应。** 原作者摘要记录了排出日记、实际排出量和同一研究的主观迫切评分，报告两种量的相关较弱。另一项原始研究的公开表格列明居家实测排出量的 mL 单位及缺失统计。支持分开观察体积、主观量表和实际排出前负荷。当前来源不足以验证最后一项与同次功能读数的配对，器官专科边界亦待核。[原作者摘要 DOI](https://doi.org/10.3109/21681805.2014.932842) · [居家体积原始研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC13659081/)
- **DREQ-0587 免疫稳态变化及恢复轨迹。** 原始临床统计研究明确比较同一人的前后结果，用于检出质量偏差；其变化阈值不产生基线回归结局。限定自然活动检索一次超时，一次返回零命中，未找到有可核同人恢复判定的新例。保留真实个体基线、实际复测和事件后恢复判定三项验收条件。[原始临床统计研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC7755783/)

`adjudications.psv` 记录观测单位、纳排、近邻及评估尺度。`evidence_receipts.json` 保存来源版本、获取日期、响应哈希和证据定位。`retrieval_notes.json` 记录实测检索限制。分析均依据公开原文及摘要，未获取个体资料或研究载荷。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch97/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 97
```

`verification.json` 保存批内一致性结果。新增重点范围补齐 0，正式准入 0，G2 开放。
