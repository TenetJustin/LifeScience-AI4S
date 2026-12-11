# 湿地范围与生态状况的分类边界

固定基线 `0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52`。2026-12-11（北京时间）独立复核 14.01 与 14.05。两项维持部分完成，G2 开放。

## 实际出版范围

| 官方出版物 | 定点结果及范围 |
| --- | --- |
| 美国鱼类与野生动物管理局《Status and Trends of Wetlands in the Conterminous United States 2009 to 2019》，2024-03-22 发表 | 发布说明明确提供湿地面积和类型在 2009年至 2019 年间的变化。报告题录支持湿地范围与类型清查。只有已定位的景观格局、空间配置或相关生态结果才进入景观生态主归审查。未核底层清查、配置图层或逐地位置。发布页标 `Public Domain` 的对象为该媒体记录，本批没有核验各关联附件权利。 [出版者固定题录](https://www.fws.gov/media/status-and-trends-wetlands-conterminous-united-states-2009-2019) |
| 美国 EPA 2016 National Wetland Condition Assessment | 2016 周期关键结果以植被综合指标为依据，报告各状况评级所对应的湿地面积。物理状况另有其评价对象。这里的面积用于汇总生态状况，出版说明支持独立的生物状况交付。实际群落组成、生物与环境变化的关联和管理成效都需要对应的独立结果。2016 是调查周期，三个页面的维护日期各自保存，报告首次发布日期及独立数据文件身份仍待核。 [EPA 结果页](https://www.epa.gov/national-aquatic-resource-surveys/national-wetland-condition-assessment-2016-results) · [关键结果](https://www.epa.gov/national-aquatic-resource-surveys/national-wetlands-condition-assessment-2016-key-findings) · [出版目录](https://www.epa.gov/national-aquatic-resource-surveys/reports-and-data-national-wetland-condition-assessment-2016) |
| 澳大利亚统计局、新西兰统计局 ANZSRC 2020 FoR，2025-10-24 更新 | Table 3 的 410206 为 Landscape ecology，隶属 4102 Ecological applications。Table 4 第 128 行提供父级的应用范围。该科目名为景观生态提供权威参见，范围不足以证明外部名与内部节点等价。回执摘要与中心证据 `ANZSRC-FOR-XLSX` 一致，M1 权威映射暂无 410206 精确端点。 [官方工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) |

本次使用新核验的 2016 周期与定点湿地清查，继承第 26、47 批既有 2021 湿地状态和恢复效应提醒。此次独立判据是**面积作为直接清查结果，或作为状况评级的汇总权重**。相同面积单位、共同年份或共同发布系列均不足以合并结果。

## 候选边界

- A06.04.04 与 E02.03.01.04 纳入景观或空间配置对应的生态结构或变化。只确证区域汇总面积与类别变化时可供主题发现，保留具体范围或关联结果的待证项。
- 同级 A06.04.02 与 E02.03.01.02 要求生境变化与生物响应、反馈或互作的证据。报告分章列出物理与生物状况只支持两个各自的观察对象。
- A06.03.02 与 E02.02.01.02 要核实际群落结构或组成这一交付。综合评价分值可以作为生物状况证据，能否从同一发布定位独立群落组成结果仍需复核。
- 第 98 条景观生态对照维持历史条件承接。两份出版边界未覆盖整个学科和全部同胞节点。下一步可用已定位的实际景观配置或独立群落结果补足正例，仍须先核发行和对象。

## 证据与复跑

`source_receipts.json` 记录五次 HTTPS 200 与一次真实 404。备选 FWS 故事路径无效，采用正式报告发布页；保留访问日期、实际状态、响应摘要和定位。未获取数据载荷、精确位置、个体记录或操作方法。

`review.json` 保存两个实际出版物、候选路径和 10 个合成判例。`verify.py` 使用固定 Git 版本离线复核六条候选路径、两个同级比较、原表索引及判例。相同面积单位下的不同判定与同一状态估计量换成不同表示后的稳定判定，均被明确测试。实际执行回执 `verification.json` 字节比对退出码为 0。

```bash
scope_dir=11_validation/audit_reports/discipline_extent_condition_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

在线核证可将 `python -B "$scope_dir/capture_scope.py"` 的输出留在临时文件，复核来源和摘要。脚本只请求登记机关的出版网页与分类工作簿，依赖 `openpyxl`。在线网页的维护变动可以改变摘要，因此保留历史回执。
