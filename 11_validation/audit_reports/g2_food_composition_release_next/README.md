# DREQ-0666 食品组成的样本观测、参考汇编与发行更正

USDA 同一目录地址实际返回两种页面。其中一份将 Foundation Foods 标为 `October 2026 v2 (CSV)`，说明 2026-11-19 更正了 CSV 下载问题。三次后续请求得到 `October 2026 (CSV)` 页面，其 Last-Modified 日期为 2026-10-26，页面不含更正说明。最后一次复查再次获得带更正说明的相同字节。两份目录指向相同文件名。发行日志另列 10 月的 FoodData Central 16.0 和 11 月的 16.1。既有和本轮 HEAD 的长度、Last-Modified、ETag 一致，更正前文件身份、实际载荷哈希及目录响应差异的原因仍待证。 [目录](https://fdc.nal.usda.gov/download-datasets/) · [目录差异](catalogue_variance.json) · [官方发行日志](https://fdc.nal.usda.gov/log/) · [先前回执](../g2_type_intake_next/source_receipts.json)

| 原证 | 观测与内容边界 |
| --- | --- |
| USDA Foundation Foods 文档 | 明示可查看逐独立样本的特定数值，并以 FDC 标识定位样本。来源还解释过去某些汇总会丢失各个样本之间的变异。定量限和实际数值语义分别记录。现有文档可支持独立样本级候选，具体版的行仍待核。 [Foundation Foods 文档](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) |
| 英国政府 CoFID 2021 及同版指南 | 2021-03-19 更新数据与指南。指南第 5、7、8 页分别说明复合样本、按食品代码排列表值和逐营养素可混有实测来源或计算估计。复合样本本身可以实测，只能把结果归于实际测量的组合。CoFID 的 `Tr` 与 `N` 分别按原定义表示痕量及有存在依据但缺可靠定量，二者均须保留状态。 [英国发布页](https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid) · [官方 2021 指南](https://assets.publishing.service.gov.uk/media/60538e66d3bf7f03249bac58/McCance_and_Widdowsons_Composition_of_Foods_integrated_dataset_2021.pdf) |

狭义候选为可回查实际样本、食品状态、分析物、单位和质量或体积基准的直接组成观察。A14.01.01 与 E04.06.01.01 均包含更宽的食品条目范围，其中直接组成观测作为待审路径。理化及感官性质的相邻项按实际测量终点另审。混合汇编、派生值和直接观测均需逐行回到其来源与粒度，独立定量的样本类型按原标准另作科学裁决。 [候选规则](review.json) · [原专业复核](../../../01_research/phase_05/specialist_batch21/README.md)

## 复跑及剩余条件

五份公开说明及变体快照、一次仅响应头检查与 11 项合成边界用例通过。Foundation 文档的探查响应与固定响应字节不同，结论使用通过关键原文定位的固定响应。实际行、各数值的类型与单位、两轨候选的排他性和独立正式接受仍需查证。本轮未取实际数据文件或执行许可变更。 [来源回执](source_receipts.json) · [核验结果](verification.json)

```sh
set -o pipefail
audit=11_validation/audit_reports/g2_food_composition_release_next
python -B "$audit/collect.py" > /tmp/ai4s_food_scope_current.json
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
```

可用 `collect.py --cache` 将公开响应保存到已有临时目录。`verify.py --source-cache` 核查保存到该目录的同一批原始文档字节，目录变体快照文件名为 `USDA-RELEASE-OLDER`。在线响应可变化，在线回执与两份固定目录响应分别保存。
