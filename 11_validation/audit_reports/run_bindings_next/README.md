# 07.13 运行级数据输入绑定设计

以 `397589817c8200f403ae444841b4043424b30d31` 为基线提出独立的 `0.1.0-draft` 伴随 Schema。它记录实际模型运行步骤的输入观测和动作授权。现有 M1 格式继续保存用途陈述、生成和科学关系，可以单独验证。未研究过的旧记录可继续保留原版，无需据用途字段自动补造运行绑定。 [候选 Schema](run_bindings.schema.json) · [原 07.13 审查](../metadata_entity_relations_next/README.md)

| 运行阶段 | 模型角色 | 数据输入角色 |
| --- | --- | --- |
| 训练 `training` | 当次训练的已识别模型产物 `trained_output` | 特征、目标、权重、上下文 |
| 评测 `evaluation` | 受评模型 `evaluated_model` | 特征、预测、独立参照、上下文 |
| 推断 `inference` | 实际推断模型 `inference_model` | 特征、上下文 |

- 每个载入记录绑定 `activity_id`、`run_id`、阶段、确切模型发布和 `binding_id`。涉及多个阶段的运行逐步骤记录。公开软件的 `training`、`testing` 等原始标签留在证据，专业判断决定能否映射为实际训练或评测。 [W3C PROV-O 的限定使用与角色](https://www.w3.org/TR/prov-o/#qualifiedUsage) · [MLflow 输入 API](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.html#mlflow.log_input)
- 每个输入按资产 ID、发行 ID、组件、分割和 SHA-256 对照固定资产注册项。分割省略表示以登记的发布组件为范围，不能继承未知分割。可用原证和角色分别绑定同版组件的两个输入。实际原证示例中，WorldCover v200 版本 DOI 与 `IsVersionOf` 所指记录不同。该示例仅用于验证版本身份，无实际运行事实。 [DataCite 4.7 IsVersionOf](https://datacite-metadata-schema.readthedocs.io/en/4.7/appendices/appendix-1/relationType/#isversionof) · [WorldCover v200 注册记录](https://api.datacite.org/dois/10.5281/zenodo.7254221)
- `role_evidence_id` 指向同一活动、运行、模型、阶段、资产版本、组件和角色的实际使用陈述。缺角色或来源保留待证，`ai_uses`、同名资产或同版的用途标签无法单独证明已使用。绑定编号应唯一。
- 授权独立匹配发行范围、组件及分割、阶段、主体、环境和执行时点，检查实际决定、条件和证据。缺决定或条件时保留待证，超范围、拒绝或跨发行分别保留状态。已观察到的使用仍照事实登记。只有每个输入的观测和授权分别得到支持，运行汇总才标记为本草案的双证均具备。 [Phase 11 动作授权规则](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

四个公开端点均取得 HTTP 200，回执保留 URL、代码、摘要和原文定位。19 个合成用例复跑通过，包括合法多输入、同版组件的多个独立角色、版本或摘要冲突、错模型角色、不同运行、缺失授权或角色、许可拒绝、过期及重复绑定。一个继承的正式剖面元数据样例在原版和 M1 中均可独立重放。 [证据回执](source_receipts.json) · [行为结果](verification.json)

从仓库根目录用 Python 3.11 或更新版本、现有 `jsonschema` 和 `referencing` 离线复验。

```bash
python -B 11_validation/audit_reports/run_bindings_next/check_bindings.py | diff -u 11_validation/audit_reports/run_bindings_next/verification.json -
```

伴随记录与关系字段的正式版本策略、真实运行记录验证、权利执行器集成及相关方法的数据泄漏检验仍需后续工作。07.13 保持部分完成，G2、G3 开放。
