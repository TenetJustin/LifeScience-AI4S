# 并行复跑实际计时与依赖修复

固定提交 ba6d353547d67dd23fc73e53667c8ff580265b0b。用同一工作区、同一组 8 个已保存的离线验证任务，对比 1 个和 4 个执行工作线程。两组各预热一次，然后交替先后顺序执行 12 对。逐条要求退出成功、输出与既有回执字节一致，预热不计入统计。 [原始计时](timing_record.json) · [汇总复跑](verification.json)

| 实测指标 | 1 个工作线程 | 4 个工作线程 |
| --- | ---: | ---: |
| 一组任务的墙钟时间中位数 | 4.207 秒 | 3.563 秒 |
| 一组任务的墙钟时间范围 | 4.027–4.325 秒 | 3.453–3.839 秒 |
| 子进程 CPU 时间中位数 | 3.346 秒 | 3.546 秒 |

12 对中均为四线程较短，各对墙钟时间降幅的中位数为 **14.20%**。192 次正式计时内的单项输出全部与原回执一致。结果只适用于该环境与这组离线复验。并行配置的子进程 CPU 时间也有增加，正常项目活动可能竞争机器资源。没有同口径人工工时或科学验收周期的对照，15.10 继续部分完成。 [此前的质量和人工用时证据](../impact_and_summary/15.10_impact.md)

## 两处历史回放修复

首次预热重现了 14.18 的报错。另行排查发现 14.19 也将整个审计目录视作既有依赖，后来加入的新报告会让这两项回放退出。两份脚本改为核对实际读入和执行的历史目录，从 Git 固定引用获取的原始证据沿用旧版。保留输出回执，复验结果逐字节一致。 [训练数据筛选](../../../11_validation/audit_reports/training_selection_preflight_next/verify.py) · [知识关联](../../../11_validation/audit_reports/knowledge_linkage_preflight_next/verify.py)

在临时 Git 副本重现旧失败，验证无关新审查可以加入，同时确认共享目录夹具、仅训练依赖及仅知识关联依赖分别触发适用检查。两项修复及需要原取证缓存的权威来源回放均未纳入最终计时面板。14.21 增补回归证据，科学验收继续开放。 [输入保护回归](replay_guard_regression.json)

在仓库根目录执行以下命令复核保存结果。带 --measure 的运行产生新计时，数值随执行环境变化。

    set -o pipefail
    path=12_logs/process_review/parallel_replay_measurement
    python -B "$path/verify.py" | cmp - "$path/verification.json"
    python -B "$path/check_replay_inputs.py" | cmp - "$path/replay_guard_regression.json"
    python -B "$path/verify.py" --measure

依赖 Git、Python 3、Node 及验证脚本原有依赖。运行计时不访问在线数据源或研究载荷。保护回归在本地仅使用临时克隆。
