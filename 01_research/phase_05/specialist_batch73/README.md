# Phase 05 第 73 批基础呼吸与自然生理重复观察复核

继承 `07cb124ce765d277cece1598f916a35cef514774`。北京时间 2026 年 12 月 11 日，读取五项正式出版的非感染性临床与自然观察原文。在 3 项候选中，1 项获得重点范围补证，2 项保留待证。原有 DREQ 和类型处置保留，正式准入 0，G2 开放。

| DREQ | 结果与证据 |
| --- | --- |
| DREQ-0090 | 承接第 61 批。当时只有人的整体气体交换资料。本次核到人源细胞样本的实测耗氧率时间轴、基础观察窗和代表性时序。所纳入的证据限初段基线及计量口径。关于后续实验状态的内容没有进入取证，未读取原始逐运行数据或独立核对读数。 [肾病队列](https://pmc.ncbi.nlm.nih.gov/articles/PMC8006313/) · [纤维肌痛队列](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618515/) · [糖尿病队列](https://pmc.ncbi.nlm.nih.gov/articles/PMC11893319/) |
| DREQ-0089 | 人群临床研究的血浆指标直接补充了氧化还原状态及对象边界。细胞耗氧证据不能确认具体电子传递活动，其一侧仍缺独立读数。保留待证。 [原始眼部慢病研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC3288635/) |
| DREQ-0587 | 正常人体自然周期研究证实同一队列开展实际重复访视，并报告分阶段炎症指标分布与重复访视状态。仍未见可独立核对的同一对象回归其参照基线结局，组级时相变化不支持个体恢复结论。保留待证。 [原始 BioCycle 研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC3282877/) |

`adjudications.psv` 保存各项真实观察单位、必要语境、纳排、评测分母和科学证据缺口。`evidence_receipts.json` 保存原文版本、实际 HTTP 回执与出处锚点。`retrieval_notes.json` 记录原题录尝试未能回查可用原始摘要的实际结果与可用替代文献。仅研究公开原文的范围和计量，未读取图像、个体记录、实验参数作为成果、原始轨迹或其他研究载荷。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch73/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 73
```
