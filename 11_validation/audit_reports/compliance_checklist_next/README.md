# 数据资产合规准入检查表 · 11.13

基线 `763ad1a`。将 Phase 11 P11-G01 至 G09 中的版本、访问及用途判断落实为待核事项和证据清单。检查表覆盖发布目录元数据、获取数据、训练、评测及发布产物五类动作。输出用于提交审查，实际签核与因果科学结论分别记录。 [原治理研究](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md) · [字段和决定属性](../access_policy_design_next/README.md)

1. 固定资产、发行及组件，分别填写动作、研究目的、负责人、处理环境及接收方。动作范围应随计划流程更新，任何旧许可及范围判定均按实际生效对象核对。
2. 核查发布者权限、条款版本、具体动作、访问条件、隐私和特殊管理适用性。分别登记保存期限、司法辖区、接收方，以及训练、评测或输出的专属检查。正式辖区与监管程序适用性由相应审查主体裁定并给出原证。实际准入另写签核，未知时暂停该用途。
3. 对每个判断保存原始证据与精确定位、同范围复核责任、日期及有效期依据。范围、权利、实际获准资格或有效期变化，保留历史决定并重审。只有隐私和地域接收条件经说明和证据判定不适用时，检查表才接受其不适用状态。
4. 将明确限制和冲突暂停，将缺证、范围错配、到期和重复判定提交复核。可以提交带完整证据的材料供审查，仍需要当期项目决策。

DCAT 3 允许区别描述同一分发的访问权和许可，FAIR 保留元数据可见与数据授权的不同条件。CC BY 4.0 的授权与义务在其实际授权权利及使用行为范围内解释；PhysioNet MIMIC-CXR 2.1.0 显示书目可查和文件需资质及 DUA 可以同时成立。官方信息仅作为规则来源，并未获取受控文件或发起授权申请。 [DCAT 3](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/#Property:distribution_access_rights) · [FAIR](https://www.gofair.foundation/fair-principles) · [CC BY 法律文本](https://creativecommons.org/licenses/by/4.0/legalcode.en) · [PhysioNet 固定发行](https://physionet.org/content/mimic-cxr/2.1.0/)

权利和访问的专项研究提供逐项原证、适用限制及状态示例，审查人员据此填写同动作、同版本证据。 [训练与再分发权利研究](../training_rights_research_next/README.md) · [开放与受控访问治理](../access_governance_design_next/README.md)

检查表保存机器可读动作和证据项。17 个合成用例覆盖错误组件、环境变化、目的变化、接收方变化、期限、无证不适用、许可冲突、元数据到载荷以及从训练到输出的错误继承。复验范围止于资料可提交审查，实际许可、动作批准和关卡签核各自登记。 [检查表](checklist.json) · [原证及未用回执](source_receipts.json) · [合成复验](verification.json)

```sh
python -B 11_validation/audit_reports/compliance_checklist_next/verify.py | cmp - 11_validation/audit_reports/compliance_checklist_next/verification.json
```
