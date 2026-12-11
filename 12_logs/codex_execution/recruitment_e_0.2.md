# 招聘题 E 提交稿修订记录

2026 年 12 月 11 日，北京时间。依据用户修订要求，固定 Phase 03 V1.0 源提交 ef0f63fa2d046f60b2ca6a9cf561fc1a843e4603，修订原 AE-DEMO-0.1 提交。旧版保留在原目录。

- 首个版本的 6 种类型扩大到 20 种，登记 40 项有公开发布记录的资产，覆盖 E 的六个科学一级类。区分学科目的、数据类型、观测形态与证据状态。
- 各资产分别计算 A、E 的候选路径和短助记检索号，提交 PDF、Excel 与网页只有 E 的标签展示。单独保存 80 条内部双轨标注以及 698 条历史需求的 A/E 研究路径索引。候选需求沿用研究状态。
- 核对发行记录、访问条件和许可，保留 106 条字段证据定位与 103 条来源回执。HEAD 回执只支持访问状态和文件头。比如 CVPPP 申请表、NEON 不同渠道许可文字、MSD 许可文字与链接的差异均单列。
- 读入全量 310/332 节点并检查唯一前缀。复开工作簿，确认 40 条标注的获取链接、E 单轨工作表和 332 个字典节点。Chromium 实测短号上级查询、完整段匹配及关键词查询。PDF 核验 18 页、全样例标识和可点击来源。
- 复现命令为 `PYTHONDONTWRITEBYTECODE=1 python 13_deliverables/recruitment_e_v02/publish.py`。编译使用 openpyxl、pandoc、Chromium、Playwright 与 pypdf。
- 正式验收沿用主计划。进度为 111/256。AI 和 Agent 的记录级标注方案另行审核。

[提交版](../../13_deliverables/recruitment_e_v02/README.md) · [验证回执](../../13_deliverables/recruitment_e_v02/verification.json) · [来源登记](../../13_deliverables/recruitment_e_v02/evidence_index.json)
