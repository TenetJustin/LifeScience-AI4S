# 07.07 · 数据质量与可信度属性验收

依据 DQV、PROV-O、FAIR 原始资料复核项目质量属性设计。0.1.0 和 0.2.0-m1 的 `dataset.quality` 共用同一 `assessment` 定义，可保存指标、适用范围、方法、带单位的实测值、定性限制和区间。字段证据按记录与字段路径保存，核验状态和证据基础分别编码。 [来源回执](source_receipts.json)

| 设计问题 | 适用字段及判读 |
| --- | --- |
| 指标针对哪一项科学数据，以及如何测量 | `metric`、`scope`、`method` 均须提供。写明确切资产发行、组成对象、时空或人群口径，以及分子和分母定义。共同 Schema 仍用范围与方法文本保存这些细节，专业规则另行验证。 [W3C DQV 指标和测量对象](https://www.w3.org/TR/2016/NOTE-vocab-dqv-20161215/#dqv:computedOn) |
| 量值与不确定性 | `value` 保留数量和单位。`interval` 分开表达置信区间、可信区间、值域及检测限。定性 `description` 用于记录已知质量限制。没获证的量值保持空缺并注明原因。 [W3C DQV 定量与定性评估](https://www.w3.org/TR/2016/NOTE-vocab-dqv-20161215/#dqv:QualityMeasurement) |
| 可信度来自何处 | 证据指向版本化资产的具体字段，并保留 `state`、`basis`、定位和审查。发布需要可追溯的来源或观察证据。产品质量图层、派生处理记录和独立验证各有依据。 [W3C PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom) · [WorldCover 候选预检](../../asset_pilot_precheck/README.md) |
| 用途与权利 | 可复用权利、质量评估和 AI 用途通过各自字段审查。会影响目标用途的适用性限制在质量范围登记，合规使用另按许可证、权限及访问条件核验。 [FAIR 原论文 A1.2、R1.1–R1.2](https://www.nature.com/articles/sdata201618) |

对两版分别执行六个合成案例，12 项全部通过。定量值和定性限制可共存。缺少方法或范围、区间次序反向、区间类别错误、以及试图发布缺少字段证据的质量记录均得到预期诊断。 [实际复验](verification.json)

本项验收的是共同属性设计。实际资产质量阈值、各专业指标覆盖和真实试点继续由 Phase 08、11、14 按各自标准验证。

```bash
python -B 11_validation/audit_reports/quality_attribute_design_next/verify.py | cmp - 11_validation/audit_reports/quality_attribute_design_next/verification.json
```
