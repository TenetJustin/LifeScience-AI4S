# 测量值、计算结果和 AI 预测的证据差异 · 11.05

以 `8a3453d` 为基线检验质量研究 P11-Q05 中的来源与参照区分。本批使用计量规范和环境变量案例，适用对象包含生态与农业数据研究中的气象协变量。未读取资产数据、重新训练或声称评估模型性能。 [原质量研究](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

| 产出 | 证据要求及代表边界 |
| --- | --- |
| 测量值 | 记录被测量、单位、何时何处和观测事件、测量程序、不确定度及适用的校准或参考。计量测量可包含按测量模型执行的计算；判据是结果指向的测量过程及其可追溯性。 [JCGM VIM §2.6、§2.9、§2.41](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf) |
| 测量汇总 | 保存来源测量及聚合窗、质量和方法标记。GHCN-Daily 的 TMAX/TMIN 测量标记 H 表示对小时记录取极值，日统计与独立小时读数分别定位。质量标记空白只表示未触发列出的质检失败。逐值来源和独立检验仍需另证。 [NOAA GHCN-Daily 3.35 文档](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) |
| 计算估计 | 记录算法、输入发行、目标定义、空间时间支持及限度。ERA5 将观测和先前模式预报通过同化生成网格再分析。文档描述集合不确定度及适用方式；网格再分析产品可作约定对照，直接测量另需来源。 [Copernicus ERA5 产品](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) |
| AI 预测 | 记录模型版本、所用输入发行、预测目标、时间窗和适用限制。GraphCast 作者报告开发期 1979–2017、2018 起留出评估，并以 ERA5 为 GraphCast 对照，以 HRES-fc0 为 HRES 对照。该实验设计提供时间拆分与特定参考下的比较证据，不能转述为与独立观测一致。 [作者预印本 v2](https://arxiv.org/abs/2212.12794v2) · [正式发表 DOI 登记](https://api.crossref.org/works/10.1126/science.adi2336) |

用于独立测量参考时，验证匹配对象、时空、方法、参考信号，并明确与来源数据、训练、推断及评测目标的关联。参考材料更名、附件独立发布或试验跨年，均需进一步查证目标来源、重叠与独立程度。对已明确的参考产品仅报告该科学问题和协议范围内的比较。

4 条证据类别规则和 12 项合成例覆盖来源缺失、汇总粒度、同源目标复用、独立观测与再分析作为参考。获取统计附实际访问限制和公开替代文档。未下载测量文件或训练数据，正式资产和类型准入为 0。 [来源回执](source_receipts.json) · [复验结果](verification.json)

```sh
python -B 11_validation/audit_reports/measurement_evidence_next/verify.py | cmp - 11_validation/audit_reports/measurement_evidence_next/verification.json
```
