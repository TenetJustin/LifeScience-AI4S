# ANZSRC 300307 与动物生产地表水环境

固定基线 `189c36aead0c1144cc37990d8d80852997cb765a`。ABS 原工作簿中，ANZSRC 2020 版 Table 3 的 C43/D43 确认为 `300307 Environmental studies in animal production`，上属 `3003 Animal production`。2025 年 10 月 24 日是所取工作簿标示的发布日。末级条目提供题名，未给独立定义或 A/E 对应关系。 [ABS 原工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [前轮覆盖预核](../../../11_validation/audit_reports/discipline_coverage_boundary_next/README.md)

| 原始出版物 | 可核实的主科学结果与适用范围 |
| --- | --- |
| *River water quality changes in New Zealand over 26 years: response to land use intensity*，2017 年 2 月 23 日 | 研究把畜密度纳入土地利用强度分析，摘要所报水体可见清晰度与集约牧草面积呈逆向统计关联。后者是土地覆盖关联，无法据此分离牲畜本身的效应。 [出版者摘要](https://hess.copernicus.org/articles/21/1149/2017/hess-21-1149-2017.html) |
| *Nonlinear Changes in Land Cover and Sediment Runoff in a New Zealand Catchment Dominated by Plantation Forestry and Livestock Grazing*，2016 年 10 月 4 日 | 在以人工林与放牧为主的混合流域，研究现场观测的悬浮沉积物、浑浊度与可见清晰度，并分析土地表面扰动与水质变化。混合土地使用不能隔离放牧、林业或其他条件的贡献。核验对象是论文摘要所载实际结果，未核独立数据集或供复算的记录。 [出版者摘要](https://www.mdpi.com/2073-4441/8/10/436) · [出版登记](https://api.crossref.org/works/10.3390/w8100436) |

两项结果支持在 A08.04.02 和 E04.05.01.02 的候选收录范围中补入一项条件。受体环境观测或观测派生结果须与明确的生产类型或生产关联变量共同分析，分别记录观测状态、统计关联和因果证据。候选定义可覆盖这种有明确动物生产分析问题的地表水结果。三处祖先字段在同一预览中联动，保留既有排除项。此案不新设叶节点，也不把范围扩展视为土壤、空气或整个 ANZSRC 科目的科学验收。 [候选旧值与拟议值](review.json)

畜牧取用水估算显示资源需求，沿 A08.04.03 或 E04.05.02 依主交付另审。动物繁殖、生长、生产性能或福利作为主要结果时，核对 A08.05.03 与 E04.03.01.02。自然生态观测仅有周边农业背景时，核对 A06.04.02 与 E02.03.01.02。混合区域背景、未经证实的归因和已有资源统计均不能支撑环境结果的跨轨归类。 [既有 USGS 资源用水对照](https://www.usgs.gov/water-science-school/science/livestock-water-use)

四项实取原证与七个合成案例均通过复跑。备用出版页 403、登记请求 429 和空体 202 已记录。提案含 12 个字段的旧值和候选值，未应用。ANZSRC 仅作相关主题参见，无正式映射或节点关闭，G2 保持开放。 [原证回执](source_receipts.json) · [复验结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch55/verify.py | cmp - 02_taxonomy/science_review/g2_batch55/verification.json
```
