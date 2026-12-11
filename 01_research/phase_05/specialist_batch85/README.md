# Phase 05 第 85 批临床代谢代理与综合图谱复核

继承 `db01baf63706ad4f15d064243b1edd306586d7ed`。北京时间 2026 年 12 月 11 日实取原始论文及正式图谱发行清单。核验 2 项，其中 1 项取得限定范围证据，1 项保留待证。原 DREQ ID 和类型处置保留，正式准入 0，G2 开放。

| DREQ | 独立复核结果 |
| --- | --- |
| DREQ-0087 | 两项既有临床检查的回顾性研究有同窗独立实测血糖与器官标准化影像摄取指标。作者报告指标在各自研究中的定义，最大值与均值保持分别归档。适用范围限于器官葡萄糖利用相关的影像代理与实测表型之间的配对。未核逐人数据，也不能用摄取代理得出整条通路活性或通量。 [器官最大摄取原文](https://www.nature.com/articles/s41598-018-20529-4) · [器官平均摄取原文](https://link.springer.com/article/10.1186/2191-219x-3-50) |
| DREQ-0690 | 核实 Monarch 固定日期归档目录、实体层角色及论文的人体疾病表型展示例。尚无可复验的同版跨一级联合结果与拆分不能恢复的证据，保持待证。 [作者论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10767791/) · [归档目录](https://data.monarchinitiative.org/monarch-kg/2023-12-16/index.html) |

`adjudications.psv` 保存可追查的单位、纳排、用途和证据边界。`evidence_receipts.json` 保存版本、实取回执时间、正文哈希及定位。`retrieval_notes.json` 记录有实验性代谢干预的候选原文不进证据及实际替代。未取得患者数据、临床图像或图谱载荷，未记录实验参数。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch85/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 85
```
