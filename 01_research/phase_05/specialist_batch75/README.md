# Phase 05 第 75 批临床红氧读数与树路径度量复核

继承 `a691ee78eeceeec18eac2111050a41e596e02d50`。北京时间 2026 年 12 月 11 日读取原始论文和正式发行元数据。核验 2 项，均取得限定范围的重点证据。保留原始 DREQ 和语义处置，正式准入 0，G2 开放。

| DREQ | 补证及适用范围 |
| --- | --- |
| DREQ-0089 | 已实核非感染性神经退行性疾病原研究独立报告末端电子传递链酶活性及其单位，补齐第 73 批所缺的活动端。血浆红氧状态由另一篇原文支持。两种观察须各自保留样本和出处，活性结论限于论文报告的分析条件。尚无体内电子流记录。 [临床活动原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8513980/) · [血浆状态原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC3288635/) |
| DREQ-0215 | 第 17、33、44、50、57 批未能核查具名两端和路径尺度。此次在正式发表的 Table 2A 查到 Smilodontini—Barbourofelidae 与 Homotheriini—Barbourofelidae 两对路径各报 9 个节点，时间标度分别为 43.5、40.8 百万年。树路径、形态角度和作者采用的分类假说分别保留出处。形态检验显著性不能用作路径长度的置信区间。 [出版原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6934287/) · [计数方法对照](https://pmc.ncbi.nlm.nih.gov/articles/PMC5897650/) · [对照补充清单](https://api.figshare.com/v2/articles/5956735/versions/2) |

`adjudications.psv` 保存观测与评测单位、纳排、科学依赖及证据层级。`evidence_receipts.json` 保存实际 HTTP 回执、哈希、版本和原文定位。`retrieval_notes.json` 记录了 DREQ-0160 的季节性皮肤研究候选为何未采用。研究未取得个人健康记录、原始仪器读数、底层树或实验与附录数据文件。表中公开汇总读数来自出版原文。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch75/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 75
```
