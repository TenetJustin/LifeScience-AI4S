# 04.09 执行与离线复跑

- 固定基线为 a364f96041fac73aa6243c76449e7aaca91ff4a3。依据 04.10、12.07 及既有资产审查重放四条公开正式论文、规范和组织方目录的 HTTP 200 回执。另检查 BioASQ 两项匿名 HEAD 的实际 302 登录重定向。
- 只新增一次定点 GET，读取 ALCE 的固定作者摘要页 arXiv:2305.14627v2。按北京时间 2026-12-11 04:18:52 完成保存，返回 HTTP 200，42,678 字节。核对响应 SHA-256、原版本、初次提交日期及四处摘要定位。未访问论文附带的数据、代码或评测语料。 [出处与快照指纹](evidence.json) · [可选原件复跑](author_snapshot_replay.json)
- 以明确标记的合成环境文献题录和判读标签重放 12 项确定性检查。记录来源根、引证、肯定主张和行为各自的分母。未发出实际 Agent 查询，未进行真实人工核审或批准关卡。 [固定验证](verification.json)

从仓库根目录运行。需 Python 3 和固定 Git 提交。默认不联网。可选对照经授权保留的同字节作者摘要页，当前快照仅在本地临时位置。出版页字节变化时按新取回执核对版本。

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase04_agent_evidence_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~

本轮还使用现有精确网页快照复验四处摘要锚点。

~~~sh
python -B "$report_dir/verify.py" --author-snapshot /tmp/phase04_agent_alce.html |
  cmp - "$report_dir/author_snapshot_replay.json"
~~~
