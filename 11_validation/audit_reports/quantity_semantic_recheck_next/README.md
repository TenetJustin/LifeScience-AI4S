# P14-R13 数量语义独立回归

在固定基线 `21890db6a9d2ee24143896adfbdd0717abe16a60` 上，对照历史 M1 原生验证与新增 `--quantity-context` 入口。40 个合成场景分别运行内部和发布剖面，80 项断言通过。更新后的默认模式在这 80 次对照中的完整 JSON 输出和退出码均与固定基线一致。11 个历史漏检均在两个剖面命中预期诊断。 [原字段复核](../field_schema_audit_next/README.md) · [权威计量依据](../field_schema_audit_next/source_receipts.json) · [修复登记](../repair_intake_next/README.md) · [最终回执](verification.json)

| 验证内容 | 独立实测 |
| --- | --- |
| U01 与 U04 的单位及计量对象 | 拦截字节使用米、记录数使用文件数，以及精确清单中的小数字节。无法解释的来源单位继续待证。`0.5 KiB` 的基单位结果为整数，合成正例通过。固定指标的量纲无法通过附表重新指定。 |
| U02 的量纲与换算 | 合法 SI 长度、IEC 容量和绝对温度偏移均通过；错量纲、错换算倍数、十进制与二进制混用、漏计温度偏移均阻断。实际检查了跨 `2^53` 的整数、原始 JSON 的最末数位、超过常用 `Decimal` 默认有效位数的长小数及可处理指数。 |
| U03 的区间 | 同量纲的不同尺度可用。缺量纲来源、缺置信水平保持待证，量纲冲突和精确倒置阻断。只有区间的合法记录会核对区间并通过；该形态即使没有点估计，缺置信水平时也进入待证。 |
| 结构及精确证据 | 日期保留原时间约束，合法闰日和明确时区可用。非法日期、不带时区的日期、布尔和文本形式的数量字段继续被原生约束拒绝。作为原始证据的布尔或数字文本不获数量通过。已核验的目标值与证据值发生最末位差异时，即使两边未附额外单位标签，可选审计也能发现冲突。 |
| 作用范围与退出码 | 通过的数量例仅给出 `bounded_check_passed`。无数量的合成题录为 `not_applicable`。待证与阻断均用非零退出码。原生失败时数量审核标记为 `not_checked`；候选入口全程报告 `formal_adoption: false`。 |

首轮回归发现，仅含区间的记录被误判为不适用，且无额外单位标签的已核数值证据可能漏掉精确数位差异。主线修复后，两处均完成正反例复查。本轮也修正了对原始布尔证据的测试预期，明确待证与阻断都能防止将其按数值换算通过。 [首轮观察](initial_observations.json)

## 复跑与验收口径

[`cases.json`](cases.json) 保留输入的精确十进制表示和预期结果。[`verify.py`](verify.py) 从固定提交在临时目录展开原生验证所需文件，再调用历史和候选 CLI。最终回执保存历史和候选程序摘要、合成载荷及附表摘要、影响范围、退出码和实际诊断。复跑使用本地 Python、`jsonschema`、`referencing` 及 Git，只读当前工作区。

```bash
set -o pipefail
report_dir=11_validation/audit_reports/quantity_semantic_recheck_next
python -B "$report_dir/verify.py" --candidate-ref c72b4a9adca94504c29cc4ef2cc481d89ecc9165 \
  | cmp "$report_dir/verification.json" -
```

建议按 P14-R13 的代表性候选工程修复范围验收。正式专业单位词表、领域计量剖面、真实数据核验及 G2 仍需独立验收。没有读取真实资产载荷、部署服务或批准关卡。

省略 `--candidate-ref` 可将原有用例复跑于当前程序。后续精确规模范围另存原样例和结果。 [规模精度回归](../quantity_scale_precision_next/README.md)
