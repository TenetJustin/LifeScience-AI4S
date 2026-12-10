# 16.09 机器可读研究成果交付预检

来源固定在 `a364f96041fac73aa6243c76449e7aaca91ff4a3`。本目录提供一份索引和可复跑实测，原有研究文件继续在各自目录维护。索引引用 28 个 JSON 和 3 个 CSV，逐项记录仓库相对路径、所属版本、字节数、SHA-256、可读性，以及适用的记录数、JSON Pointer 或 Schema 标识。预检建议 16.09 部分完成。[机器索引](index.json) · [验证回执](verification.json)

## 文件入口与版本

| 版本 | 已定位的研究文件与适用范围 |
| --- | --- |
| Phase 03 GPT V1.0 | 交接和项目导入的 A/E 节点及配对记录完全一致。A 有 310 个节点、222 个末端，E 有 332 个节点、221 个末端。两轨共享 226 个预设配对。Codex 的 `codex-review-1` 另有定义和经审查的研究映射。 [历史 A 树](../../../02_taxonomy/phase_03/baseline/taxonomy_a.json) · [历史 E 树](../../../02_taxonomy/phase_03/baseline/taxonomy_e.json) · [独立审查成果](../../../02_taxonomy/phase_03/README.md) |
| `m1-draft.1` | A 有 312 个节点、224 个末端，E 有 334 个节点、223 个末端。两份方向 CSV 均有 227 行，对应同一组候选配对。642 个旧路径都有候选迁移记录，其中 8 项须以具体资产重判。 [候选树](../../../02_taxonomy/m1/candidate_nodes.json) · [A 到 E](../../../02_taxonomy/m1/a_to_e.csv) · [E 到 A](../../../02_taxonomy/m1/e_to_a.csv) · [路径历史](../../../02_taxonomy/m1/node_history.json) |
| Phase 07-A `0.1.0` | 原研究 Schema 含 6 类记录。历史归档 `1.0.0` 和公开仓库版 `1.0.1-public` 是归档及仓库整理版本，后者的数据集 Schema 仍为 `0.1.0`。 [数据集 Schema](../../../01_research/phase_07a/phase07a_v0.1.0/dataset.schema.json) · [原机器字典](../../../01_research/phase_07a/phase07a_v0.1.0/common_metadata_dictionary.json) · [版次来源](../../../01_research/phase_07a/history/archive_provenance.json) |
| 数据集候选 `0.2.0-m1` | 以候选数据集 Schema 和分类字段增量组成候选合同。五种伴随记录仍用 `0.1.0`，索引含每种记录的准确源路径。候选、历史与参见字段分别登记。正式分类注册表采用契约版本 `1`，本提交中有 0 条正式发布记录。 [候选 Schema](../../../01_research/phase_07a/m1/dataset.schema.json) · [字段增量](../../../01_research/phase_07a/m1/field_dictionary_update/classification_field_dictionary.json) · [空发布注册表](../../../04_standards/m1/formal_classification_registry.json) |
| 可选运行绑定 `0.1.0-draft` | 两个附表 Schema 为候选运行绑定与独立清单，适用于单独的研究元数据复核。默认核心校验不要求此附表。 [绑定 Schema](../../../11_validation/audit_reports/run_bindings_next/run_bindings.schema.json) · [独立目录 Schema](../../../01_research/phase_07a/m1/run_binding_catalog.schema.json) |

## 实际复跑

- 三份树快照均已按拓扑验证器重算。九项合成异常被拒绝，旧路径与候选目标的完整性检查通过。原拓扑回执和本次标准输出逐字节相符。 [拓扑核验](../../../11_validation/audit_reports/taxonomy_topology_audit_next/verification.json)
- 机器字典验证器重查了 10 份 JSON Schema、71 个引用位置和原字典的 392 个字段路径。实际输出候选合成字典有 419 个字段路径，输出摘要与既有回执一致。原版用例 35/35，M1 迁移到候选数据集版本的用例 35/35，候选分类用例 17/17。可选运行绑定草案和接入用例分别 19/19、23/23。 [字典与 Schema 核验](../../../11_validation/audit_reports/machine_dictionary_release_next/verification.json)

从仓库根目录运行。需 Python 3、`jsonschema`、`referencing`，以及可读取的固定 Git 提交。复跑核对既有工程依赖与固定提交一致。两条命令均只读仓库，机器成果继续按索引引用。

```bash
set -o pipefail
preflight_dir=13_deliverables/machine_readable/research_package_preflight
python -B "$preflight_dir/verify.py" --emit-index | cmp "$preflight_dir/index.json" -
python -B "$preflight_dir/verify.py" | cmp "$preflight_dir/verification.json" -
```

正式交付仍需 G2 的科学验收、Phase 06 正式分类号发布登记、正式 Schema 版本与分类注册表的配套验证，并在 Phase 16 发布前核对最终交付内容。本预检只提供当前可复用的研究版本及工程核验。[关卡与交付依赖](../../../08_governance/DELIVERY_ROADMAP.md)
