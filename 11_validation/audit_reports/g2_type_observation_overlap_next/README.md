# 05.13 观测单位与数据类型重叠复核

以固定 Git 提交 `f9e5a9112345180d4f1115c71a9680a7bbe7130b` 复核 5 组近邻候选，共 9 个 DREQ。对照已登记的实际观测、范围和交付角色，保留 2 组部分重叠、3 组相关候选。正式合并为零。 [逐对裁定](overlap_review.json) · [本轮回执](verification.json) · [前一轮重叠复核](../g2_type_overlap_next/README.md)

| 比较范围 | 判定条件 |
| --- | --- |
| 0101 / 0148 | 单细胞内光学特征坐标与同眼同区域的细胞群—组织层关系各有观测单位。区域关联不足以还原细胞内部坐标。 [单细胞观察](../../../01_research/phase_05/specialist_batch49/README.md) · [跨尺度限定](../../../01_research/phase_05/specialist_batch51/README.md) |
| 0110 / 0148 | 形态侧可有共同描述。形态与独立功能配对要求可核的功能观察，厚度与细胞群密度的对照则记录区域间关系。当前证据支持局部共同范围，实际样本链接仍要分别验证。 [形态和功能](../../../01_research/phase_05/specialist_batch47/README.md) · [区域关系](../../../01_research/phase_05/specialist_batch51/README.md) |
| 0125 / 0130 | 古生物观察和署明出处的解释可有局部共同范围。0130 保留待证，须额外查明实际对象、参考时钟和谱系观察的适用性。 [古生物推断边界](../../../01_research/phase_05/specialist_batch52/README.md) |
| 0131 / 0133 | 成熟状态观察与正常早期发育的参考时序采用不同对象及分母。按各自来源保留发生阶段，具体个体的连续记录仍需证据。 [成熟阶段](../../../01_research/phase_05/specialist_batch45/README.md) · [早期形态](../../../01_research/phase_05/specialist_batch53/README.md) |
| 0408 / 0409 | 图级识别标签与田块级发生和产量对照按不同对象登记。增加组件关联需要可核的共同田块、调查窗和观察对应。 [图像与标签](../../../01_research/phase_05/specialist_batch46/README.md) · [田块证据](../../../01_research/phase_05/specialist_batch48/README.md) |

复跑核对 29 次原证定位及八批独立范围记录的摘要。五项合成对照分别检查同名、观测单位不明、交付角色不同、科学准入不足及全部条件同时满足的假设组合。正式决策依项目原验收条件，05.13 与 05.15 的全域复核仍开放。 [G2 关卡要求](../governance/g2_readiness_next/README.md)

```bash
set -o pipefail
review=11_validation/audit_reports/g2_type_observation_overlap_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
```
