# M1 可选运行输入绑定接入

基线为 `631d8306ee64780125f63ae0546843b194df472c`。接入沿用 `0.1.0-draft` 伴随文档，把其绑定、原有主记录和独立引用清单放在同一候选复核入口。默认 `M1Validator.validate(bundle)`、既有 CLI JSON 键和数据资产版本保持原样。 [伴随 Schema 与原证](../run_bindings_next/README.md) · [M1 独立引用清单 Schema](../../../01_research/phase_07a/m1/run_binding_catalog.schema.json)

| 检查 | 判定范围 |
| --- | --- |
| 主记录的运行与模型 | 精确查找 provenance 活动及运行 ID，检查活动类型与可取得的时间范围。训练要求模型列为活动输出，评测和推断要求模型列为输入，三者分别比较模型已登记版本。 |
| 输入身份与发布 | 资产以核心数据集记录 ID 对应，并须明确出现在该活动的输入。对照核心资产版本和独立清单的发布、组件、分割与 SHA-256。清单可提供明确的原版标签对照。当前分发字段无内容摘要，缺独立清单时保留待证。 |
| 使用观测 | 比对独立清单记录的步骤、模型、角色、数据绑定及阶段。主记录的邻接和 `ai_uses` 单独用于发现和描述。 |
| 授权记录 | 同一资产范围、阶段、主体、区域及有效期内的明确决定可独立比对。拒绝、冲突、条件未满足和证据不足分别返回状态。 |

调用者应提供由资产和运行审查独立维护的清单。入口比对结构和声明中的身份，授权机构的真实性、清单签名、外部文件字节及原始授权正文由其独立流程核验。状态 `matched_for_review` 表示提交的每条绑定陈述与现有主记录和独立清单对齐。报告的 `issues_actual_authorization` 恒为 false，不生成真实使用许可，也未评价未提交的运行输入。

旧入口仍可单独使用。候选入口可以没有清单，输出将保留待证。调用失败时检查 `bundle_valid`、`run_binding_audit.status` 和返回原因。待证、冲突及格式错误使候选模式返回非零，核心记录是否有效另列。

```bash
python -B 01_research/phase_07a/m1/validate.py BUNDLE.json
python -B 01_research/phase_07a/m1/validate.py BUNDLE.json --run-bindings BINDINGS.json --run-binding-catalog CATALOG.json
```

冻结草案 19 个测试逐字节复验成功。新增 23 个合成集成用例通过。覆盖训练的模型输出、评测和推断的模型输入、候选清单缺失、真实主记录引用约束、错版和摘要、未知字段、授权拒绝及范围冲突。默认和候选 CLI 同时复验通过，Phase 07-A 原 35 项、M1 迁移 35 项和分类 17 项验证均通过。 [保存结果](verification.json)

```bash
python -B 11_validation/audit_reports/run_bindings_integration_next/verify.py | diff -u 11_validation/audit_reports/run_bindings_integration_next/verification.json -
python -B 01_research/phase_07a/m1/test_classification.py
```

## 07.13 主线验收复核

主计划 07.13 要求设计数据集与科学实体、实验和模型之间的关联规则。既有报告已复核科学实体与实验的直接关系，并以实际字段及反例明确端点、语境和证据。本轮补齐模型运行语义、发行范围与授权作用，并通过候选入口执行了设计，旧版回放保持一致。按该条的设计范围登记完成。 [实体、实验和模型关联设计](../metadata_entity_relations_next/README.md) · [明确关系冲突复验](../metadata_entity_relations_next/REVISION.md)

正式标准发布、生产清单的来源与签核、真实运行及权利验证分别按属性标准、治理和真实试点等任务继续验收。G2、G3 保持开放。
