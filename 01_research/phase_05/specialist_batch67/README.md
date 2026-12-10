# Phase 05 第 67 批代谢物谱制品与鉴定证据复核

本批继承 `3a14f5548af42c9dff40655c688a22359dc72e5e`。北京时间 2026 年 12 月 11 日读取官方参考物登记和运行目录、标准原文、正常人尿观察论文及参考发布清单。原 DREQ 与候选处置保留。两项达到限定的重点范围补证，正式准入为 0，G2 开放。

| DREQ | 原文结论与边界 |
| --- | --- |
| DREQ-0080 | BMRB 两个常见分析参考物的实际运行目录分别列出原始信号和处理目录。参考物登记与理论条目区分。当前证据限于分析参考物的运行级制品和目录关系。临床尿样原始制品、信号校准及数值仍未核验。 [BMRB 数据类型](https://bmrb.io/metabolomics/) · [柠檬酸根运行目录](https://bmrb.io/ftp/pub/bmrb/metabolomics/entry_directories/bmse000076/nmr/set01/1/) · [葡萄糖运行目录](https://bmrb.io/ftp/pub/bmrb/metabolomics/entry_directories/bmse000015/nmr/set01/1/) |
| DREQ-0081 | MSI §2.9 给出鉴定和注释置信层级。正常人尿观察原文表 5 可核查从实际观测到参考标识和谱匹配质量的字段关系。公开结构发行清单和实验参考物可追溯，具体人体样本的身份断言仍依赖其观察证据。 [MSI 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC3772505/) · [正常人尿观察原文](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0073076) · [UMDB 发行清单](https://www.urinemetabolome.ca/downloads) |

`adjudications.psv` 保存科学单位、纳排、类型处置、科学与评价边界。`evidence_receipts.json` 保存来源版本、目录回执 SHA-256 和原文定位。`retrieval_notes.json` 记录一个 Figshare 固定版本公开元数据但标注访问限制，其响应未返回文件清单。BMRB 登记和目录本身未声明发行日期或可冻结的版号，本批按 accession、特定的运行目录和实际回执哈希定位。未读取或保存原始谱、结构制品、个人记录或其他科学载荷。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch67/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 67
```
