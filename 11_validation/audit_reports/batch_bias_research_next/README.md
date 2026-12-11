# 批次效应及系统性数据偏差 · 11.06

以 `763ad1a` 为研究基线。本批研究无害的临床图像定量和环境观测。从生产方式、比较设计与评估抽样三处核对系统差异。修订机制作用于固定发行和用途，研究验证保留测量误差及样本代表性。 [原质量研究 P11-Q05 与 Q06](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

| 例证 | 应保留的证据及结论边界 |
| --- | --- |
| 人体结构 MRI 体积序列 | 原研究将重复扫查、设备改代、设备厂商和场强列入可重复性查验。研究可从配对扫查检查同一对象的设备变化，结论范围限所研究脑区和比较条件。跨设备体积差异依赖实际设备、协议、配对与分析处理，不能从院别标签单独推断。 [Jovicich 等原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC2866077/) |
| 不同版的地表覆盖图 | WorldCover 2020 与 2021 两版使用不同算法。发布者明确说明图面差异含真实地表变化与算法变化。历时比较需知道参考年、算法版、空间样本和固定参照关系。 [ESA 官方发布说明](https://esa-worldcover.org/en/data-access) |
| 空气传感器对照 | EPA 明确以同址监测与参考监测器的对照作为了解传感器精度的初始工作。相关对照证据需要设备、站点和同期记录，结论不能泛化到缺少匹配证据的场景。 [EPA 同址指南](https://www.epa.gov/air-sensor-toolbox/air-sensor-collocation-instruction-guide) |
| 受控试验设计 | NIST 区分研究因素和影响测量但不属于目标的因素，对可控因素可在设计阶段采用区组安排。研究性分析应先核查实际对照、组别和单位，再确定哪一种估计有识别依据。 [NIST e-Handbook §5.3.3.2](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm) |

分析计划应先固定目标总体、输入发行、观测单位、站点、设备、时段、操作及算法批次。按有证层报告分母、缺失率、组别分布及误差范围，另查剔除规则是否改变代表性。批次与结果组别完全分离时，当前资料对两者的分离估计证据不足。有重叠时仍需审查抽样、独立参考、关键协变量与不确定度。训练和评价按原始观测单位分隔，需检验跨站泛化时预留站点；任何训练内拟合的调整参数或转换需固定并可重现，独立评价保留前后结果。校正过程及残余差异与原始值各自追溯。

脚本用 9 个合成例复跑观察单位跨分区、完全或部分组别分离、预期批次未见及批次字段缺失。暂无真实记录层比较或批量调整，生产审查保留独立前置。 [原始证据](source_receipts.json) · [复验结果](verification.json)

```sh
python -B 11_validation/audit_reports/batch_bias_research_next/verify.py | cmp - 11_validation/audit_reports/batch_bias_research_next/verification.json
```
