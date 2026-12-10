# 模型任务的数据泄漏与污染研究 · 12.09

以 `1d87e1c` 为基线独立校核 Phase 12 方案中的污染风险。范围为已公开研究、文档及合成检查；真实划分、资产加工及模型评价仍需适用的研究基线和授权。 [继承的 Phase 12 交接](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

| 风险及适用任务 | 核验及应留证据 |
| --- | --- |
| 重复、源身份交叉和站点关联 | 按目标用途确定病人、站点、批次、时间窗或其他观测分组单位，预先固定划分规则。根据源记录及派生祖先定位跨集合重复、近重复和待解析的记录。站点外泛化须验证站点持出，单位交叉还要检查同病人、同切片或已知复制关系。WILDS 的 Camelyon17 病理影像任务以医院为分布轴。 [WILDS 原始论文](https://proceedings.mlr.press/v139/koh21a.html) |
| 时间泄漏与目标泄漏 | 使用真实获得时间、预测切点和标签可用时间验证输入。滞后、插补、编码和参考变量的训练态证据可回查。只有事后取得的字段不能用作当时输入。 [Kapoor 和 Narayanan 作者摘要](https://arxiv.org/abs/2207.07048) |
| 转换拟合或评测污染 | 对需学习参数的转换，训练划分先固定。验证、测试和其他站点的真实值不得参与同一次训练转换拟合。保留分割、拟合来源、评测保留策略和字段谱系。持续用测试结果挑选算法时需要独立重评。 [scikit-learn 官方方法文档](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) |
| 上游模型或语料曝光 | 逐版本登记训练、微调和评测数据集的来源，有权限时检查精确、近重复及派生来源。没有上游清单时保留覆盖不足，新增独立封存的评测与实际可验的污染检查分别报告。 [NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) |

风险输出带登记范围、依据与影响对象。确认重叠后隔离受影响结果并记录版本，重新评测依预先指定的独立资料、用途及证据。当前脚本只对合成记录中的时间、观测组、等值摘要、拟合来源、评测复用及上游来源覆盖作检查。12 项合成例通过，包含未确认近重复、缺观测来源、空划分和上游清单未知。通过只表明该固定用例在已检查范围内无标记。 [原证](source_receipts.json) · [合成复验](verification.json)

```sh
python -B 11_validation/audit_reports/ai_leakage_research_next/verify.py | cmp - 11_validation/audit_reports/ai_leakage_research_next/verification.json
```
