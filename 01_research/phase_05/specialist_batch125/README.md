# Phase 05 第 125 批 · 人群实测与统计估计的归档边界

按基线 `259425eca2ebca0a92549eccad01e071161d861f` 延续 DREQ-0642。第 57 批审查了临床时序。此批新增公开人群调查及其汇总估计的独立原证。

NCD Risk Factor Collaboration 正式刊文确认，纳入资料来自有实际血压测量的代表性人群调查。发表结果另以国家、年份和年龄层报告年龄标准化患病率和不确定性。两者需要分别记录观测单位、分母及来源。WHO 另有独立的 2023 年全球报告出版记录。[正式研究原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8446938/) · [WHO 全球报告](https://www.who.int/publications/i/item/9789240081062)

本批证据仅支持区分直接观测和派生统计。原需求的直接响应、敏感性参照和适用条件仍未获得实证，继续待证。取证未下载统计数据或个体资料。

`adjudications.psv` 保存原 ID、观测及评价单位、纳排和证据状态。`evidence_receipts.json` 保存两个正式出版物的版本、访问状态、哈希和四处定位。`retrieval_notes.json` 记录本次采用的两个来源没有访问失败。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch125/verify.py
python 09_scripts/phase05/verify_scope_batches.py
```

`verification.json` 保存批内结果。运行时的全量聚合通过，并按各自表头复核了当时 123 个批次的 436 行，无列偏移。本批新补齐 0，正式准入 0，G2 开放。
