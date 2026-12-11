# 11.09 开放与受控访问数据治理设计

以 `763ad1a7f47398a0f6e035f47cd6ad86e6fc9dd7` 为基线，建议验收主计划 **11.09 的制度设计**。以开放生态产品及受控临床资源的公开目录和条款为依据，建立独立的访问、用途及输出审批状态。 [主计划](../../../MASTER_PLAN.md) · [机器规则](policy.json) · [官方回执](source_receipts.json)

| 实例 | 核实事实与采用边界 |
| --- | --- |
| ESA WorldCover v200 | 发布说明和固定 DOI 同时指向 CC BY 4.0。按实际覆盖材料核对允许的动作、署名、许可及变更标识。数据库权利适用规则另按许可正文。可见目录、标准开放声明、实际字节获取和某一运行的条件检查分开登记。 [ESA 数据访问](https://esa-worldcover.org/en/data-access) · [固定版本 DOI](https://doi.org/10.5281/zenodo.7254221) · [CC BY 4.0 §§2–4](https://creativecommons.org/licenses/by/4.0/legalcode.en) |
| MIMIC-IV v3.1 | 公开目录列明该发行文件要求资质、指定培训和项目 DUA。v3.1 的 DOI 为 `10.13026/kpb9-mt58`，与目录列出的 latest DOI 不同。该页直接链接 DUA 和 License 1.5.0。条款限定科学研究用途、约束共享受限数据访问，并要求在终止后继续履行相关义务。训练或对外输出的适用权利须按动作和范围审查。 [固定目录](https://physionet.org/content/mimiciv/3.1/) · [DUA](https://physionet.org/content/mimiciv/view-dua/3.1/) · [License](https://physionet.org/content/mimiciv/view-license/3.1/) · [公开培训说明](https://physionet.org/about/citi-course/) |

## 审查流程

1. 操作者登记资产、发行、组件、动作、目的、主体、环境、接收方或发布渠道。资产管理员绑定发布者、固定版及该组件的公开目录或载荷访问依据。可见目录、开放载荷、受控载荷及衍生输出各使用其登记通道。
2. 在受控载荷场景独立核对本人和服务的资质、培训及同版项目 DUA，并记录允许目的。资质与 DUA 只覆盖有依据的获取场景。各动作仍需权利审查者依据许可或协议及上游限制登记允许、拒绝、冲突或待证。
3. 原始文件再分发、公开元数据发布、聚合结果、权重等对外动作分别审查精确内容、接收方和渠道。发布衍生材料时按每一项实际输入回查其版本、血缘和适用限制。审核已形成结果的发布时，可单独核对输出和延续义务，不能由发布审核重新取得受控载荷访问。
4. 证据记录核验时点和复核期限。授权或条款本身若有已知的有效期限或终止事件，独立登记生效边界。原版、用途、人员、环境、接收者、证明状态或期限改变时，冻结未被旧决定覆盖的动作，保留既有证据及历史决定。涉及未知、歧义或批准事实不完整时保持待证。
5. 执行人读取与实际工作一致的机构批准，记录所执动作与可定位证据。各证据合成匹配只标记 `matched_for_review`，不生成访问权、许可、输出权或关卡签核。

七份官方公开材料返回 HTTP 200。三条猜测的公开说明地址返回 404，已通过固定目录和官方培训页取得直接对应的合法入口。未打开账户、资质提交或 DUA 签署页面。22 项合成用例复跑通过，覆盖公开元数据与载荷分离、资质及其他服务错配、版本或用途 DUA 冲突、旧培训或 DUA 到期、再分发拒绝、开放许可条件、接收方错配及衍生输出来源待证。 [合成复验](verification.json)

```bash
python -B 11_validation/audit_reports/access_governance_design_next/verify.py | diff -u 11_validation/audit_reports/access_governance_design_next/verification.json -
```

本批未登录、读取任何真实载荷、发送外部通知或变更授权。真实机构审查、执行者身份与外发复核继续在实际获准应用中验证。G2、G3 保持开放。
