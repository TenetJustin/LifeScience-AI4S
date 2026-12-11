# DREQ-0190 固定发行与状态词典核查

固定基线 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7`。2026-12-11（北京时间）复核 NEON 固定发行，并用另一宏观数据的固定版出版说明验证状态标签反例。DREQ-0190 维持限域候选，第 52 条与 G2 保持现状。

## NEON 发行与未决字段

产品 `DP1.10055.001` 与 DOI `10.48443/p75s-7p48` 在发行级和固定产品级接口均落实到 `RELEASE-2026`，生成时间为 2026-01-23 00:07:49 UTC。固定产品级接口列五项规格，含 2026-03-16 的 vG 指南及 v2 快速指南，无单列的版本绑定变量字典。v2 快速指南把 `phe_statusintensity` 表和描述各列说明、单位的 `variables` 工件分别列出。vG 说明可以提供产品语义，其修订时间晚于本次固定发行。 [NEON 官方发行](https://data.neonscience.org/api/v0/releases/RELEASE-2026) · [固定产品](https://data.neonscience.org/api/v0/releases/RELEASE-2026/products/DP1.10055.001) · [快速指南 v2](https://data.neonscience.org/api/v0/documents/quick-start-guides/NEON.QSG.DP1.10055.001v2) · [已核指南日期](../../../02_taxonomy/science_review/g2_batch63/review.json)

公开接口规格的固定逐文件检索要求地点与年月参数，未见独立的变量字典接口。发布索引有全局可用清单的名称及发行方声明摘要，本次只记录该元数据。实际观察日的列级取值保证、明确的未知与未调查编码仍需同一发行绑定的字典及范围文证。 [NEON 官方接口规范](https://raw.githubusercontent.com/NEONScience/neon-data-api/refs/heads/main/packages/docs-app-swagger/src/swagger.json)

## Dryad 固定版反例

Dryad DOI `10.5061/dryad.x69p8czjq` 的发行元数据指向版本记录 `178529`，版本 3，2022-05-17，公开且标为 Published。该版的发布使用说明明确披露缺值，说明配套分析对部分缺值进行了估计，同时明确 `Include_Analysis_Species` 等字段的 yes/no 表示是否纳入分析。不能据此判断已访查个体的繁殖阶段是否出现，也无法由版本说明重建实际观察日与未调查编码。 [Dryad 发行元数据](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.x69p8czjq) · [Dryad 固定版说明](https://datadryad.org/api/v2/versions/178529)

## 执行与复跑

六项官方元数据和公开说明均返回 HTTP 200。保存访问时间、响应摘要及必要锚点。未请求发布清单正文、位置特定文件、科学记录或操作说明。八项合成判例及发行锚点离线复跑通过。`capture_scope.py` 可另存线上回执，依赖 `pdftotext`。

```bash
scope_dir=11_validation/audit_reports/phenology_release_semantics_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

同目录另有受托的 [06.01 编码对照研究独立判读](notation_research_independent.md) 和 [对应文档回执](notation_source_receipts.json)。
