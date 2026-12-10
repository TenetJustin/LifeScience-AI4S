# Phase 05 第 84 批湿地水质、河道修复与田间防护复核

固定基线 `db01baf63706ad4f15d064243b1edd306586d7ed`。与第 2–83 批排重后，本批两项限定补证、一项待证。累计 291/449 项，余 158 项。正式数据类型准入 0，G2 开放。

- `DREQ-0503`。SFWMD 2026 年正式报告第 5B 章说明 2025 水文年的地表水现场样本来源，并分别发表湿地出入口的流量加权总磷浓度（µg/L）。年度均值、单样本浓度和磷负荷分别编目。本次未核原始样本、检测批次和位置。[官方发布索引](https://www.sfwmd.gov/science-data/scientific-publications-sfer) · [正式章节](https://sfer-docs.sfwmd.gov/2026_sfer_final/v1/chapters/v1_ch5b.pdf)
- `DREQ-0505`。另一项河道恢复研究的原作者摘要报告一期修复前 3 年和修复后最长 8 年的实际河水溶氧观察（mg/L），并单列 7 条参考溪流。渠道化前缺当地直接观测。全文入口返回 403，使用出版社登记的作者原摘要与主管机构的公开项目说明。未核单样本关联、位置及因果。[论文正式登记及摘要](https://api.crossref.org/works/10.1111/rec.12058) · [主管机构资料](https://www.sfwmd.gov/our-work/kissimmee-river)
- `DREQ-0412`。既有林带的田间减风结果有出版摘要支持。摘要未明确同窗独立开阔参照的实际测量及配对键。风洞样机资料无法补齐同田间对照，继续待证。[原作者摘要](https://doi.org/10.1007/s10457-013-9671-4)

`adjudications.psv` 保存科学范围、观测单位和纳排。`evidence_receipts.json` 保存版本、访问日期、响应 SHA-256 及原文位置。`retrieval_notes.json` 保存受限和未采用的请求。`scope_reconciliation.json` 保存前后累计。`verification.json` 保存独立工程核验结果。未获取科学记录、样本或精确坐标，未归档工况、操作和实验流程。

从仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch84/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 84
```

带 `--source-cache /tmp/ai4s-b84` 的验收还复验了 7 份公开文档或题录的哈希、字节数及关键字段，使用 `pdftotext` 核对报告栏目。相同的历史响应可按 `SOURCE_ID.fetch` 命名回放。网页内容更新应保留新回执。
