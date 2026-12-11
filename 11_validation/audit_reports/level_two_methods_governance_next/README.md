# A10.06 / E06.04 知识表示与数据治理范围

固定基线为 `a7e434fe8f1184a7651a98f993ca2a2826a3c628`，候选版本为 `m1-draft.1`。两处二级节点均为开放范围。核查的依据是实际交付是否以表示、元数据标准或治理方法为主要科学对象，以及具体材料在该交付中充当规范、评价、内容或记录。两轨的历史条件关系第 221、222 条和第 223 条的候选重叠保持原值。[机器可读裁决](review.json) · [现有节点](../../../02_taxonomy/m1/candidate_nodes.json) · [跨轨关系及状态](../../../02_taxonomy/m1/crosswalk.json)

| 角色及固定范围 | 可证内容与边界 |
| --- | --- |
| W3C SHACL 正式推荐标准，2017-07-20 | 该规范定义对照条件核验 RDF 数据图并生成验证报告。规范、用来表达限制的图和被核验的科学内容要分别定位。报告符合约束只证明相应表示要求得到处理，科学内容和治理效果仍需其他实证。[SHACL 正式原文](https://www.w3.org/TR/2017/REC-shacl-20170720/) |
| SHACL 实施测试与报告，W3C 推荐标准直接链接 | 官方公开页列出预期报告和实施方提交的测试结果，可核验其实际评价角色。出版页无明确报告版本字符串，保存当次摘要。证据范围限于实现符合性，不能据此证明本项目已执行测试或特定生命科学资源有科学效度。[实现报告](https://w3c.github.io/data-shapes/data-shapes-test-suite/) |
| RDA FAIR Data Maturity Model，DOI 10.15497/rda00050，2020-06-25 | DataCite 登记为推荐文件，版字段是 `1`，发行页的版本写作 `1.0`，均与同一 DOI 对账。指标、优先级和指南提供评价依据，具体资产的检查结果、权限、科学质量和复用仍需分别定证。[RDA DOI 记录](https://api.datacite.org/dois/10.15497/rda00050) · [发布者版次记录](https://zenodo.org/records/3909563) |
| 被描述的科学内容和例行工作流 | SR Legacy 2018-04 主要交付食品成分，元数据描述和来源只支持理解原研究对象。Workflow Run RO-Crate 0.6 规定工作流参数和执行角色的描述。只有常规计划、流水或单一对象的符合性收据时，先保存其上下文，单独的方法或治理评价仍待证。[SR Legacy 发行复核](../g2_asset_identity_batch11/review.json) · [Workflow Run RO-Crate 0.6](https://www.researchobject.org/workflow-run-crate/profiles/0.6/workflow_run_crate/) |

如果实际同版交付同时含有正式方法定义和独立评价，按已定位角色复核可否分别编目。无法说明主次或组件边界时保留竞争。A10.06.03 与 E06.04.02 可在评价类交付有局部交集，但一个政策文本、实例校验收据或科学领域的知识数据不会仅凭治理或表示标签进入该交集。此处只支持局部边界关系，二级整体的分轨科学签核继续待证。[候选判据及复跑条目](review.json)

## 实际执行

四个正式文档或版本回执已固定。猜测的 W3C 报告路径返回 404，后续使用推荐标准原有链接定位实际报告。尝试的 NIST 相邻 DOI 返回 HTTP 403，未纳入裁决。5 个公开案例与 14 个影子案例通过离线复跑。未读取研究数据、工作流日志实例、测试用例文件或模型代码，未执行外部测试。G2 维持开放。[出处回执](source_receipts.json) · [定点获取脚本](capture_method_scope.py) · [实际验证结果](verification.json)

从仓库根目录复跑以下命令。

```bash
set -o pipefail
python -B 11_validation/audit_reports/level_two_methods_governance_next/verify.py \
  | cmp - 11_validation/audit_reports/level_two_methods_governance_next/verification.json
```
