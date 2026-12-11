# 生命科学数据质量评价方法 · 11.01

以 `1d87e1c` 为基线，对照质量模型、指标表达、科学观测的完整性与有效性、仓储质量及科研用途。继承 P11-Q01–Q08 作为项目约束，并把可追溯质量事实的计算口径单列。 [原质量研究](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

| 方法 | 项目采用的口径 |
| --- | --- |
| 维度和指标模型 | ISO/IEC 25012:2008 官方摘要与 GB/T 36344—2018 官方登记提供可引用的质量模型和标准身份。W3C DQV 分别描述维度、指标、测量与来源。每次测量记录固定名称和版本、对象、观测单位、分母、证据及判定。两份标准目录未以全文转引。 [ISO](https://www.iso.org/standard/35736.html) · [国标登记](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=D12140EDFD3967960F51BD1A05645FE7) · [DQV](https://www.w3.org/TR/2016/NOTE-vocab-dqv-20161215/) |
| 规则与完整性检查 | 结构、范围、缺失、重复、文件一致性用全量机器核验或先写明样本覆盖。保存并区分未检查、确认失败、有依据的不适用和确认符合。无强制项证据时按待核登记。 [缺失和重复检测](../record_quality_design_next/README.md) · [文件完整性](../file_integrity_design_next/README.md) |
| 科学有效性及代表性 | 对照测量方法、参照与分层抽样，使用参考对象及结论适用范围。结果含样本与目标总体差异、测量误差或置信范围。CDC 历史评估指南的数据质量部分分别核查临床公共卫生记录的完整性和有效性，记录适用范围。 [CDC D.2.c](https://www.cdc.gov/mmwr/preview/mmwrhtml/rr5013a1.htm) · [实测与计算证据](../measurement_evidence_next/README.md) |
| 来源可追溯和可复验 | 以证据复核、仓储运行流程和具体对象的质量分别登记。CoreTrustSeal R07 关注来源真实性，R14 关注存储与完整性。FAIR 的可访问及来源声明用于治理，个人、合同、使用许可和数据适用性各有判断。 [CoreTrustSeal](https://doi.org/10.5281/zenodo.17660463) · [FAIR](https://www.gofair.foundation/fair-principles) |

## 分母与应用

先登记评查的资产、发行、成分、科学用途、计量单位、限定样本及原始总体；再登记判定字段、样本或文件。确认覆盖率是有已知结论的适用项比例，确认通过率的分子仅含确认通过。未检查和无证保持分母且明确标记，只有有证据与理由的不适用才可排除。分母为零时输出不可评估，不能为已知子集的 100% 报完整通过。预注册必要条件及各分层阈值，报告筛除前后的适用范围。各方法的阈值和真实证据进入专业剖面独立复核。

六项官方回执中两项为标准登记或公开摘要。12 项合成复验覆盖遗漏、无证通过、不适用、全零分母、重复和越界记录。结论适用于固定样本和指定质量主张。 [取证](source_receipts.json) · [复验](verification.json)

```sh
python -B 11_validation/audit_reports/quality_methods_research_next/verify.py | cmp - 11_validation/audit_reports/quality_methods_research_next/verification.json
```
