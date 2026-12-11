# 官方 FoR–FORD 对照表的组级和字段级边界

固定基线 `8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4`。2026-12-11（北京时间）独立复核 Phase 01 的 01.11，对照现有映射 CSV 中三条邻接关系，并从同一官方原表补取一个六位科目的明确纳排。01.11 维持部分完成，G2 开放。

| 原表位置与对照 | 可支持的分类关系 |
| --- | --- |
| Table 1 B53、D64，4102 Ecological applications → 1.5 Earth and related environmental sciences | 原表无 `(p)`。在这张表的归并口径下，4102 单向进入 1.5。1.5 区块还含 D57 的 3705 Geology，可排除两端等价。 |
| Table 1 B53、D65，4104 Environmental management → 1.5 | 原表有 `(p)`。原表 F54 明确将该组内的 410401 Conservation and biodiversity 排除在 1.5 外。 |
| Table 1 B71、D79，4104 Environmental management → 1.6 Biological sciences | 原表有 `(p)`。原表 E71 明确纳入 410401。D72 的 3103 Ecology 是同一 FORD 区块内独立的其他组。 |

对照文件于 2020-06-30 发布。Contents B10 规定 `(p)` 表示该类别只有一部分与参照类别匹配。Table 1 的 D、E、F 分别为四位匹配组、纳入的六位科目和排除的六位科目。E71 与 D71 恰好并列，但 D71 的 3101 并非 410401 的父组。当前 2025-10-24 版 FoR 原表由 Table 3 B1050、C1051 确认 410401 属于 4104，B1034、C1040 还确认 Landscape ecology 410206 属于 4102。该版本锚点与 2020 对照文件的发布日期各自保存。 [ABS 官方对照](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020for_ford_correspondence.xlsx) · [ABS 当前官方 FoR 原表](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx)

OECD《Frascati Manual 2015》PDF 第 61 页 Table 2.2 确认 1.5 与 1.6 代码和名称。项目 `classification_mapping.csv` 已忠实保留三条组级关系及定位，但缺少 410401 的上述双向区块约束。本次将纳入与排除记录分别保存在 `review.json#/explicit_field_constraints`，供后续审查 Phase 01 组级导入时采用独立字段关系。除明示的字段约束外，其余子项进入哪个 FORD 区块须有对应原证；单向组级归并和这些外部字段均只作为 A/E 的审查证据。 [OECD 官方法规手册](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf)

## 执行与复跑

- 首次默认客户端访问 OECD PDF 和发行页返回 HTTP 403。以项目标识作为 User-Agent 重试，两页均成功。最终四条 HTTP 200、时间、版本、摘要及原表锚点保存在 `source_receipts.json`。两份 ABS 文件及 OECD PDF 原字节的 SHA-256 均与中心证据记录相同。
- `review.json` 保存三项组级裁决、一条六位科目的正反约束以及九个可复跑判例。离线核验包括原 CSV 三条记录、锚点、当前父边和拒绝按同行或父组自动推断的反例。`verification.json` 为实际回执。
- 本次未修改项目全量映射、候选分类树或权威标准文件。审查范围限于这三条组级记录与一个字段，其他标准冲突、跨版本语义及正式签核继续待审。

在仓库根目录运行。实际离线复跑退出码 0，输出逐字节匹配。

```bash
scope_dir=11_validation/audit_reports/authority_mapping_granularity_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

重新核证官方响应可将 `python -B "$scope_dir/capture_scope.py"` 附加输出到临时文件。取证依赖 `openpyxl` 和 `pdftotext`，只访问分类原表、发布信息与报告规范。
