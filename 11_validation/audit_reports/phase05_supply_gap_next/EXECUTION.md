# 05.17 执行与固定复跑

1. 在固定提交 cfc24599b84f6bec5853e3972e0f240607a267dd 核查任务原文、Phase 05 已有候选与范围复算。定位生态及无敏感医学汇总背景的五项固定用途证据。
2. 离线复跑 18 个源内定位，分别记录发行、原审查范围和缺口。保留非公开声明、实测匿名访问拒绝、缺记录级粒度与历史版本缺口的差异。未扩大查找范围或复取科学载荷。
3. 执行 12 项合成测试，覆盖来源清单未完、只有 403 或 404、已有公开供给但记录作用不符、历史版未定位，以及具独立分母和满足完整条件时的有限成熟度判断。实际案例没有作出成熟度判定。 [结构信息](evidence.json) · [实际回执](verification.json)

从项目根目录运行，需 Python 3 与含固定提交的 Git 对象。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase05_supply_gap_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~
