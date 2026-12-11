# Phase 05 第 71 批临床观察与公开评测输入复核

基线为 `694aa11a86a319f550584f50fcf20ff43b0c8589`。北京时间 2026 年 12 月 11 日取得原论文、专业规范和固定版本的公开出版元数据。逐项核验 3 项，均达到各自限定的重点范围补证。原 DREQ、赋型处置保留，正式准入 0，G2 开放。

| DREQ | 补证与边界 |
| --- | --- |
| DREQ-0521 | 接续第 69 批。已取得固定版本 DOI、作者声明的检索任务、查询和参照划分、开放许可字段及提交的文件清单。关联结果记录受限，其公开说明只能佐证所声明的分区。未独立重验逐文件授权、记录和去重。 [开放输入版](https://zenodo.org/records/19368733) · [结果记录](https://zenodo.org/records/19369130) |
| DREQ-0577 | 临床指南及真实血清比较确认需将结合读数与独立功能读数分别解释。同名或类似名称不足以推断活动。本批不核个体或临床阈值，也不使用构建或测量操作的信息。 [欧洲甲状腺协会指南](https://pmc.ncbi.nlm.nih.gov/articles/PMC6140607/) · [原始临床研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC11466803/) |
| DREQ-0590 | 非感染性临床组织观察定义并报告同灶的 T/B 细胞空间分区。专业规范图 3 支持连续切片指示焦点内的区域格局。证据限组织观察关系，不能推出单细胞接触、功能或因果。 [配对临床病理原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11443036/) · [专业病理规范](https://pmc.ncbi.nlm.nih.gov/articles/PMC5530351/) |

`adjudications.psv` 保存观测与评测单位、纳排范围、独立性及证据限定。`evidence_receipts.json` 保存 DOI、版本、真实 HTTP 回执及关键原文定位。`retrieval_notes.json` 记录两个历史候选链接的重定向失败及替代性公开例证。研究未读取个人与组织图像、基准谱图、算法载荷或实验记录。程序检查字段、原 ID、来源引用和既往补证排重，科学边界仍按逐条证据认定。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch71/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 71
```
