# 05.07 执行与离线复跑

1. 从固定提交 6a01d284fbcc287932370aaa5b96f341f60da774 读取任务、既有数据角色核验和原证回执。按宏观气象、地理分析和自然生态范围选择六项已登记的研究。
2. 重放 17 个原证定位，查时间含义、来源族、模型设计与实际发布的区别，并逐项检查真实运行清单及独立参照缺口。对照 Phase 05 原需求身份 DREQ-0242、DREQ-0534，复用 05.09 的已保存合成 N07 和 N09 反例。
3. 保存角色矩阵及原字段指针。所有运行身份及独立验证缺口维持显式空值。无网络请求、数据文件、模型执行或正式准入。 [角色和来源](requirements.json) · [回执](verification.json)

从仓库根目录运行，需 Python 3.9 或以上和固定 Git 提交对象。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase05_predicted_role_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~
