# 两项直接观测候选的独立科学送审材料

按固定提交 `f9b63038907b83980ac9e41fffe893c5195e274a` 建立两项独立提交记录。每项保留原 DREQ、建议审查的观测键、可追溯发行、对照证据、纳排条件和未决要求。材料用于核定送审范围，科学裁定与 G2 签核另行登记。 [机器送审材料](docket.json) · [复跑回执](verification.json)

| 送审候选 | 可审范围及独立实证 | 须另审的范围 |
| --- | --- | --- |
| DREQ-0190 繁殖物候状态 | 已定义个体或斑块在观察日期对明确阶段记录的状态。NEON 固定发行 `10.48443/p75s-7p48` 说明自然原位繁殖状态，独立发布 `10.5281/zenodo.13892251` 说明多年自然开花与结实的重复观察。两份说明各自保留证据角色。 [原核验](../../../02_taxonomy/science_review/g2_batch63/README.md) | 精确起点、峰期和结束，阶段间变动区间，斑块覆盖率，发行专用值域以及实际缺报语义。 |
| DREQ-0234 事件内物种计数 | 已完成的调查事件中某分类单元可回查的直接观察和计数。NEON 固定发行 `10.48443/3nka-yg96` 和 INBO 1.7 `10.15468/wwrgcd` 的说明分别支持计数和事件单位的窄范围。 [实证复核](../../../02_taxonomy/science_review/g2_batch59/README.md) · [状态边界](../../../02_taxonomy/science_review/g2_batch62/README.md) | 未检出及其分母同实际计数分列。已发布且可单独定位的蝶类矩阵组件 `10.5061/dryad.nc95n/1` 尚无可核行键及跨事件可比规则。 [矩阵原证](../../../02_taxonomy/science_review/g2_batch60/README.md) |

独立审查时，对 DREQ-0190 明确区分有记录的阴性、观察者不确定、未观察与空缺，要求核查实际发行的字段字典。对 DREQ-0234 确认事件完成、计数粒度、重复和修订。只见共地点、共日期或出现名录时，保留共同观察事件未证的状态。两项分别保留第 52、90 条候选路径及现有科学限定。 [双轨关系登记](../../../02_taxonomy/science_review/mapping_proposals.jsonl)

本轮的反例固定了两个容易混淆的交付物。首花指数可用实地观测作验证，其格网输出仍需按模型估计解释。作物进展报告的当周比例代表统计总体，发布日期无法确定任意个体的观察日。NEON 的两个物候发行版本有各自的 DOI，公开指南的发布日期只能定位文档历史。 [物候反证](../../../02_taxonomy/science_review/g2_batch64/README.md) · [版本和指南定位](../g2_asset_identity_batch60/README.md)

## 复跑

脚本复核固定记录和候选映射，12 项合成场景检验无发行、缺观测键、未知状态、首次观察与推导时间、显式未检出和跨范围记录。所有外部证据均沿已固定的出版及元数据回执回查。本轮没有读取科学观测行或批准正式类型。 [核验脚本](verify.py)

```sh
set -o pipefail
audit=11_validation/audit_reports/g2_observation_review_docket_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
```
