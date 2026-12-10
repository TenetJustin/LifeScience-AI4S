# AI-ready 数据加工记录的来源追踪 · 12.13

以 `325ca9c` 为基线建立加工输入、活动、产物和记录级源指针的追溯。主线接入候选元数据流程，复用 07.13 的固定发行及独立清单思路和 11.11 的文件级身份要求。 [运行绑定入口](../run_bindings_integration_next/README.md) · [Phase 12 上游溯源设计](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

| 元素 | 需要保留的范围 |
| --- | --- |
| 原始资产或观测 | 固定资产 ID、发行、具体文件、字节摘要及原始观测指针。实例的同文件不同表行属于不同观测定位。摘要和指针必须属于同一固定对象的独立清单。 |
| 加工活动 | 标识、责任主体、程序版本、配置摘要、发生时间、逐项使用与生成关系。缺失输入、无法定位的版本、无生产者或异常循环进入待查。 |
| 派生产物或记录 | 标识、粒度和内容摘要，指向唯一生产活动。聚合或配对完整保存上游输入的多对一关系与生成过程，父级文档和逐记录原证分别保存。 |
| 审查和更新 | 保留异动后的版本及可查的旧衍生关系。父源撤回、引用失效、许可或摘要变化时重新审查受影响的产物和任务，权限与血缘各走证据关系。 |

W3C PROV-O 和 PROV-DM 定义 `used`、`wasGeneratedBy`、`wasDerivedFrom` 等原语。Workflow Run RO-Crate 0.5 描述运行步骤的实际输入与结果。RFC 6901 提供 JSON 产物的记录内指针。项目包装采用固定 ID、对象摘要、来源指针和活动版本，不把文件引用当作对象身份的独立证明。 [PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/) · [PROV-DM](https://www.w3.org/TR/2013/REC-prov-dm-20130430/) · [RO-Crate 0.5](https://www.researchobject.org/workflow-run-crate/profiles/0.5/provenance_run_crate/) · [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html)

复跑实际执行两行虚构气温的单位转换和平均值。输出 10.00、12.00 和 11.00，平均值可追到两个固定源记录；复验拒绝同字节错版本、错行、摘要冲突、悬空输入、活动循环、重复生产者、缺配置及未绑定产物八项反例。该合成链用于验收溯源方法，不涉及真实载荷及法律使用权。 [官方来源](source_receipts.json) · [计算与否定例](verification.json)

```sh
python -B 11_validation/audit_reports/processing_lineage_next/verify.py | cmp - 11_validation/audit_reports/processing_lineage_next/verification.json
```
