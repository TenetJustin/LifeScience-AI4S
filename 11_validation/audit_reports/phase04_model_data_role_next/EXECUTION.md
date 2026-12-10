# 04.14 执行及离线复验

1. 读取固定提交 1810b2fb54ee49c1b11b1025b86486a59a20442c 的已存模型研究、证据回执及角色映射。选取已在项目核对的六项宏观气象、生态、普通临床聚合评估及文献核审案例。
2. 核对 23 个已存来源位置和三项原映射编号。实际检查 GenCast 测试年与其来源关系、WorldCover 固定图幅无可用独立参照、Zech 聚合评价的版次和时间边界、BioViL-T 和 TreeSatAI 的公开发行与模型绑定，以及 SciFact 的文献标注用途。
3. 保存每个模型—问题—角色判断的证据及条件。六项的精确训练发行、成员复验及独立参考验证保持空值。缺证原因逐项登记。未新造科研案例、联网或复取资料。 [角色表](matrix.json) · [验证回执](replay_receipt.json)

从仓库根目录运行，需要 Python 3.9 或以上以及包含固定提交的 Git 仓库。默认只读取固定提交。复跑检查证据状态和现有边界，未执行模型、数据匹配或正式准入。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase04_model_data_role_next
python -B "$report_dir/replay.py" | cmp - "$report_dir/replay_receipt.json"
~~~
