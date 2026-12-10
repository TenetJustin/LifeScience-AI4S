# 科学时序、仿真与动态系统数据 · 12.06

以 `9de2338` 为基线核对科学时间、观测支持、模型运行、参考证据及阶段转移，已有多模态、分区及溯源要求继续适用。证据使用公开规范、环境与非病原自然史原始文档。 [上游 Phase 12](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md) · [加工溯源接口](../processing_lineage_next/README.md)

| 科学产出 | 数据要求及原证 |
| --- | --- |
| 现场或站点时序 | 保存观测对象、事件窗口、现象相关时刻、结果时刻、量纲和数据可用时点。站点日最高值与同日时点观测具有不同支持。站点日还须保存缺失编码和质量标记。 [SOSA 时间定义](https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/#SOSAphenomenonTime) · [NOAA GHCN-Daily 3.35](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) |
| 预测及历史再分析 | 预测分别固定参考时刻、提前量及有效时刻。统计值另存真实区间与聚合方法。ERA5 数据同化产物可供明确范围的对照，同化组分或再分析格点不能代替指定场地实测。未知参照独立性保持待核。 [CF 1.12](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.12/cf-conventions.html#calendar) · [Copernicus ERA5 产品](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) |
| 仿真及集合 | 固定试验、模型和运行版、初始数据、边界条件或外部驱动及其版本、成员、输出量及日历。无外部驱动的模型保留适用性说明。根据实际科学问题记录训练与试验评测的场景边界，不从同输出名称推定同源。 [PCMDI CMIP6 用户说明](https://pcmdi.llnl.gov/CMIP6/Guide/dataUsers.html) |
| 生态阶段转移 | 记录状态定义及顺序、转移间隔、估计样本定义和来源角色。COMADRE 论文的矩阵汇编说明可支持按状态整理模型证据，实际自然个体或同批时间配对仍依记录验证。 [COMADRE 原发表登记](https://api.crossref.org/works/10.1111/1365-2656.12482) |

比较先验证日历、时间起点、单位、聚合和科学观测支持。不同历法及时间原点的同整数坐标不能直接对齐，需另有真实转换依据。评价保留初始、有效和提供时点，区分实时预测与回溯生成；在拟合和评价前遵守 [时间与观测组划分](../split_design_next/README.md)。18 个合成例覆盖时间原点、预测时钟、观测完成时点、同化来源、模型或估计参照、比较独立性等。未运行仿真、未请求真实科学文件。

05.05 在现有 DREQ 上复核三组宏生态时间语境和一组自然史配对缺口。上下游范围证据和待证状态按原 ID 各自保留，本次不增加覆盖量。 [逐项语境](dreq_context_review.json) · [原证和受阻访问](source_receipts.json) · [复跑](verification.json)

```sh
python -B 11_validation/audit_reports/dynamic_data_research_next/verify.py | cmp - 11_validation/audit_reports/dynamic_data_research_next/verification.json
```
