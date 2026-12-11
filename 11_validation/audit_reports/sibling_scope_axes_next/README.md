# 14.05 食品组成与品质同级划分抽查

固定基线为 `6e311a712dc98ae163c56b5e1f15ceda26a44e16`，候选版本为 `m1-draft.1`。抽查 A14.01 和 E04.06.01 的各三条直接子边。各轨同级节点采用一致的结构标签，待审问题在于其科学划分的实际外延。建议分别沿各轨采用同一判断依据，也就是**发行或已定位组件的主要科学交付**。观察单位负责核对交付及范围，同一食品可以同时有成分、品质和标签材料。一个角色可支持不止一种观察单位，两个角色也可能使用相同量纲。[节点基线](../../../02_taxonomy/m1/candidate_nodes.json) · [判据、候选边界和证据定位](scope_axes.json)

## 已复核的边界

- 两轨的 **.01 成分及营养组成**均能由 SR Legacy 2018-04 的官方发行说明支持到局部范围。其食品条目、营养素组合和可食部质量基准与营养摄入统计的参与者日或总体估计单位不同。CDC 指定文档明示第一天参与者总营养摄入，USDA 汇总目录明示从食品和饮料得到的调查专题。因此，哪怕两边名称都写「营养」或分享物理量纲，也要按实际结果与单位分别判断。[SR Legacy 说明](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR-Legacy/SR-Legacy_Doc.pdf) · [CDC P_DR1TOT 文档](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/P_DR1TOT.htm) · [USDA WWEIA 汇总目录](https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/food-surveys-research-group/docs/wweia-data-tables/)
- **.02 理化与感官性质**的「理化」措辞可被解释为涵盖化学成分，造成与 .01 的候选范围交叉。影子验证把食品的整体性质与对食品本身的感官特征放在品质范围，用食品样品属性与食品感官评价两种不同单位演示。实证中的 USDA 苹果等级标准只支持商品类别质级的参考角色。尝试的 ISO 页面返回 403，本轮没有取得感官标准正文或实际品质数据发行，不能据此确认科学覆盖。[USDA 苹果质级](https://www.ams.usda.gov/grades-standards/apple-grades-standards) · [访问回执](official_source_receipts.json)
- **.03 营养属性**文字也可能解释为 .01 已公开支持的食品含量。FDA 声明指南将含量措辞与功能性措辞分开，营养标签还另有每份及参考值表达。两者支持区分声明和研究结果。需要另找能直接规定 .03 独立主要结果、观察层级和排除标准的固定科学发行，当前保留该同级边界待审。[FDA 声明指南最终地址](https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/label-claims-conventional-foods-and-dietary-supplements) · [FDA 份量及营养标签说明](https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label)

比较在同一轨父组内进行。明确附带的标签、标准或其他参考材料保持来源关系。在同一发行中并列食品成分与食品感官结果，或并列食品观察与人群调查，且独立组件未证时，标记竞争。实际输出单位与声明角色冲突时保存冲突，现行树和映射均保留。[影子案例](scope_axes.json)

## 实际验证与剩余工作

新获取 3 份官方元数据及 1 份访问受阻回执，FDA 请求的起始地址与同一机构的最终地址均保留。回放核对 6 条子边和 6 个公开案例，并执行 17 个影子案例及输出顺序不变性检查。公开案例支持 1 个组成发行、3 种参考用途和 2 种调查材料，尚无经本轮核对的实际品质观察发行。这里只读公共正文文档及历史回执，没有下载任何数据文件。14.05 继续部分完成，G2 继续开放。[公开回执](official_source_receipts.json) · [获取脚本](capture_scope_sources.py) · [实际复验](verification.json)

从仓库根目录进行离线复验。

```bash
set -o pipefail
python -B 11_validation/audit_reports/sibling_scope_axes_next/verify.py \
  | cmp - 11_validation/audit_reports/sibling_scope_axes_next/verification.json
```
