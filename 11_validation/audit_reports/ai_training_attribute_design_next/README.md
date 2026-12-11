# 07.06 · AI 训练适用性属性设计复核

两版数据集 Schema 的 `ai_uses` 结构一致。适用性按具体任务、资产发行、数据角色和目标总体登记。版本化证据、评测独立性、实际运行以及授权通过关联记录分别核实。 [官方来源回执](source_receipts.json) · [Phase 12 数据适用性研究](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

| 属性 | 记录与判定 |
| --- | --- |
| `purpose` 与 `role` | 在训练场景区分特征、目标、语料和参考数据；评测输入、预测结果、标注与独立真值分别核验。同一发行可承担多个角色，每种角色有单独的科学依据。 |
| `qualification` | `proposed` 留在内部。资料已有明示和按限定任务核验过的适用性分别用 `documented_asserted`、`documented_validated`。核验的单位是任务与该发行的搭配。 |
| `context` 及关联信息 | 保存实际可支持的模态、科学对象、标签含义、适用总体、可见时间及限制。引用版本化文件和记录集，保留组键、拆分版本及失配条件。专业类别没有独立分组证明时，登记外部泛化待核。 [Croissant 1.0 的记录和拆分](https://docs.mlcommons.org/croissant/docs/croissant-spec.html#splits) · [scikit-learn 1.9.1 分组原则](https://scikit-learn.org/1.9/modules/cross_validation.html#cross-validation-iterators-for-grouped-data) |
| 证据、分发、权限与运行 | 用 `evidence.target` 定位至用途标量，版本 DOI 与文件分发各自核对。授权要确认目的、主体、分发及生效时间。模型实际使用需要活动和版本绑定。拟合和评测前检查泄漏及训练拟合范围。 [分割证据原则](https://scikit-learn.org/1.9/common_pitfalls.html#data-leakage) · [运行绑定草案](../run_bindings_next/README.md) |

WorldCover v200 的注册记录可验证版本与发布许可。Map 是模型输出，InputQuality 是输入质量信息，独立标注的可用性仍是评测准入条件。因此可以据题录登记训练用途研究候选；外部真值、具体训练条件和执行依据继续各自核验。 [版本 DOI](https://api.datacite.org/dois/10.5281/zenodo.7254221) · [WorldCover 内容角色预检](../../asset_pilot_precheck/README.md)

两版各执行 6 项合成验证，均得到预期诊断。范围包括允许内部提案、阻止候选用途外发、检查证据字段和角色枚举，及在具备合成证据时校验用途元数据。通过校验说明字段可用，实际训练、独立评估、逐用途授权与真实资产适用性仍按后续任务验收。 [测试回执](verification.json)

```bash
python -B 11_validation/audit_reports/ai_training_attribute_design_next/verify.py | cmp - 11_validation/audit_reports/ai_training_attribute_design_next/verification.json
```
