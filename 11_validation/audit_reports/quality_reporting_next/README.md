# 11.14 质量评价与异常报告程序

以 `8a3453d30487912f45d4e1ba0f68fdd4d4bcc3a0` 为基线，建议验收主计划 **11.14 的通用报告程序**。工具读取本地合成的检查回执，按固定资产、发行、组件、用途及截止时间，输出规则版本、证据来源、异常级别和覆盖范围。输入证据按元数据记录，程序本身不回查载荷或远程地址。 [主计划](../../../MASTER_PLAN.md) · [报告规则](report_policy.json) · [完整样例输出](sample_report.json)

W3C DQV 用质量测量表达特定指标的定量或定性值，并给出保存测量来源的方式。PROV-O 将记录与生成、使用活动关联。本程序借鉴这些规则，保存检查器版本、回执范围、证据定位及可复核摘要。状态和严重程度采用当前项目的合成检查规则。 [W3C DQV](https://www.w3.org/TR/vocab-dqv/#dqv:QualityMeasurement) · [W3C PROV-O](https://www.w3.org/TR/prov-o/#qualifiedUsage) · [原证回执](source_receipts.json)

| 检查 | 本程序如何汇总 |
| --- | --- |
| 记录异常 11.04 | 保留行、字段和原始异常代码。分开记录计划行数、已查行数、无发现行数和未查行数。缺失、未知、未确认的统计超界和不适用的字段保留判断边界。无分母时保持未知。 |
| 文件完整性 11.10 | 按预定文件清单核对回执。发行错配、明确字节或摘要不符均保留失败。遗漏回执、不完整的实测摘要和不可读对象留待查。 |
| 版本增量 11.11 | 增量报告须绑定固定目标清单摘要及本次覆盖的文件 ID。仅暂存目标的结果需要本次文件核验支持。清单冲突、错版或前代未证分别保存。 |
| 撤回、更正 11.12 | 合并命中登记范围的冻结、警告或待核事件。整版范围值为空，文件组件标识非空，元数据更正使用有效 JSON Pointer。报告目标 `metadata` 收录命中的字段更正，错误范围保留待证。空事件列表只有在声明完成扫描且截止时间与报告一致时才支持本检查通过。 |

四项均有匹配范围、规则版本、非空来源定位及正确的回执摘要，且无未决时，汇总状态可为 `pass`。明确失败返回 `fail`，未决检查返回 `unknown`，逐项状态和证据不丢失。适用性和结果率分开记录，覆盖不足不会提高整体判断。报告的通过只说明所声明的四项合成检查在给定范围通过。

从仓库根目录离线运行。程序仅需 Python 标准库。完整样例输入和输出可逐字节复验。候选入口对失败、未知或无效 JSON 返回非零。

```bash
python -B 11_validation/audit_reports/quality_reporting_next/report.py 11_validation/audit_reports/quality_reporting_next/sample_packet.json
python -B 11_validation/audit_reports/quality_reporting_next/verify.py | diff -u 11_validation/audit_reports/quality_reporting_next/verification.json -
```

27 个合成测试复用四个前置检查器实际生成回执。复验涵盖缺证、旧版本、行覆盖不足、空分母、同长度摘要错配、版本文件清单错配、非法撤回范围、元数据更正与扫描过期。另检查规则键序重排及正常取证、资料不完整和重复 JSON 字段的三个命令行结果。未读取真实或受控资产、改动发布状态或投递通知。真实资产接入、质量阈值、权限状态和是否通过关卡分别登记。 [测试回执](verification.json)
