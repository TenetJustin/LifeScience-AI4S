# Phase 05 第 123 批 · 食品样本、获取事件和结果的归档关系

按基线 `99b40298684e2d1bf35ca74f30259591c37f5e72` 延续 DREQ-0674。第 92 批已核公共成品组及产品身份。本批新增两套机构的公开归档说明，厘清样本结果在什么粒度可被引用。

- **EFSA。** 官方数据标准页面明确 SSD2 用于描述食品样本与结果。Crossref 题录确认正式版本为 2.0、出版于 2013 年 10 月。期刊入口及备用全文入口返回 HTTP 403；另一个归档检索返回的文献 DOI 不符。所获证据只支持标准身份和通用描述角色，未核 SSD2 正文和具体字段。[EFSA 官方说明](https://www.efsa.europa.eu/en/data/data-standardisation) · [正式 DOI 题录](https://api.crossref.org/works/10.2903/j.efsa.2013.3424)
- **USDA。** Foundation Foods 官方 2024 年 4 月版说明，同次获取可含多个独立样本，组合后的结果使用合样分析单位。该证据支持把获取事件、独立样本和合样汇总分别记录。[USDA 正式文档](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/)

DREQ-0674 仍缺同一样本与原需求所指结果的可回查关系及其可信度，两机构的通用说明也没有提供可直接互认的身份键。本批保持待证，未读取数据文件、样本实例或实际观察结果。

`adjudications.psv` 保存原需求及鉴别条件。`evidence_receipts.json` 保存三个来源的版次、状态、哈希与五处定位。`retrieval_notes.json` 保存两次 403 和一次文献标识不符，以及实际使用的局部替代证据。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch123/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 123
```

`verification.json` 保存批内一致性结果。初次跨批复验中，第 122 批来源引用字段待修复；截至第 121 批的基线和本批来源引用已分别核对。本批新增重点范围补齐 0，正式准入 0，G2 开放。

主线复验已在第 122 批引用字段修正后跑通至第 123 批，累计限定补证 316/449 项。 [跨批回执](../../../11_validation/audit_reports/g2_scope_receipt_batch123.json)
