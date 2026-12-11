# Phase 05 第 80 批普通木材物性与饮用水制造核算复核

固定基线 `6e311a712dc98ae163c56b5e1f15ceda26a44e16`。与第 2–79 批排重后，本批完成两项限定补证并延续一项待证。累计 287/449 项取得限定范围证据，162 项仍需补证。正式类型准入 0，G2 开放。

- `DREQ-0491`。原著明示同一木材小样有密度、顺纹剪切和解剖结构观测。统计进一步聚合到样盘。水力传导量由几何信息计算，保留派生角色。SciELO 附档 v1 的公开清单只有图件，本次未验证逐小样数据、个体身份或位置。[原著](https://www.scielo.br/j/rod/a/f5DdBxhzLRxdZgQJVshMMtH/?lang=en) · [固定附档](https://doi.org/10.6084/m9.figshare.14291142.v1)
- `DREQ-0501`。Vöslauer 的 ESRS 2026 披露在 PDF 第 13 页定义组织边界，在 PDF 第 34–35 页报告 2025 会计期的能源实耗和每百已灌装瓶的归一化耗用。只登记企业已报告的会计期与分母。单厂、单线及同口径误差未证。EIA 的食品制造行业调查另有标准误差，适用于该调查总体。[企业原报告](https://www.voeslauer.com/downloads/austria/ESRS-Report-2026.pdf) · [EIA 统计原表](https://www.eia.gov/consumption/manufacturing/data/2022/pdf/Table6_1.pdf)
- `DREQ-0074`。原文补到甘油骨架构象的占比定义及随模拟时钟变化的汇总，另篇光谱原文提供时间平均的占比估计。作者提及的羟基扭转转换为另一状态定义，且未展示数据。尚无同一骨架状态集合的独立时序转移证据，沿用待证。[模拟原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC4201037/) · [谱学原文](https://doi.org/10.3390/ijms24032766)

`adjudications.psv` 保存观测粒度、纳排和裁定。`evidence_receipts.json` 保存来源、版本、访问日期、响应哈希与原文定位。`retrieval_notes.json` 保存受限、被排除及未采用响应。`scope_reconciliation.json` 保存前后累计与排重复算。`verification.json` 保存本批独立核验输出。未获取科学载荷，未归档操作、场地精确位置或材料个体身份。

在仓库根目录复跑通用和跨批检查。

```bash
python -B 01_research/phase_05/specialist_batch80/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 80
```

验收时还用 `--source-cache /tmp/ai4s-b80` 复验 10 份公开文档和元数据响应哈希、字节数及关键字段。与回执一致的响应可按 `SOURCE_ID.fetch` 命名回放。带缓存的检验使用 `pdftotext` 核查两份官方报告的统计栏目。
