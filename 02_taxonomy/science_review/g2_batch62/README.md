# DREQ-0234 的未调查、缺报、未检出和计数

固定基线 `cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e`。接续事件内计数复核，定点查看 NEON 鸟类点计数产品 DP1.10003.001 的官方指南和 GBIF 的正式调查发布标准。只核出版定义、表关系和版本，未取科学观测行或数据文件。 [既有事件级复核](../g2_batch59/README.md)

NEON 的 vD 指南（2024 年 4 月 9 日）第 3.7 节按 `eventID` 描述事件表与计数表的连接，并明确数据可能有未报或重复记录。vG（2026 年 3 月 23 日）第 3.3 节明确，因故无法采样也可生成调查记录，以 `samplingImpractical` 记录非 OK 状态。vG 第 3.7 节把连接键描述为 `eventID`、`plotID` 和 `pointID`。两版文档的键描述不同。RELEASE-2025 于 2025 年 1 月 29 日生成，DOI 登记未指向该版确切的字段字典。现有证据不足以给 RELEASE-2025 回填 vG 的键、异常状态或物种级编码。 [NEON vD](https://data.neonscience.org/api/v0/documents/NEON_bird_userGuide_vD) · [NEON vG](https://data.neonscience.org/api/v0/documents/NEON_bird_userGuide_vG) · [固定发行 DOI](https://api.datacite.org/dois/10.48443/3nka-yg96)

GBIF 正式 v2.0 指南第 7.3 节区分显式未检出与隐式未检出。显式结果可用 `dwc:occurrenceStatus=notDetected`。从缺行重建隐式未检出需要已完成的调查、已完整声明的分类范围和该发布明确采用隐式策略。`eco:isAbsenceReported=false` 表示没有显式报告，单独使用无法识别缺报或未检出。该标准约束词汇解释，仍需发行证据才能应用到具体 NEON 版本。 [官方标准第 7.3 节](https://docs.gbif.org/guide-publishing-survey-data/en/#reporting-absences-or-non-detections) · [官方固定版](https://github.com/gbif/doc-guide-publishing-survey-data/releases/tag/v2.0)

| 状态或结果 | 本批证据约束 |
| --- | --- |
| 未调查 | 需事件的明确未采样状态。后版指南有正式例证，RELEASE-2025 的具体字段仍待绑定。 |
| 缺报 | 已调查而没有匹配明细时保持未知。NEON 指南明确遗漏的现实可能。 |
| 未检出 | 只按明确状态或所适用发行已声明的隐式范围政策认定。 |
| 个体计数 | 保留实际记录的计数及其观察单位，不能用明细行数代替。没有可信语义的零值保留待核。 |

七项官方文档和元数据、六处报告页内的定位文字及九个合成案例通过复跑。后续所缺限定为 RELEASE-2025 专属字段词典或出版声明，以及同版的物种级状态、隐式策略与调查分母证据。DREQ-0234 仍为事件范围候选，原第 89–91 条未改，G2 开放。 [证据回执](source_receipts.json) · [逐项判定](review.json) · [验收回执](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch62/verify.py | cmp - 02_taxonomy/science_review/g2_batch62/verification.json
```

可另传 `--response-dir`，在装有 `pdftotext` 的环境复核原响应与已定位的安全说明文字。
