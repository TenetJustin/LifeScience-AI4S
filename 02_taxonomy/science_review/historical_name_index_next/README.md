# 03.08 历史词形索引

固定 Git 基线 `6a01d284fbcc287932370aaa5b96f341f60da774`。索引定位 `phase03-v1.0` 的历史名称、现有别名和 `m1-draft.1` 的候选迁移。37 条检索记录覆盖 30 处规范化后仍不同的旧词形、1 处写法变化、4 条既有别名记录，并能回查 8 条多目标迁移。部分记录具有多种检索理由。 [机器索引](index.json) · [复跑回执](verification.json) · [历史名称审查](../../../11_validation/audit_reports/taxonomy_alias_acceptance_next/README.md)

每条结果记有轨道、语言、版本和原字段定位。旧名称原文继续从固定 Git 版本按 JSON Pointer 回查；本索引保存 Unicode NFKC、空白合并和大小写折叠后词形的 SHA-256。查找可同时返回历史词形和当前首选名。对一词多轨或旧路径多目标，保留全部命中与候选迁移。科学语义关系按原证另审。 [历史定义](../../phase_03/review/definitions.json) · [候选迁移表](../../m1/node_history.json) · [候选树](../../m1/candidate_nodes.json)

4 个新增候选节点没有源 `aliases` 字段，索引以缺字段状态记录。已有同形别名仍通过 A/E 多候选回查。03.08 已补齐本轮明确列出的历史词形。正式同义关系和迁移须各自满足科学验收条件。 [同形与历史词形原核验](../../../11_validation/audit_reports/taxonomy_alias_acceptance_next/verification.json)

## 查询与复跑

从仓库根目录运行，需 Python 3 和固定 Git 对象。`--term` 执行规范化精确匹配，`--track` 可选。两个 `cmp` 分别检查生成索引和查找验证回执。

```bash
set -o pipefail
index_dir=02_taxonomy/science_review/historical_name_index_next
python -B "$index_dir/lookup.py" --build | cmp - "$index_dir/index.json"
python -B "$index_dir/lookup.py" --verify | cmp - "$index_dir/verification.json"
python -B "$index_dir/lookup.py" --term 'Taxonomy and Systematics'
```
