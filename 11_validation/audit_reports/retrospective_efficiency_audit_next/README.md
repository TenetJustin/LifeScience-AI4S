# 15.10 效率与质量的独立日志复核

固定基线为 `fc99630987634cde8421dadf2c292d9a768bb81d`。原任务要求依据实际日志评估效率与质量。当前日志足以支持两个限定结论，同一组离线验证的并行墙钟时间下降，以及固定合成缺陷的诊断覆盖改善。尚无同条件人工与 AI 辅助任务的计时配对，项目级工时与质量变化留空。[Master Plan](../../../MASTER_PLAN.md) · [复核范围和证据裁决](review.json)

## 已证配对

| 口径 | 从原始回执复算 |
| --- | --- |
| 同工作量墙钟时间 | 同一环境、同一组 8 个离线验证工作负载，12 次串行／四线程配对均为四线程较短。各对的相对降幅中位数 **14.20%**，范围 **9.13%–17.74%**。各对绝对节省墙钟时间中位数 **0.600 秒**，范围 **0.386–0.756 秒**。两种先后顺序各六对，串行先与四线程先的中位降幅分别为 14.20% 与 13.77%。[原始计时](../../../12_logs/process_review/parallel_replay_measurement/timing_record.json) |
| 子进程 CPU 与同质检查 | 四线程在 12 对中有 9 对增加子进程 CPU 时间，成对增幅中位数 **6.69%**，范围 **−3.17%–13.59%**。从测量时固定 Git 对象重算了八个程序及八份期望回执的哈希。192 条正式计时的单项输出均匹配，16 条预热回执单独检查并排除在统计外。该结果来自一种运行环境和一个工作负载面板。顺序分层仅为描述，无法据此估计在其他机器或研究工作中的效果。[原始计时](../../../12_logs/process_review/parallel_replay_measurement/timing_record.json) · [独立复算](verification.json) |
| 定向诊断质量 | 11 个有记录的合成问题分别在内部和发布剖面核对，合计 22 对。相同合成输入的原生模式预期诊断为 **0/22**，启用可选审核并传入明确上下文后为 **22/22**，其中 **16** 项阻断、**6** 项待证。关闭可选审核的原生行为按回执一致。样本由既知缺陷选定，统计范围是这些定向诊断，未得到通用准确率、误报率或科学质量增量。[原缺口](../field_schema_audit_next/verification.json) · [逐次诊断记录](../quantity_semantic_recheck_next/verification.json) |

两条修复探针可用同一问题标识和描述核对变化方向，首轮未登记输入哈希。发布守卫的两个回执报告同一合成夹具，发布诊断从零变为一项阻断，内部仍为零，两份回执也没有成对输入摘要。三项都单独记录为辅助修正证据，保持与 22 对的区分。[首轮探针](../quantity_semantic_recheck_next/initial_observations.json) · [发布守卫前](../../../01_research/phase_07a/m1/field_dictionary_update/profile_recheck.json) · [发布守卫后](../../../01_research/phase_07a/m1/field_dictionary_update/profile_guard_recheck.json)

## 不可合并的观察与缺失字段

初轮 62/64 和终轮 80/80 的场景与预期判法有所改动。11 次合成浏览验证的真实用户会话是 0。Git 日志对象、引用数和自治接续的实际开始只说明过程可查，不能提供工作量或人工时间的分母。[过程对照记录](../../../12_logs/process_review/impact_and_summary/comparisons.json) · [原型验收回执](../dataset_catalog_prototype_next/verification.json) · [实际接续记录](../automation_launch/checkpoint.json)

能比较人工与 AI 辅助投入的记录仍需同一任务、固定输入与输出范围、各模式的活动计时和分段账。等待数据、复审和返工需分别计入。两侧独立验收标准、有效配对分母和无法配对的原因也应可回查。现有记录不足以判断项目级工时、科学验收质量或真实用户成功率，15.10 的整体状态保持部分完成。[缺失字段及适用范围](review.json)

在仓库根目录进行离线复跑。验证仅重算已经记录的数据，没有重新计时。

```bash
set -o pipefail
python -B 11_validation/audit_reports/retrospective_efficiency_audit_next/verify.py \
  | cmp - 11_validation/audit_reports/retrospective_efficiency_audit_next/verification.json
```
