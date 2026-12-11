# Phase 05 第 99 批 · 位置观测和临床结局的证据边界

按基线 `fc99630987634cde8421dadf2c292d9a768bb81d` 复核两个待补需求。两项获得新的范围证据，原证据状态暂保留。

- **DREQ-0138 组织空间分子表达。** 公开原文明确了位置观测的尺度和共同参考系，证实归档时应分别保留含真实位置的观测与区域汇总。本批只核定性角色及发行出处。仍缺同位置定量记录、单位、归一及版本的核验。[原始论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10356619/)
- **DREQ-0272 肿瘤机制实验及功能结果。** 两项临床观察研究补充了第 9 批范围判定。正式论文区分入组时未接受治疗、随访期间治疗转换、长期临床结局和竞争事件。该证据支持区分临床聚合指标及风险分母。原需求所需的独立功能读数与机制证据仍未核验。[原始队列一](https://pmc.ncbi.nlm.nih.gov/articles/PMC4863946/) · [原始队列二](https://pmc.ncbi.nlm.nih.gov/articles/PMC11140579/)

`adjudications.psv` 保存每项原 ID、证据判定和适用范围。`evidence_receipts.json` 保存三个原始来源的发表版次、访问时间、响应哈希和六处定位。`retrieval_notes.json` 记录用于复核的三个原文入口没有检索失败。取证仅限出版物，未获取受试者记录、研究数据或实现产物。

从仓库根目录运行：

```bash
python 01_research/phase_05/specialist_batch99/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 99
```

`verification.json` 保存工程一致性验证结果。本批新增重点范围补齐 0，正式准入 0，G2 开放。
