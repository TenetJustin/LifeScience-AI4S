# Phase 05 第 69 批参考材料与跨实验室技术性能复核

继承 `ba6d353547d67dd23fc73e53667c8ff580265b0b`。北京时间 2026 年 12 月 11 日实际读取 NIST SRM 1950 证书及原论文正文。原 DREQ ID 和语义处置保留。逐项核验 3 项，其中 2 项达到限定的重点补证，1 项仍待证。正式准入 0，G2 开放。

| DREQ | 结论及原文边界 |
| --- | --- |
| DREQ-0509 | NIST SRM 1950 证书对认证值和非认证值分别列示，修订史确认 2023 年部分值调整过认证状态。2017 年研究实际用同编号材料作重复测量。历史有效证书版次、具体瓶号和逐运行数据未获证实。 [NIST 证书](https://tsapps.nist.gov/srmext/certificates/1950.pdf) · [实测原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6317696/) |
| DREQ-0511 | 共用协议的跨实验室原研究明确实际遮蔽范围、重复结构和材料身份。另有同参考物的不同工作流研究，可核查重复到汇总的分母边界。跨实验室共识值保持其研究范围，认证状态以证书为准。 [共同协议](https://pmc.ncbi.nlm.nih.gov/articles/PMC6317696/) · [不同工作流](https://pmc.ncbi.nlm.nih.gov/articles/PMC5711491/) |
| DREQ-0521 | 本次定位到据跨实验室共识值比较用户输入的工具。所核正文未提供冻结的计算测试输入发行、确定测试样本清单和评价切分，保留待证。 [工具原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11493136/) |

`adjudications.psv` 记录观察单位、排除规则、科学和评价粒度，以及每项的证据限制。`evidence_receipts.json` 保留官方 PDF 或原论文正文来源、获取日期、版本、HTTP 回执哈希与原文定位。`retrieval_notes.json` 记录两个路径的 404 和直接 DOI 解析的代理拒绝，及对应已取权威替代路径。只保留证据语义，未取得个人数据、实验运行载荷、附录数据表或可执行材料。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch69/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 69
```
