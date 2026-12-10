# LifeScience-AI4S

[项目状态](PROJECT_STATUS.md) · [Master Plan](MASTER_PLAN.md) · [执行规范](AGENTS.md) · [任务追踪](TASK_TRACKER.json) · [决策](DECISIONS.md) · [证据注册表](07_evidence/evidence_registry.json)

[自治与签核](08_governance/GATE_AUTHORITY.md) · [当前关键路径](08_governance/CRITICAL_PATH.md) · [关卡复评](11_validation/audit_reports/governance/gate_checkpoint.json)

本项目研究面向科研检索、生命科学 AI、科学数据基础设施与科学知识库的生命科学数据资产分类和管理。当前 GPT 交接入口见 [Phase 01 工程交接](01_research/classification_standards/HANDOFF.md)，GPT 原稿和逐项核查见 [研究合并与证据审查](01_research/classification_standards/GPT_REVIEW.md)。本轮补档、验收与实际阻塞见 [Phase 01 完整性检查](01_research/classification_standards/PHASE_01_COMPLETENESS.md)。一级候选结构、资产和独立验证见 [Phase 02 工程验证](02_taxonomy/phase_02/README.md)。Phase 02 对账及 Phase 03 双轨分类树见 [工程与科学审查入口](02_taxonomy/phase_03/README.md)。Phase 00 研究启动规范及需求映射见 [初始化说明](01_research/phase_00_protocol.md)。

## GitHub 克隆复核

```bash
python3 09_scripts/validators/verify.py --repository
```

完整原件可用时，从已授权、按项目原路径保存证据的镜像恢复并核验。参数省略时只恢复标准化表。研究阶段的采集和重建需要相应的原始资料，Git 的索引验收会明确区分。

```bash
python3 09_scripts/repository/assets.py materialize --evidence-root /path/to/authorized/project-mirror
python3 09_scripts/validators/verify.py
```

[原始材料存储位置和许可说明](07_evidence/README.md) · [Phase 01 早期基线](01_research/classification_standards/version_history/pre_amendment_followup/provenance.json)

## 完整原件工作区复核

结构化运行依赖 Python 3.12、pdftotext 与 openpyxl，验收运行依赖 jsonschema。在线预览重建另需 Pillow。

```bash
python3 09_scripts/normalizers/normalize.py --check
python3 09_scripts/normalizers/official_crosswalk.py --check
python3 09_scripts/validators/verify.py
```

采集脚本按清单和运行 ID 保存新证据。需要重新获取时传入新的运行 ID，保留原有快照与来源定位。见 [证据说明](07_evidence/README.md)。
