# 仓库复验中的 ABS 字段约束检查

仓库验证器现会读取 167 条 ABS 六位字段约束，逐项复核来源工作簿的登记哈希、FOR 与 FORD 代码、B 区块与 E/F 原列、记录唯一性及两个当前规范化端点。无法找到的端点保留缺失状态，原标签差异保留差异状态。最终以完整工作簿回放的文件哈希核对当前账本。普通 `--repository` 运行即可覆盖这些检查。 [机器账本](../../../01_research/classification_standards/normalized/anzsrc_ford_field_constraints.json) · [原工作簿回放](../authority_field_import_next/workbook_replay.json)

现有账本实际通过 139 条原表纳入和 28 条排除。九项负例确认，改写纳排、重复关系、伪造旧版端点、猜补缺失科目、抹平原名差异、提升为等价、更换来源哈希、删除行并改计数及改换来源区块均会失败。验证只确认原表约束的工程完整性。标准间语义关系和项目双轨科学准入各自单列。 [负例回执](verification.json)

## 复跑

```sh
set -o pipefail
audit=11_validation/audit_reports/authority_field_repository_gate_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B 09_scripts/validators/verify.py --repository
```
