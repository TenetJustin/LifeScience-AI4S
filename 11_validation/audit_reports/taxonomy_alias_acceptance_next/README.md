# 03.08 学科别名、历史名称及同义词映射独立复核

固定 Git 基线 `7a1759e7131953540e0ce4be7e1f23078ebbac43`。原任务要求建立学科别名、历史名称及同义词映射。现有文件支持部分旧名回查和版本迁移定位，尚缺逐词关系判定、同名冲突界定和证据完备的同义词记录。建议 03.08 保持部分完成，G2 保持开放。[原执行记录](../../../12_logs/codex_execution/phase_03/03.08.md) · [机器回执](verification.json) · [名称沿革定位](history_name_lineage.json)

## 全量记录核对

| 口径 | Phase 03 定义库 | M1 候选树 |
| --- | ---: | ---: |
| 含中英文首选名节点 | 642（A310/E332） | 646（A312/E334） |
| 含 `aliases` 字段 | 642 | 642 |
| 有至少一条别名的节点 | 2 | 2 |
| 实际别名记录 / 规范化词形 | 4 / 2 | 4 / 2 |
| 中文／英文首选名跨轨同形词数 | 213 / 219 | 213 / 218 |

两条中文记录及两条英文记录均逐项追溯到 A/E 交接文件内相应的 `original_name_zh/en`。源 JSON 与边界修订 CSV 的 SHA-256 均和登记相符。归属及语言取自原字段和节点所在轨道，当前 `aliases` 本身仅保存字符串。4 个新增候选节点的此字段缺失。字段为空和已有证据证明无可用别名的状态未区分，因而不能按字段覆盖直接验收同义词成果。[交接证据登记](../../../07_evidence/phase_03/registry.json) · [定义库](../../../02_taxonomy/phase_03/review/definitions.json) · [M1 候选](../../../02_taxonomy/m1/candidate_nodes.json)

按 Unicode NFKC、空白合并和大小写折叠检查精确同形。当前两个旧名词形都指向 `A05.02.03` 和 `E01.07.04.03`，未见轨内旧名冲突，也没有旧名与另一节点首选名发生同形。当前跨轨映射对这两个节点仍为 `hold`，S04 对研究范围的分歧另有记录。首选名中有一组轨内英文同形记录，父子 ID 为 `E01.10.03` 和 `E01.10.03.01`；只登记检索冲突，未据首选名判定概念等价。[科学冲突](../../../02_taxonomy/phase_03/review/conflict_register.json) · [M1 跨轨映射](../../../02_taxonomy/m1/crosswalk.json)

642 条历史节点路径可定位，包括 8 条多目标迁移。保留原 ID 的节点中，18 个节点有 31 处原始标签变化，其中 1 处仅为规范化可吸收的写法差异。旧树有各语言历史首选名，M1 的 `aliases` 没有收录这 30 个经规范化仍有变化的旧词形。当前迁移保存的是路径及候选目标，不能用旧路径核对仅英文发生变化的名称，也不足以承诺旧名称和每个迁移目标的科学范围相同。[名称沿革定位](history_name_lineage.json) · [路径迁移原账](../../../02_taxonomy/m1/node_history.json)

## 公开安全术语对照

- `Taxonomy and Systematics` 是 `A06.01` 与 `E02.01.01` 的英文同形入口，两个中文标题不同。现有末端跨轨表也没有这对父节点的记录。保留双轨检索及版本归属。
- `Landscape and spatial ecology` 对应 `A06.04.04` 和 `E02.03.01.04`。候选表保留 `equivalent` 研究值，已有独立复核限于局部条件相同。两个英文首选名一致并未消除该范围限制。[第 98 条科学复核](../../../02_taxonomy/science_review/g2_batch21/README.md)
- ANZSRC 2020 FOR 3103 的官方表定位为 `Ecology`，已登记为 `A06.04.04` 的相关上位背景，不能据此把较宽学科名收作该子节点的同义词。此次只核查仓库中的版本、来源和定位，未重新取外部表。[原证登记](../../../07_evidence/evidence_registry.json) · [候选标准表](../../../02_taxonomy/m1/authority_audit.json)

## 验收结论与复跑

当前可验收的是原名保存、四条旧名对交接原件的可追溯性、版本内首选名及同形冲突核对。还需为有证据的替代名称登记语言、版本区间、归属及词条级原证，明确旧名、规范化变体、真同义、相关或歧义入口的关系，并独立裁决发生范围变化或拆分的条目。缺证保持待核，无需要求每个节点凑足别名。

离线解析了交互树 HTML 的嵌入数据，642 个节点与定义库的中英文和别名逐项一致。合成检查验证同形返回多个所有者、规范化搜索词和研究代码分离。本轮核验数据绑定，未执行浏览器用户测试。所有成果仅写本审查目录。[交互树文件](../../../10_prototype/taxonomy_explorer/index.html) · [执行回执](verification.json)

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/taxonomy_alias_acceptance_next
python -B "$audit_dir/verify.py" --lineage | cmp "$audit_dir/history_name_lineage.json" -
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

需 Python 3.9 或以上、Git 和固定提交对象。机器沿革文件保留源 JSON Pointer 和术语规范化摘要，供回查，不复制术语正文。[独立脚本](verify.py)
