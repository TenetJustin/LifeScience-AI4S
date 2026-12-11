# 数量规模的精确值与计量对象回归

固定基线 `fc99630987634cde8421dadf2c292d9a768bb81d`。阶段 14.21 延续 P14-R13，修复已显式启用的 M1 研究数量校验。数据范围只涉及结构化元数据中的 `scale`，Schema、默认入口及原版本资料保持原案。 [原单位审查](../field_schema_audit_next/README.md) · [既有修复](../quantity_repair_candidate_next/README.md)

原生验证读取浮点数时，`-1e-400` 可能变成零，`1.00000000000000000001` 可能变成整数。新校验用原 JSON 的精确十进制值判定非负及实际计数的整数性。估计计数可保留非负分数，精确字节清单仍按单位换算后的字节数判定。旧历史证据保留原始字节和复跑方式。 [正反例](cases.json) · [执行回执](verification.json)

对账 Schema 的全部规模指标。观察数、特征数和时间点数分别登记为项目计数对象，属于不同计量语义。未知单位继续待证。语义校验仍为显式启用的候选，真实资产、专业单位词表和发布准入待独立核验。

15 项合成场景在 `internal` 与 `release` 共 30 次对照。全部验证默认输出与固定基线一致，另可复跑前一轮 80 项既有用例。使用仓库既有 `jsonschema` 和 `referencing`。

```sh
set -o pipefail
report_dir=11_validation/audit_reports/quantity_scale_precision_next
python -B "$report_dir/verify.py" | cmp "$report_dir/verification.json" -
```
