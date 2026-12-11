# 两项直接观测候选的未决证据清单

两项候选的独立复核已形成可回查的边界。本清单逐项记录剩余证据、它所适用的固定发行及前轮裁定。三项属于直接观测类型，两项属于 A/E 路径，三项属于扩展范围。扩大范围所需的材料单独跟踪，判断窄候选时只核其实际适用条件。 [机器清单](requirements.json) · [送审材料](../g2_observation_review_docket_next/README.md)

| 候选 | 直接观察需核 | 路径与扩展范围需核 |
| --- | --- | --- |
| DREQ-0190 | 发行专属的观察日期与单位连接，显式阴性、报告不确定、未观察和空项的定义及适用对象。 | 第 52 条实际整株和斑块单位；另行处理推导日期与其他观察粒度。 [物候独立审查](../phenology_dual_track_independent_next/README.md) |
| DREQ-0234 | 同版已执行事件、发生记录键和报告个体数的明文关联。 | 第 90 条所需的共同调查框和群落主交付；同事件加总、未检出分母和跨事件矩阵各有独立范围。 [计数独立复核](../../../02_taxonomy/science_review/g2_batch65/README.md) |

清单记录符合要求的材料如何进入复核。固定发行和可回查的材料定位是送科学复核的条件，科学内容、实际授权及 G2 决定分别记录。另一发行的有效证据可按它自己的身份和范围单独送审。早期鸟类调查发行的值域依据它自身的固定字典核验。矩阵组件的行轴也依所属发布证明。 [发布状态词典复核](../../../02_taxonomy/science_review/g2_batch62/README.md) · [已定位矩阵组件](../../../02_taxonomy/science_review/g2_batch60/README.md)

本轮定向取证给出了两个对照。INBO 冻结版的整版覆盖与发生状态各有明确证据，逐事件的覆盖和完成状态仍缺。Harvard 官网公开字典按结果表区分实际观察日期、比例及缺失和日期型汇总。应用这些定义时仍需按各自发行和所指结果表核查。 [INBO 回执](../../../02_taxonomy/science_review/g2_batch66/README.md) · [Harvard 字段复核](../phenology_observation_value_scope_next/README.md)

## 复跑

脚本用 Git 固定对象核对六项既有输入，并回放 12 项合成材料，覆盖错版、错对象、错层级、一般指南、缺来源定位、缺发行绑定及可递交复核的正例。八项条件仍开放。本轮复验没有读取科学记录行，也没有变更正式准入。 [核验结果](verification.json)

```sh
set -o pipefail
audit=11_validation/audit_reports/g2_observation_open_evidence_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
```
