# ABS FoR–FORD 六位字段约束导入

`official_crosswalk.py --field-constraints` 读取 ABS 2020-06-30 对照书 `Table 1` 的 E、F 列，并在当前 B 列 FORD 小类区块下分别登记明示纳入或排除。同行 D 列是另一层的组级对应，字段的纳排只以 E、F 的位置为证。独立账本逐条保存原代码、原名称、区块和字段单元格，并分别核查规范化 FoR 2025 与 FORD 2015 的端点。 [字段账本](../../../01_research/classification_standards/normalized/anzsrc_ford_field_constraints.json) · [原表回执](source_receipts.json) · [先前六条控制记录](../authority_mapping_constraints_next/rules.json)

| 实测结果 | 条数 |
| --- | ---: |
| 原表明示纳入 | 139 |
| 原表明示排除 | 28 |
| 两个端点的规范化名称均一致 | 148 |
| 仅在 FoR 一侧名称存在差异 | 11 |
| FoR 一侧在当前版本缺少端点 | 1 |
| 仅在 FORD 一侧名称存在差异 | 7 |

167 条均保留原表证据。450126 的 FoR 当前端点未找到。FORD 3.5 和 4.1 的原表标签与既存标准分别有词形及标点差异，对应 7 条。原表纳排边界只随其来源版本使用。端点同名也只说明本次核验的标签一致。正式映射、逆向等价和项目 A/E 归类依据各自的科学审查。 [导入回执](verification.json)

## 复跑

从仓库根目录运行以下命令。需要 Git 固定对象、Python 3、`openpyxl` 与登记 SHA-256 相符的 ABS 工作簿。公开文档保存在外部证据位置，账本保留来源码、版本与定位。九项合成回归覆盖同行 D 为空、E/F 独立、标题错位、区块重置、相互冲突及原工作簿摘要不匹配等情形。实跑证明旧组级 CSV 和历史审计与固定版本逐字节相同。 [工作簿实际复跑](workbook_replay.json)

```sh
set -o pipefail
audit=11_validation/audit_reports/authority_field_import_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --workbook "$abs_workbook" | cmp - "$audit/workbook_replay.json"
```

要生成字段账本，运行 `python -B 09_scripts/normalizers/official_crosswalk.py --field-constraints --workbook "$abs_workbook"`。省略 `--field-constraints` 仍执行既有组级导入。01.11 的其他权威体系比对继续审查，G2 保持开放。
