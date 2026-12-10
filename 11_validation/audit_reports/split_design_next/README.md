# 不同数据类型的训练、验证和测试划分原则 · 12.10

以 `2bbf0e9` 为基线，继承 12.09 已核风险及 Phase 12 的组、时间和来源计划。按用途定义独立性验证，适用真实切分需固定数据版、权限、科学阈值及可用分层。 [Phase 12 研究](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md) · [泄漏研究](../ai_leakage_research_next/README.md)

| 场景 | 独立单位和验收原则 |
| --- | --- |
| 临床或纵向同机构资料 | 同一真实个体、重复访视、关联资产和派生观察通过可信键成组。验证和测试不得与训练共享应隔离的原始观测或个体。多次检查算独立单位须另有任务证据。 [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) |
| 跨医院或跨摄像站泛化 | 保留独立医院或站区，兼顾同个体和同源观测隔离，公开报告域的实际覆盖。历史或新站点推断须分开写。 [WILDS §4.1](https://proceedings.mlr.press/v139/koh21a.html) |
| 自然时序、生态空间或两者结合 | 依据预测时点、数据可用时点和实际窗口结构划分。按实验设计登记可以解释的空间块和时间间隔。只有未来与未见空间双重条件都满足时，才有资格检验两者联合泛化。 [生态结构化交叉验证原摘要](https://api.crossref.org/works/10.1111/ecog.02881) · [TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) |
| 文献来源家族和派生片段 | 同一已证来源、版本族、翻译和派生片段按用途成组。保留跨版本关系及可溯源的观测标识，来源未明时暂停。类别比例可用分组分层辅助，分组隔离和固定观察阈值优先。 [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) |

训练集用于拟合，验证集用于选择配置，测试集按既定问题独立留出。先确定估计对象、合格来源及单位等级，再冻结数据发行、分区清单、组数、观测数、任务最小覆盖和训练转换规则。分层不够或组身份无法复核时保留待证，真实比例和间隔按科学问题与实际记录设计。合成剖面中的三单位时间间隔用于验证分支。

13 个合成场景验证同一受试者、同站点、同源文件、同文献家族、重叠窗口、空分区与重复 ID 等情况。每份记录保存分区分母和失败标记。证据限于方法研究和合成复跑，实际切分、模型运行和科学准入各有前置条件。 [机器可读剖面](split_profiles.json) · [官方原证](source_receipts.json) · [合成复验](verification.json)

```sh
python -B 11_validation/audit_reports/split_design_next/verify.py | cmp - 11_validation/audit_reports/split_design_next/verification.json
```
