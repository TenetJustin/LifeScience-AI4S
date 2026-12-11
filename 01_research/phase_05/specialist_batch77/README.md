# Phase 05 第 77 批自然观察与筛查轨迹复核

继承 `e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4`。北京时间 2026 年 12 月 11 日实读正式原文、出版者摘要及发行清单。3 项均补充了证据边界，仍保留待证，不计新增重点范围补齐。原编号及科学处置保留，正式准入 0，G2 开放。

| DREQ | 原文与待核界限 |
| --- | --- |
| DREQ-0160 | 昆明队列复测具体皮肤部位的失水率。广州研究明确区分固定检测室条件与季节平均气象。新增证据支持按器官、部位、功能量和条件提出专科候选，尚未验证个体实际暴露负荷或剩余器官范围。两份期刊全文路径返回 403，已取得正式摘要。 [昆明原始摘要](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI%3A10.1111%2Fsrt.12857&format=json&resultType=core) · [广州原始摘要](https://api.crossref.org/works/10.1111/ijd.12741) |
| DREQ-0556 | Dataverse v1.0 有实际发布的项目导出、测试候选和筛查后加入真值的资料。数据字典说明决定时间字段。尚无该运行中候选选择与实时人审反馈的逐项配对依据；后加真值保留其原始语义。 [Dataverse 固定发行](https://doi.org/10.34894/BEJ1OV) · [字段文档](https://asreview.readthedocs.io/en/latest/lab/progress.html) |
| DREQ-0587 | 两项非感染性自然赛事观察报告参赛前后随访，一项明确相对基线差量，另一项报告白细胞的队列范围复访结果。报告层级可复验，仍无可定位的同人按自身参照归基线结论。 [多时点原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9971726/) · [独立自然赛事原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC5032027/) |

`adjudications.psv` 保存逐项范围、评价单位和证据缺口。`evidence_receipts.json` 保存实际 HTTP 回执哈希、版本及可定位短引文。`retrieval_notes.json` 保留网络超时、访问拒绝及替代源的实际证据。未读取个体记录、筛查项目文件、实验操作或科学载荷。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch77/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 77
```
