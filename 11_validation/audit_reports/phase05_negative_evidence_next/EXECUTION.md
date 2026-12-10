# 05.09 执行及离线复跑

1. 从固定 Git 提交 f9e5a9112345180d4f1115c71a9680a7bbe7130b 核对任务范围与原侧记录。重放六条已保存的公开原典或正式发布回执，核对实际 URL、HTTP 200、摘要字段及 12 个已保全的定位。过程未联网或重新访问载荷。
2. 复查既有生态报告条件、仅出现记录、食品阈值、调查权重、模型估计与作者代理。把缺访或失败的无源细分保留待证，以合成行验证区分逻辑，合成资料中使用的任意单位和数值仅用于边界测试。
3. 重放 18 个非真实用例，确认原编码及上限保留、适用样本范围、数据状态与派生角色独立，以及无证时清空可用数值。没有正式准入、模型运行或人工个体记录处理。 [结构化登记](evidence.json) · [复跑回执](verification.json)

从仓库根目录运行，需要 Python 3 及固定 Git 提交。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase05_negative_evidence_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~
