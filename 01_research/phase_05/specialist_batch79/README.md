# Phase 05 第 79 批教育评测轨迹与滑膜样本复核

继承 `a7c91780fdef17815ab50d9ad371e945faea3957`。北京时间 2026 年 12 月 11 日读取正式论文、固定版本的数据说明及发行页。2 项达到各自限定的重点范围补证。原 DREQ ID 和候选处置保留，正式准入 0，G2 开放。

| DREQ | 核验结论与界限 |
| --- | --- |
| DREQ-0556 | EdNet 作者报告实际教育平台交互，固定版说明区分题组接收、答题提交、随后查看讲解与回看。讲解 ID 与题组 ID 的对应关系明确，题组内容与交互档案有各自的真实元数据入口。适用范围限于有来源、时间和匹配键的答后场景。真实日历时间经移位，未核档案内容字节、逐人事件、重复对应或真实切分。 [论文 v3](https://arxiv.org/abs/1912.03072v3) · [固定版数据说明](https://github.com/riiid/ednet/blob/27db572eeaf4455a1f6c029ba27e34f78bb49d73/README.md) |
| DREQ-0589 | 非感染性临床滑膜研究发表了独立免疫细胞组成与分子丰度数据，并在同来源标本范围内报告统计整合。两端计量需各自保留来源与分母。证据限标本层，不能证明所有标本齐套、单细胞关联或机制。 [临床原始论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6602051/) |

`adjudications.psv` 保存观察和评测单位、纳排、出处和适用范围。`evidence_receipts.json` 保存实际 HTTP 回执与哈希、来源版本、原文定位及两个档案预览元数据。`retrieval_notes.json` 记录本批采用路径的获取限制条目。本次对档案只访问 HTML 预览元数据，未取得学习行为或临床个案、图像、序列、分子标识原始文件或其他研究载荷。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch79/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 79
```
