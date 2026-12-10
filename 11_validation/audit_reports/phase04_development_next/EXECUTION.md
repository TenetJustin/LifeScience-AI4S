# 04.01 执行与离线复跑

1. 固定仓库研究基线 528cf064b0522b27aa2b0218fec2d728a93b795c，核对主计划任务和 Phase 04 既有验收范围。选择既有正式论文、作者稿、发布登记、赛事说明与资产预检中可明确归因的文档证据。
2. 仅新增一次定点 PLOS 文章 HTML GET。北京时 2026-12-11 03:59:27 快照写入，返回 200。保留 210,234 字节的 SHA-256，并在原件核对文章日期、三机构样本量、内部及外部 AUC、作者汇总的五组比较。首次尝试的 HTML 解析库未安装，改用 Python 标准库定位并复验五处锚点。已保存响应只在临时工作位置，本目录保留合法公开来源和回执。 [证据登记](evidence.json)
3. 独立逐字段核对 9 条既有原证回执，匹配 24 个字段。对照两个 WorldCover 存档发行日期、竞赛 API 真实 401、N00E006 参照公开限制和 2025 正式出版登记。六项合成断言核对作者口径、实际临床部署、图幅独立真值、赛事分数、文献科学事实与软件规则验证的证据边界。无新的模型评测、项目数据文件下载或关卡批准。 [固定回执](verification.json)

从仓库根目录以 Python 3.9 或以上和 Git 运行，需包含固定提交。默认复验只读 Git 对象。可选用获取当时的同字节 HTML 复核正文五处锚点。重新取得的页面若字节变化，需要另存新回执并核对同一文章版本。 [可选快照复验结果](publisher_snapshot_replay.json)

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase04_development_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~

本轮同时执行以下本地复验，快照的实际文件只保留于当前执行环境。

~~~sh
python -B 11_validation/audit_reports/phase04_development_next/verify.py \
  --publisher-html /tmp/phase04_development_zech_plos.html |
  cmp - 11_validation/audit_reports/phase04_development_next/publisher_snapshot_replay.json
~~~
