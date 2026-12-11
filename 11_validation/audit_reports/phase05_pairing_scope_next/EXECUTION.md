# 05.06 执行与复跑

1. 从固定提交 9a815858aaa8d81b9b147bb6d9b4c5402e891561 重读 04.07、04.14、12.05 及生态归档回执，检查既有研究所支持的配对及相关关系。
2. 重放 15 处来源定位，核对检查级一对多、历史条件、林分参考年和同版归档的四项已发表实例。四项的实际记录级观察边均保留未知。
3. 用无科学载荷的合成标识回放 18 个定向合成用例及边的重复和冲突检查。框架及窗口只使用状态标记，未加入具体位置和观察记录。无新联网、载荷读取、个体记录或正式准入。 [结构记录](evidence.json) · [执行回执](verification.json)

需要具有固定 Git 提交的仓库与 Python 3。以下命令仅从本地 Git 对象读取既有回执，可与固定输出逐字节比对。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase05_pairing_scope_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~
