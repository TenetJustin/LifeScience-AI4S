# LifeScience-AI4S 研究追问

内部准备材料，用于 16.16。回答所依据的研究与验收记录固定在本轮基线 `bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649`。当前交付进度另见 [任务表](../../TASK_TRACKER.json)。

## Q01 为什么同时维护 A 和 E？

A 给习惯按传统学科查找的科研人员提供入口。E 从研究对象、层次和问题组织路径。两轨以共同资产标识、证据和字段服务不同查找任务。按 Phase 02 的默认权重，GPT 对 A/E 的评分为 79/83，Codex 为 76/81。换成检索优先权重，两方均由 A 得分更高。项目负责人在 G1 批准双轨，允许同一研究主题跨轨存在一对多或条件对应。 [预设权重复算](../../02_taxonomy/phase_02/reconciliation/score-comparison.json) · [G1 决策 D-011](../../DECISIONS.md)

## Q02 遇到分歧时，如何判断是科学结论还是编目规则不同？

保存 GPT 原始版、Codex 独立版和审查修订版。回到实际发行，逐项核查是同一个对象、同一版本以及同一种成果，再依据收录排除规则重判。Phase 02 的 120 行中有 31 行主候选或归属状态不同，另有 3 行只有身份提示。四腔心脏虚拟队列的论文和软件关系已有可定位证据，历史 v2 的具体发行身份继续待核。原表、异议和每次调整理由都可以回查。 [逐项对账报告](../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md) · [队列发行核对](../../11_validation/audit_reports/g2_asset_identity_batch13/README.md)

## Q03 如何防止跨轨映射破坏树结构或伪造等价关系？

只用父级字段重建各轨树，以独立关系表保存跨轨连接。层级检查能证明无循环、无跨轨父级，语义关系还需要对应定义、观测单位及范围反例。候选迁移中标为 `manual_asset_reassessment` 的旧路径，必须再次核对具体资产。Phase 03 V1.0 的 A/E 为 310/332 个节点，M1 候选为 312/334 个，版本各自可复查。 [树拓扑与前后路径](../../11_validation/audit_reports/taxonomy_topology_audit_next/README.md) · [候选迁移史](../../02_taxonomy/m1/node_history.json)

## Q04 如何防止一个体系内出现两个主分类号？

0.2.0-m1 用 A/E 键各持一个正式主分类对象，读取时拒绝重复 JSON 键。正式注册表和语义验证器进一步核验所属轨、发行状态、代码及版本，候选路径、参见和历史另存。这个候选读写合同已做正负例，正式注册表的实际准入仍需验收。 [Schema 工程说明](../../01_research/phase_07a/m1/README.md) · [候选阶段正式注册表](../../04_standards/m1/formal_classification_registry.json)

## Q05 为什么 698 个 DREQ 仍是候选？举例说明何时拆分或合并。

原始 DREQ ID 是可追溯的专业需求。成为独立数据类型需要可辨别的观测单位、科学内容和独立交付。以食品科学的逐项复核为例，DREQ-0666 已有实际观测范围，进入进一步独立审查。DREQ-0671 的现有证据支持关系登记。DREQ-0682 缺少同一资产内实际两端测量，保留待证。范围核验、类型提案和正式准入分别登记。 [原始 ID 保留规则](../../01_research/phase_05/specialist/README.md) · [食品专业裁决](../../11_validation/audit_reports/g2_type_intake_next/README.md)

## Q06 官网能打开，为什么还要做发行和使用权复核？

要定位实际发行和文件，区分公开说明、元数据和目标内容，再按主体与用途查证。NEON 的早期副本政策与现行下载流程有时间界线，旧副本适用条件需看实际取得时间。WorldCover 固定分片能定位地图，官方验证报告中的参照结果是汇总，分片级真值未公开。因此现有证据支持版本和方法说明，分片精度仍无法独立复算。 [权利和发行复核](../../11_validation/audit_reports/rights_scope_independent_next/README.md) · [独立参照缺口](../../11_validation/asset_pilot_precheck_next/README.md)

## Q07 如何避免把科研评测题库归成原始学科数据？

先问发行的主要产出能否脱离评测任务独立使用。LAB-Bench 的评测资产以能力测度为主。GeoLifeCLEF 的竞赛资源与可独立定位的物种出现记录按各自发行判断。One Health 跨域联结用可回查证据记录，正式主路径仍以具体资产的研究问题及交付为依据。 [M1 压力案例](../../11_validation/audit_reports/m1/README.md) · [One Health 复判](../../02_taxonomy/science_review/g2_batch6/README.md)

## Q08 如何现场复跑？现有结果可以支持哪些结论？

在仓库根目录运行 `python -B 09_scripts/validators/verify.py --repository` 核查可公开的结构、链接和证据登记，再按各专项的 README 复跑。目录原型已有 11/11 的合成浏览器检查，访问实际资产、权限授予和真实用户会话为零。G2–G5 各自需要科学、试点或正式交付证据。用户保留最终接收及对外提交。 [原型浏览器回执与命令](../../11_validation/audit_reports/dataset_catalog_prototype_next/README.md) · [关卡和职责](../../08_governance/GATE_AUTHORITY.md)

## 执行与复跑

`python -B 13_deliverables/interview/verify.py` 核验本问答的编号、文件引用与固定基线断言，结果存于 [验证回执](verification.json)。16.17 内部模拟另有实际答辩、独立评分与追问复验。 [模拟面试记录](mock_panel/README.md)
