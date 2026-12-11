# M1 分类字段增量字典

本字典对照 `8022d4da6bb323c375c28c67998388efd4069b7b` 中的 `0.2.0-m1` 候选 Schema。共覆盖 33 个字段路径和 8 个受控枚举位置，包括 `schema_version` 及四个分类字段。Phase 07-A 原研究 `0.1.0`、历史归档 `1.0.0` 和公开留存 `1.0.1-public` 的资料保持原版。 [M1 Schema](../dataset.schema.json) · [M1 版本登记](../metadata-version.json) · [原字典](../../phase07a_v0.1.0/common_metadata_dictionary.json)

| 字段 | 纳入和作用 |
| --- | --- |
| `classification` | 可省略。提供时为 A/E 对象，至少一轨，每轨至多一个正式主分类，并以发布注册表确认精确版本和分类号。已退役的正式发行版记录到历史。 |
| `classification_candidates` | 可省略。存在时至少一条不完全重复的候选，每条保留轨、研究树版本、节点及理由。 |
| `classification_history` | 可省略。存在时为非空列表。历史研究路径需要树版本和节点，历史正式路径需要注册项、正式发行版和分类号。两支都有轨及理由，分支独有字段只能用于该支。 |
| `classification_references` | 可省略。存在时为非空列表，每项保留依据及研究节点，关系枚举为 `see_also`、`overlaps` 或 `related`。 |

缺少合格分类事实时省略对应字段，待证原因独立登记。候选、历史和参见关系均不计入正式主分类。三个列表的 `uniqueItems` 比较整个条目，字典不推导额外去重或科学归属规则。所列字段无适用计量单位。

合并字典时仅在 dataset 记录中移除 `replace_dataset_pointer_prefixes` 及其所有旧子路径和枚举，再添加本增量。共用 schema 版本路径按 M1 取值，原版的其余字段、伴随记录字典以及根规则仍从 0.1.0 继承。应用 0.1.0 字典解析历史资料时继续按原 Schema。 [机器可读增量](classification_field_dictionary.json) · [逐路径校验结果](path_recheck.json)

## 验证与待办

原研究案例 35/35、M1 迁移案例 35/35 及分类案例 17/17 通过。基线用纯合成记录复现了发布政策缺口，带有逐叶证据的候选在 `internal` 与 `release` 剖面均返回空诊断。修订后的 M1 校验器允许同一记录继续用于内部研究，在 `release` 下返回 `classification_candidate_release`，既有用例全部通过。候选、版本、节点引用及字段证据各自校验。07.14 继续等待综合字段约束和专业单位检验。G2、G3 保持开放。 [原剖面规则](../../phase07a_v0.1.0/common_metadata_dictionary.json) · [基线缺口](profile_recheck.json) · [修订复验](profile_guard_recheck.json)

从仓库根目录离线复跑。逐路径校验只需 Python 3，剖面复验使用仓库现有的 `jsonschema` 和 `referencing`。

```bash
python -B 01_research/phase_07a/m1/field_dictionary_update/check_dictionary.py | diff -u 01_research/phase_07a/m1/field_dictionary_update/path_recheck.json -
python -B 01_research/phase_07a/m1/field_dictionary_update/recheck_profiles.py | diff -u 01_research/phase_07a/m1/field_dictionary_update/profile_guard_recheck.json -
```
