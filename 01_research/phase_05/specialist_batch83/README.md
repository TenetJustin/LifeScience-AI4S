# Phase 05 第 83 批临床形态与炎症读数复核

基线为 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`。北京时间 2026 年 12 月 11 日查阅 4 项正式原始资料。两项均核实了部分观察与报告层级，仍待证。原 DREQ ID 和处置保留。重点范围新增 0，正式准入 0，G2 开放。

| DREQ | 核验结果及缺口 |
| --- | --- |
| DREQ-0571 | 确认临床组织存在直接的吞入形态证据，以及实际活检阳性与临床可能病例的区别。该原研究没有给出能单独链接非感染病因与活检阳性的分层结果，保持待证。 [形态观察原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6165820/) · [临床队列原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC4602979/) |
| DREQ-0573 | 已核实关节液原研究独立计量炎症介质。另一原始摘要确认有未刺激样本的测量，公开结果主要报告两种条件的差量，自然基线活动结果仍不能单独回查。 [关节液原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584576/) · [临床信号原始摘要](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI%3A10.1111%2Fsji.12521&format=json&resultType=core) |

`adjudications.psv` 保存逐项观察角色、纳排、适用范围及尚缺的对照。`evidence_receipts.json` 保存实际获取时间、版本、回执哈希和可定位原文片段。`retrieval_notes.json` 记录所采用路径的阻塞状态。本批材料均为期刊原文或原始摘要，未记录个体信息、实验设计步骤或活动参数，未获取图像、个人病例或科学数据载荷。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch83/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 83
```
