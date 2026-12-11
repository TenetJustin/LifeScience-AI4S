# 项目自治与关卡决策

生效于 2026-12-10（北京时间）。项目负责人授权 Codex 统一负责全局规划、调度、科学研究、工程实现、取证、质量审查及阶段验收。Codex 有权在原定验收标准、科学证据和风险控制均满足后批准 G2–G5。项目负责人保留总体目标变更、重大范围调整、授权撤销及最终交付验收权。G1 已批准的 A/E 双轨决策依原记录执行。 [生效决策](../DECISIONS.md)

## 关卡判定

每次判定要写明适用主计划及关卡、审查版本和提交、逐项科学与工程依据、风险与阻塞、复核过程、实际决定和负责人。按项目标准要求独立复核时，记录评审独立性、反例及原证。可以采用已有独立研究、交叉专业复核或盲复判，依据是对风险和科学问题的实际覆盖。资产权利和机构合规仍按原法律、来源和执行主体要求处理。

工程核验、科学审查、来源和风险核验各自给出结果。关键证据缺失时登记受影响的条目和推进条件，继续完成有独立依赖的工作。每次批准均在 DECISIONS.md 登记，并在任务追踪表中关联证据。G5 是对最终成果交付准备的项目关卡。项目负责人的最终接收及对外交付决定单独保留。 [关卡复评快照](../11_validation/audit_reports/governance/gate_checkpoint.json)

正式批准时，任务表 `gates` 与 `governance_checkpoint` 指向的当前复评记录都登记 `passed`。复评项在 `signoff` 中保留 `reviewer`、`reviewed_version`、`reviewed_commit`、`decision_id` 及分类证据路径 `engineering`、`science`、`provenance_and_risk`。`unmet` 留存真实待满足条件，通过时为空。`DECISIONS.md` 对应编号后的状态栏填写如 `G3 通过`，范围与复核说明写在其余栏。保留原复评快照。仓库验证核对签核材料及通过顺序，科学与工程责任仍按主计划判定。 [验证回执](../11_validation/audit_reports/governance/gate_approval_validation_next/README.md)

## ChatGPT 专项研究

Codex 按问题选择是否调用 ChatGPT，优先成批组织复杂理论、跨学科比较、竞争方案、方法创新及独立批判性研究。任务包包含版本基线、现有证据、问题、边界、原证要求、可检验的交付及验收条件。Codex 核验返回结果的来源、版本、方法和可复现性，登记采纳、待证和不同判断后同步 GitHub。任务追踪按真实依赖调度。 [专项任务包示例](research_briefs/g2_asset_boundary_review.md)
