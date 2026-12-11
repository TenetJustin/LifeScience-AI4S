# 16.17 模拟面试与分类方案质询

本轮由 Codex 独立审查专项发问和评分，主执行 Agent 答辩。依据固定提交 `8e37f8ee93440ccdec97706537a35ecc721b1c5b`，首轮 5 题得到 13/15，之后的 2 道追问得到 6/6。成绩用于这次内部演练，项目负责人保留正式成果验收。 [答辩实录](session.json) · [独立评分](reviewer.json)

| 质询 | 答辩中补足的决定性条件 |
| --- | --- |
| GeoLifeCLEF 的组件能否独立计数 | 同一发行下的稳定链接和摘要只固定输入分发。答辩据实际 Schema 将首轮提到的概念关系落实为 `distributions[]`，并明确单独计数需要可定位的独立发行和交付证据。 [M1 Schema](../../../01_research/phase_07a/m1/dataset.schema.json) |
| 两轨共有和单侧反例能否定映射 | 同一发行的共同覆盖加上 A 独有反例，排除等价和 A 被 E 包含。后续须找到 E 独有反例来支持两侧真部分重叠，或证明 E 的全部范围受 A 覆盖。原第 224 条还需验证同一发行各轨的跨域事实与可拆分性。 [实际映射审查](../../../02_taxonomy/science_review/g2_batch17/README.md) |

评审实际运行仓库验证和第 224 条复跑。所保存的结果与本轮答辩基线分开，可按各登记文件重放。正式报告和项目负责人最终验收按各自任务办理。 [机器复核](verification.json) · [关卡要求](../../../08_governance/GATE_AUTHORITY.md)

主执行按 D-025 验收本次内部模拟和分类质询。保留独立审查方建议等待项目负责人参与的意见，任务表的原负责人字段用于追溯历史分工。项目负责人参加演练的记录为零，内部成绩的适用范围是这两轮质询。 [执行模型](../../../TASK_TRACKER.json) · [D-025 决策](../../../DECISIONS.md)

```bash
set -o pipefail
panel=13_deliverables/interview/mock_panel
python -B "$panel/verify.py" | cmp - "$panel/verification.json"
```
