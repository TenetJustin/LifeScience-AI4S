# Phase 16.15 关键设计决策索引

内部研究交付，依据固定提交 21890db6a9d2ee24143896adfbdd0717abe16a60。为 16.01 大纲的各章节定位已核决定、早期动因、证据边界及待证结果。正文、对外材料、关卡批准与外部提交按对应任务留档。 [报告大纲](../REPORT_OUTLINE.md) · [决策原账](../../../DECISIONS.md) · [任务追踪](../../../TASK_TRACKER.json)

| 索引 | 状态 | 决定、理由及适用范围 |
| --- | --- | --- |
| R01 | 生效 | G1 确认 A/E 分轨建设并共享科学资产、证据和字典，接受非一一映射。同一默认权重下，GPT 的 A/E 为 79/83，Codex 为 76/81。检索优先分别为 86/82、84/81，等权分别为 80/80、77.5/80。两轨在不同目标下各有作用，G1 以 D-011 的项目负责人确认为生效依据。 [评分重算](../../../02_taxonomy/phase_02/reconciliation/score-comparison.json) · [G1 决策](../../../DECISIONS.md) |
| R02 | 工程保留规则生效 | GPT 原表、Codex 独立试判和证据修订各自保留，行数为 120、150（含补样）和 120。交接表标出竞争及特殊编目，缺逐项理由。对账按可回查证据解释资产边界和归类规则差别，原 GPT 理由留空。四腔心脏原发行与软件派生已有定位，历史 v2 仍待绑定。 [三版对账](../../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md) · [队列版本复核](../../../11_validation/audit_reports/g2_asset_identity_batch13/README.md) |
| R03 | 候选 | Phase 03 V1.0 保全原件，M1 留 642 个旧路径的历史及 227 条研究映射。拆分迁移按具体资产证据裁决，标准原码、名称和关系留原命名空间。候选树结构和标准定位已有核验，科学外延、等价及正式迁移继续待审。 [分类候选及迁移](../../../02_taxonomy/m1/README.md) · [M1 独立复核](../../../11_validation/audit_reports/m1/README.md) |
| R04 | 候选 | 以独立发行、直接交付和科学问题说明归属。GeoLifeCLEF 比赛任务与单独出现记录各有路径，LAB-Bench 按能力评价资产范围复查。One Health 作为有可追溯联结的跨领域标签。景观结构、潜在适生和实际迁移按证据角色分别审查。 [压力案例](../../../11_validation/audit_reports/m1/README.md) · [One Health](../../../02_taxonomy/science_review/g2_batch6/README.md) · [景观候选](../../../02_taxonomy/science_review/g2_batch21/README.md) |
| R05 | 工程已核，修订候选 | 原研究及原 Schema 为 0.1.0，历史归档为 1.0.0，公开交付为 1.0.1-public，公开交付所含数据集 Schema 仍为 0.1.0。候选数据集 Schema 为 0.2.0-m1，伴随记录仍沿用 0.1.0。版本标识分别绑定研究、归档、公开发布和候选结构。 [版本登记](../../../01_research/phase_07a/m1/metadata-version.json) · [历史记录](../../../01_research/phase_07a/history/revision_notes.md) |
| R06 | 工程已核，待正式发布 | M1 Schema 按 A/E 对象键记录主分类，每轨至多一个。读取拒绝重复 JSON 键，校验发布状态、所属轨、版本和代码。候选、历史和参见分别存放。正式注册表为空，17 项既有测试通过和 11 个单位语义缺口分别记录。 [Schema 规则](../../../01_research/phase_07a/m1/README.md) · [注册表](../../../04_standards/m1/formal_classification_registry.json) · [量纲和单位复核](../../../11_validation/audit_reports/field_schema_audit_next/README.md) |
| R07 | 候选 | 698 个 DREQ ID 贯穿 V0.2、M1 与专业增补，初稿来源、逐项研究、范围证据和正式准入各有状态。独立类型提议需可区分的观测单位、科学内容及实际独立交付。食品例中 DREQ-0666 可进入独立审查，DREQ-0671 保留证据关系，DREQ-0682 缺实际两端测量。该批正式准入为零。 [专业增补](../../../01_research/phase_05/specialist/README.md) · [食品逐项裁决](../../../11_validation/audit_reports/g2_type_intake_next/README.md) |
| R08 | 证据保存规则生效 | 公开库保留结构和索引，外置原证用版本、定位、哈希和访问位置回查。训练、评测、再分发各按实际版本、内容权利、主体及用途核对，许可未知或冲突留待审。事实、作者判断、模型估计和项目建议的区别已有针对性抽查。 [证据管理](../../../07_evidence/README.md) · [原件索引](../../../07_evidence/storage_manifest.json) · [使用权研究](../../../11_validation/audit_reports/training_rights_research_next/README.md) · [事实与推断](../../../11_validation/audit_reports/fact_inference_review_next/README.md) |
| R09 | 历史条款部分替代 | D-025 替代 D-014、D-015、D-022 中固定审查者和逐次报批安排，以及 D-024 的 G2 签核主体。历史成果、科学要求、G1 决定和分开登记工程、科学与关卡批准的要求保留。D-002 的 G1 待定已由 D-011 处理，G3 后方可规模搜索仍适用。 [决策原账](../../../DECISIONS.md) · [权限规则](../../../08_governance/GATE_AUTHORITY.md) |
| R10 | 生效 | Codex 在既定验收、科学证据和风险要求满足后可批准 G2–G5，ChatGPT 按需参与专项。基线仅 G1 通过，G2–G5 均开放。项目负责人保留总体目标、重大范围、撤销授权和最终验收。G5 的内部交付准备判定与最终接收分别登记。 [权限规则](../../../08_governance/GATE_AUTHORITY.md) · [关卡检查点](../../../11_validation/audit_reports/governance/gate_checkpoint.json) |
| R11 | 工程已核，真实场景待验 | 回环浏览器以七条公开合成题录演示分轨检索、证据回查、发行切换、关系跳转及本地导入导出。历史回执有 11 项通过，实际资产访问、授权决定和真实用户会话均为零。13.15 仍为部分完成。 [目录原型](../../../10_prototype/dataset_catalog/README.md) · [独立浏览器回执](../../../11_validation/audit_reports/dataset_catalog_prototype_next/verification.json) |
| R12 | 待验 | 报告结构已核。全文科学结论、跨交付引用和数字一致、文件可打开性、发布及最终接收按后续任务验收。 [报告大纲](../REPORT_OUTLINE.md) · [任务追踪](../../../TASK_TRACKER.json) |

## 执行记录与复跑

核对固定基线中的任务、主控文件及大纲，再将理由、历史与适用范围回指到原记录。独立复跑核对 12 条索引、30 个决策 ID、33 个文件及 39 个源内定位，重算四组预设的 40 个分数，核对三个归类版本、698 个 DREQ ID 和 5 份原型文件的既有实测哈希。按内部关键决策梳理范围建议 16.15 完成。 [结构化索引](index.json) · [执行回执](verification.json)

~~~sh
set -o pipefail
report_dir=13_deliverables/report/design_decisions
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~

从仓库根目录运行，需 Python 3.9 或以上、Git 和固定提交对象。脚本只读已提交文件。本轮未联网、未恢复外置资料，也未重做浏览器、Schema 测试或全库科学审查。前两项的既有结果可由各自入口复跑。 [Schema 复跑](../../../01_research/phase_07a/m1/README.md) · [浏览器复跑](../../../11_validation/audit_reports/dataset_catalog_prototype_next/README.md)
