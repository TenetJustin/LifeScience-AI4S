# Phase 05 第 119 批 · 公共统计的零值、缺失和估计

按基线 `0bc80a715e31709b5e26daa6e50b83fb62ab3d00` 为 DREQ-0475 补充加拿大统计局的独立发布证据。这与第 106 批的海洋观测质量标记分别适用于不同档案语境。

- 加拿大统计局的规范规定，常规零符可能表示真零或舍入零。在两者有必要区分时，可用专门符号标识舍入零。特定时段缺值、保密抑制和可靠性不足各有定义。WDS 正式字段说明将显示符号与状态分别存放。[标准表符号](https://www.statcan.gc.ca/en/concepts/definitions/guide-symbol) · [WDS 发布字段说明](https://www.statcan.gc.ca/en/developers/wds/user-guide)
- 2025 年一季度正式人口估计发布表明，估计采用经过调整的普查计数作基准，同时有其独立的初步或修订状态。该来源支持在同一地域和参考期内按统计角色追踪估计与计数。[官方发行说明](https://www150.statcan.gc.ca/n1/daily-quotidien/250618/dq250618a-eng.htm)

证据只覆盖行政统计元数据。DREQ-0475 原需求仍缺同一科学语境中有效阴性、未判定和评价失败的可审计记录。未读取统计数值、个体记录或数据文件。原 ID 保留，未增加重点补齐。

`adjudications.psv` 保存范围判定。`evidence_receipts.json` 保留三个正式来源及六处原文定位。`retrieval_notes.json` 记录实际 403、404 和题名不符的页面及正式替代。批次复验结果见 `verification.json`。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch119/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 119
```

正式准入 0，G2 开放。
