# Phase 02 一级分类独立验证

本目录记录五套候选的统一资产编目试验，主试验包含 24 组 × 5 套方案。畜牧、兽医、水产、林业、草地和食品科学六组补样另计。A–E 和其节点标识只用于本阶段讨论。项目 G1 等待负责人确认。

## 交付与复跑

| 文件 | 内容 |
| --- | --- |
| [独立验证报告](../../11_validation/taxonomy_tests/phase_02_independent_verification.md) | 结论、证据界限、敏感性与边界修订 |
| [candidates.json](candidates.json) | 5 套候选和 43 条节点统一结构，含定义、收录范围和排除范围 |
| [schema.json](schema.json) | 分类、资产、试判和映射的 JSON Schema |
| [assets.json](assets.json) | 30 项资产的标识、边界、科学内容、证据、日期与版本 |
| [assignments.csv](assignments.csv) / [assignments.json](assignments.json) | 每一组独立判定的类别、可竞争候选、理由与证据 |
| [external_mappings.json](external_mappings.json) | 候选到四套权威体系的带方向对应、版本和定位 |
| [evaluation.json](evaluation.json) | 可见原报告的算术复核、独立评分、四大建设目标和权重敏感性 |
| [conflict_register.json](conflict_register.json) | 9 项待审查冲突与修订意见 |
| [来源记录](../../07_evidence/phase_02/registry.json) / [失败记录](../../07_evidence/phase_02/unverified_requests.json) | 存档原始证据及 SHA-256、真实请求状态与阻塞 |
| [执行日志](../../12_logs/codex_execution/phase_02) | 逐任务记录、采集批次和研究底稿交接 |
| [机器验收](../../11_validation/audit_reports/phase_02_integrity.json) | 结构完整性、证据关联和范围限制 |

从项目根目录运行以下命令。已有来源快照可离线复跑。

```sh
python 09_scripts/phase_02/register.py
python 09_scripts/collectors/register.py
python 09_scripts/phase_02/build.py
python 09_scripts/validators/verify.py
```

可用 `python 09_scripts/phase_02/build.py --weights 20 20 15 15 10 10 5 5` 在终端计算自定义权重组合。各数字依次对应 `evaluation_input.json` 的 `criteria`。自定义计算输出到标准输出。

`primary_candidate` 表示当前证据支持下的独立首选候选，`trial_candidate` 是供压力测试计数的试判标签。证据未匹配至报告中的精确版本时，首选可为空。竞争项列出在同一单元、同一候选体系内的真实可行解释；其次序只表示复核顺序。特殊编目必须写出为什么用辅助节点。

上游采集使用 `capture.py <新运行标签> <请求 ID> ...`。已保存的证据 ID 具有固定快照，复取使用新 ID。题录投影保留书目字段、核对标记和完整 HTTP 响应的哈希，作用域和数据访问条件见证据表。核心和补样通过 `cohort` 区分。JSON 中空值代表缺失或未核验。
