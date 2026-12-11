# 淡水生态与水资源统计的分类边界预审

基线为 `b0349fca23a58585c837fd567f76f5334196ceea`。2026-12-11（北京时间）复核 14.01 学科覆盖完整性与 14.05 同级分类依据。两项维持部分完成，G2 保持开放。

## 原证与观察对象

| 原证与定位 | 已核范围 | 对候选路径的含义 |
|---|---|---|
| [澳大利亚统计局与新西兰统计局 ANZSRC FoR 原表](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx)，2025-10-24 更新，Table 3 C148:D148，Table 4 B24、D24 | 310304 Freshwater ecology 的分类名及其在 3103 Ecology 下的父级。Table 4 的 3103 定义排除生态学的环境应用。所核 310304 单元格仅提供科目名称。 | 外部学科名可支持淡水生态检索入口的候选依据。完整外延和与 A/E 的等价关系有待科学审查。 |
| [美国 EPA 湖泊调查结果](https://nationallakesassessment.epa.gov/webreport/)，EPA 841-R-24-006，2024 引文，2022 调查期 | 主报告把湖泊底栖大型无脊椎动物群落状况列在 Biological Indicators 下，另列 Physical Habitat。可确认两类报告输出各自的观察对象。仅核报告与公开题录，未读取调查数据。 | 在群落状况这一局部结果范围内，A06.03.02 和 E02.02.01.02 都有内容入口。若资产的主要结论是生境与生物的实证关系，另审 A06.04.02 和 E02.03.01.02。物理生境与群落状况同时出现不足以确认这种关系。 |
| [联合国统计司汇编的 SDG 6.4.2 官方指标元数据](https://unstats.un.org/sdgs/metadata/files/Metadata-06-04-02.pdf)，2024-07-29，pp. 1–2，ER_H2O_STRESS | 指标描述取用淡水量相对可用淡水资源量的比例，并考虑环境流量要求。核验仅限定义，未读取指标统计值。 | 交付对象是水资源压力。环境流量要求影响计量口径。实际的生物群落状态要回到相应的实证报告。指标包括农业用水情境时，若无独立的农田或生产系统结果，A08.04.01 和 E04.05.01.01 也仍待证。 |

EPA 主报告页列有 `08/14/2024` 和年度引文。官方《关键发现》直接链接主报告，资料页主标题也明确采用 2022。两个页面的 HTML 描述仍含 2017，题录身份以可见标题、报告编号、调查期以及引文为准。具体网页修订序列未核。第 56 批已使用 EPA 841-R-22-004 的河流与溪流调查，这次使用另一份湖泊发行及独立资源指标定义。 [EPA 关键发现](https://www.epa.gov/national-aquatic-resource-surveys/national-lakes-assessment-2022-key-findings) · [EPA 资料目录](https://www.epa.gov/national-aquatic-resource-surveys/reports-and-data-national-lakes-assessment-2022)

## 候选覆盖及待核边界

在固定的 646 个 M1 节点名称及别名里，四个中英检索词 `淡水生态`、`湖泊生态`、`freshwater ecology`、`lake ecology` 均无匹配。两条群落路径都已有 3103 的家族参见，M1 权威映射记录尚无 310304 端点。现有 A/E 群落对照在 `crosswalk.json#/mappings/89` 标为历史条件承接；本次共同适用范围仅覆盖所核群落状况。候选上可用跨路径淡水主题入口提高可发现性。完整淡水生态还可能包括群落以外的对象，无法用单份湖泊群落报告确认主题入口的所有落点或决定新增专门节点。

本次复验六条父子关系。群落状况、已证环境响应与农业水资源结果分别看主要交付对象。混合报告先定位需要编目的具体发行及输出范围。现有材料不足以确认两轨全部自然生态、资源统计学科的完整性和所有同级划分的一致性。

## 执行与复跑

- `source_receipts.json` 保存五个 HTTPS 请求的实际 200 状态、有效 URL、北京时间、响应字节数、SHA-256 及必要的提取锚点。ANZSRC 响应摘要与中心证据 `ANZSRC-FOR-XLSX` 完全相同。源页与工作簿原文件由发布方提供，本目录只保存证据回执。
- `review.json` 登记两条有证据的对象边界和 11 个合成反例或正例，包括物理生境、含环境流量要求的用水指标、同报异主题、农业用水情境和无法确定发行。
- `verification.json` 为实际执行的确定性输出。离线核对只能重放固定仓库和记录过的源锚点。在线复审时可再次获取官方响应比较摘要；页面内容若更新，保留原回执另做对照。
- `capture_scope.py` 定点读取官方工作簿、公开报告网页和指标定义页。依赖 `openpyxl` 与 `pdftotext`，未请求数据文件或执行科学计算。

在仓库根目录运行以下离线命令。实际复跑退出码为 0，输出与已保存回执逐字节一致。

```bash
scope_dir=11_validation/audit_reports/discipline_observation_axes_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

在线复查可将 `python -B "$scope_dir/capture_scope.py"` 的结果保存到临时文件，逐项比较历史摘要和锚点。
