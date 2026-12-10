# Phase 03 · A/E 双轨工程与复审

G1 已通过。A 和 E 共用资产和证据，两套结构在项目中各自维护。当前工程包保留 GPT V1.0 及 Codex 审查草案，等待独立科学签核。

| 产出 | 路径 |
| --- | --- |
| 原始交接与哈希 | [原文件](../../07_evidence/phase_03/gpt_v1.0) · [证据注册](../../07_evidence/phase_03/registry.json) |
| Phase 02 三版本对账 | [逐行对账报告](../phase_02/reconciliation/RECONCILIATION.md) |
| 机器可读两轨 V1.0 | [A](baseline/taxonomy_a.json) · [E](baseline/taxonomy_e.json) |
| 分类节点定义库 | [原文、草案和核验状态](review/definitions.json) |
| 双向关系审核 | [A → E](review/a_to_e_reviewed.csv) · [E → A](review/e_to_a_reviewed.csv) · [结构化](review/crosswalk.json) |
| 国家和国际权威映射 | [版本化主题与代码](review/authority_mapping.json) · [19 组重点来源](review/authority_detail_review.json) |
| 科学范围与问题 | [覆盖探针](review/coverage.json) · [冲突](review/conflict_register.json) · [10 项边界修订](review/boundary_revisions.json) |
| 真实资产 | [29 组元数据压力测试](review/stress_cases.json) |
| 报告 | [独立验证](../../11_validation/taxonomy_tests/phase_03_independent_verification.md) · [机器验收](../../11_validation/audit_reports/phase_03_integrity.json) |
| 浏览 | [双轨交互工具](../../10_prototype/taxonomy_explorer/index.html) |

## 可复跑

从项目根目录执行。源快照到位后可离线复跑。Numbers 重导入使用 numbers-parser 4.23.2。其余步骤读取现有源快照及 Phase 01 结构化原件。

```sh
python 09_scripts/phase_03/reconcile.py
python 09_scripts/phase_03/register.py
python 09_scripts/collectors/register.py
python 09_scripts/phase_03/build.py
python 09_scripts/phase_03/explorer.py
python 09_scripts/validators/verify.py
```

浏览工具为独立 HTML。需要 HTTP 的环境可从该目录启动只读静态服务，再运行 Playwright 验证。

```sh
python -m http.server 3000 --bind 127.0.0.1 --directory 10_prototype/taxonomy_explorer
python 09_scripts/phase_03/smoke_explorer.py
```
