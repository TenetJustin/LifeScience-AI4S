# 基线、证据与执行记录

核验日期为 2026-12-10（北京时间）。研究目录依 [D-017](https://github.com/TenetJustin/LifeScience-AI4S/blob/5a992b93b68ff128e45ea21f2fa84ceb911510ef/DECISIONS.md) 保存可公开的证据定位、复核结果和自制测试资料。资料证明范围以每阶段报告的条目为准。

## 主线继承与冲突边界

| 证据 ID | 固定输入与已读取的内容 | 在本研究中的用途 |
| --- | --- | --- |
| PBASE-01 | main 为 `5a992b93b68ff128e45ea21f2fa84ceb911510ef`，树 `56e5ecf334ef08392d94668040c932b93ec25ac4`。核对 AGENTS、MASTER_PLAN、PROJECT_STATUS、TASK_TRACKER、DECISIONS、证据存储约定。G1 通过，G2–G5 开放。 [main 提交](https://github.com/TenetJustin/LifeScience-AI4S/commit/5a992b93b68ff128e45ea21f2fa84ceb911510ef) · [执行约束](../../AGENTS.md) · [任务计划](../../MASTER_PLAN.md) · [状态追踪](../../TASK_TRACKER.json) | 继承判定权、阶段、A/E 双轨、单轨一条主链、证据、分类与元数据分工，并按公开存储的 D-017 控制内容 |
| PBASE-02 | Phase 02 已保存 120 行对账及三版判定。四腔心脏 v2 身份待核。Phase 04 正文后段仍缺。 [Phase 02 对账](../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md) · [项目状态](../../PROJECT_STATUS.md) | 使用资产身份和交付边界为小试的前置检查。历史评分可参考研究对象和风险分层，实证采用冻结后的独立样本 |
| PBASE-03 | Phase 03 V1.0 跨轨结构核验 A 310、E 332、映射 226；18 项冲突、12 项建议改判、11 项待证或保留。已复核 29 组资产压力样例与 10 项边界，科学判定待签。 [独立验证](../../11_validation/taxonomy_tests/phase_03_independent_verification.md) · [机器报告](../../11_validation/audit_reports/phase_03_integrity.json) | 设同资产同版本、边界回放、独立双轨编目、允许无对应、压力与新样本隔离。结构检查结果只支持工程判定 |
| PBASE-04 | PR #1 已并入 main。Phase 07-A 0.1.0 公开版既有报告 35/35 符合预期（7 应通过、28 应拒绝），覆盖字段证据、数据资产、实体、关系、过程、使用政策等六套 Schema。既有报告记录 Phase 05 V0.2 的 698 个候选 ID、161 处候选修订、A/E 路径改动 0。 [PR #1](https://github.com/TenetJustin/LifeScience-AI4S/pull/1) · [Phase 07-A 报告](../phase_07a/review/repository_verification_report.json) · [待决项](../phase_07a/review/conflicts_and_open_issues.md) | 复用字段证据和分类、属性、关系的分离及访问/用途的分离。保持 698 项为候选上游。用受控状态、版本、证据结论构造反例 |
| PBASE-05 | 主 Codex 的 M1 PR #2 起初为草稿，head 为 `f0cefa60a968b017950a774f941921c3d1b95649`，其 PR 自述 35 项上游、35 项迁移复验及 17 项新测试。 [M1 草稿 PR](https://github.com/TenetJustin/LifeScience-AI4S/pull/2) | 识别并行边界，M1 文件与结论由主线管理。该草稿的测试为 PR 报告陈述，独立研究不以其未合并 Schema 作输入 |

这些记录来自 GitHub 只读查阅。项目原有复核结果通过固定提交定位，未在本工作中重跑原有分类、M1、Phase 05 或 Phase 07-A 程序。

## 原始来源证据留存

- **Phase 08-A** 的案例集与说明保存发布者、发布号或可辨识发布、许可声明、源内定位和未验项。同版许可冲突另有双文件字节回执。研究活动只读题录与公开政策。
- **Phase 11** 的研究稿保存法条与制度版本、主管机构及专题标准的直接来源和适用边界。测试规范在具体资产、用途、地域和执行主体确定后应用。
- **Phase 12** §§2–5 给出规范、软件原始文档、研究论文、记录号和定位。软件文档说明与脚本夹具分别作为设计依据和本轮测试证据。
- **Phase 14** 的预注册和报告保存原始度量出处和计算方式。门槛与最低样本规模属于本项目的待签方案。

网页类证据以当天查阅的正文和证据指针定位，未取得原始响应字节的来源保留空摘要。原始资料需可长期复核时，由主 Codex 在获授权的证据存储中固定原始字节、下载时刻、大小与摘要。OpenNeuro 两份公开许可元数据确实按字节读回并验算，摘要仅指对应的文件。站点公布的载荷校验值属于发布者声明。

## 完成情况与复验

| 工作 | 本次实际完成 | 后续真实实施或验收 |
| --- | --- | --- |
| Phase 08-A | 案例题录与原始证据定位 9 条案例、17 个来源定位，8 道种子题，10 项 G3 测试设计。两份 OpenNeuro 同版许可元数据按字节复核，实际保存 SHA-256。USGS DOI 落地、FORMICA 对应版本产物、NEON 动态页等取证限制逐条登记 | 真实载荷取件和行级核验，A/E 盲编目，真实配对与检索，G3 送签 |
| Phase 11 | 官方法规、政策与标准核对；8 项质量证据与 9 项准入治理测试设计。纳入 2026 年国家卫生健康委第 16 号令与政务系统变更 | 具体资产机构审查，个人信息与人遗适用认定，审批、监管手续、受控加工和逐用途签核 |
| Phase 12 | 加工、对齐、分组、泄漏、派生与撤回规范；17/17 合成夹具符合预期 | 公布的真实样本复核、全链对齐、按用途加工、真实预训练重叠和外部验证 |
| Phase 14 | A/E 实证预注册、四项建设目标的验收及维护成本方案；12/12 合成算术夹具符合预期 | 独立确认集、真人任务、双轨真实编目和检索、发布回归和 G4 送签 |

[案例](pilot-cases.json) · [题库](search-tasks.json) · [公开字节回执](source-byte-receipts.json) · [Phase 12 测试回执](phase12-fixture-results.json) · [Phase 14 测试回执](phase14-fixture-results.json)。

Phase 12 首轮的跨集合衍生用例同时触发组交叉、谱系交叉和拟合输入越界。复查后将该用例的拟合输入固定到未迁移记录，另用专门用例测训练外拟合。最终运行回执基于修订后夹具，并覆盖条件已核但未经重新签核仍阻断的治理要求。
