# 13.05 科学数据资产管理架构

基线为 `03da6c549369b3819bb3fb577b391750a90ea8ac`。本轮设计从证据登记、资产及固定发行写入，到对象级授权、修订、撤回和影响复核的治理流程。13.04 可消费只读状态，目录结构、检索和 API 实现属于各自任务。 [四个基础设施案例](../../../01_research/infrastructure_cases/phase13_case_study/README.md) · [机器可读设计](architecture.json)

```mermaid
flowchart LR
  A[来源记录与证据] --> B[候选登记与独立校验]
  B --> C[资产与固定发行账本]
  D[权限与生命周期决定] --> C
  C --> E[可审查的只读状态]
  C --> F[下游依赖与复核清单]
```

## 写入层次

| 对象 | 写入边界 | 与现有记录的衔接 |
| --- | --- | --- |
| 资产 | 保留内部稳定资产 ID、来源命名空间及原始记录键、维护人和身份依据。来源相同的重复登记进入对账。 | Phase 07-A `dataset.id` 是稳定记录 ID。聚合层对相连发行的资产身份另存关系，薄封装按 `identifiers`、`source` 和证据回指。A/E 各自处理节点归属，共用资产与证据。 [M1 版本与分类契约](../../../01_research/phase_07a/m1/README.md) |
| 固定发行 | 写入经核对的外部发行标识、发布者、版本关系、清单、元数据快照及会影响复现的变更。前代和清单摘要一起固定。当前指针可推进，历史引用原版本可查。 | 发行内容用已有 `version` 与 `distributions`；发行对象账本保存更细的版本范围和变更历史。更新时核对期望前代及操作前修订号，同一事件原样重放只返回既有结果。 [11.11 版本追踪](../release_delta_design_next/README.md) · [DataCite 版本关系](https://support.datacite.org/docs/versioning) · [OCFL 1.1](https://ocfl.io/1.1/spec/#conformance-of-prior-versions) |
| 分发及其组件 | 区分题录入口、发行表示和实际字节对象。独立清单与所获文件核对对象键、资产、发行、字节数及 SHA-256。原始数据、派生数据和外部服务指针分别标注来源。 | `distributions[].key` 表示分发记录，真实组件另存与该分发键的关系。许可和访问状态各自有证据，不把登录、可见性或分发 URI 写成许可。 [11.10 文件校验](../file_integrity_design_next/README.md) · [BagIt 清单](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1.3) · [DCAT 3](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/#Property:distribution_access_rights) |
| 权限及生命周期事件 | 按资产、发行、组件、动作、目的、主体、环境及接收方登记时点和依据。核对许可、实际访问、义务以及适用期限。元数据发布、载荷获取、训练、评测、再分发和输出分别判断。明确拒绝保留在同范围的记录中，调用方没有引用其 ID 时仍参与判断。 | 用 `access_policy_ids` 引用访问及条款记录，`ai_uses` 保留用途陈述。治理决定和范围另存审计记录。配套的 `evidence`、`access_policy` 和 `provenance` 继续使用各自的现有 Schema。 [11.09 治理](../access_governance_design_next/README.md) · [11.13 合规清单](../compliance_checklist_next/README.md) |

Phase 07-A 研究版 `0.1.0`、历史归档 `1.0.0`、公开归档 `1.0.1-public` 和 M1 修订候选 `0.2.0-m1` 各自保留。M1 每轨最多一个正式主分类，正式分类号以适用的注册表和关卡为准。候选、历史和参见记录保留其证据与路径版本。 [Phase 07-A 入口](../../../01_research/phase_07a/README.md) · [M1 字段字典](../../../01_research/phase_07a/m1/field_dictionary_update/README.md)

## 修订、撤回和使用复核

1. 登记者先固定来源与组件的预计身份。拥有本次操作授权的验证者再核对访问事实、元数据或文件字节、摘要和作用域。未获取字节时只提交相应题录及待证状态，复核期间已有发行保留可查引用。
2. 发布者证据支持新发行时，按已核前代提交整个事务。保留旧内容与权限期限。纯元数据勘误保存字段位置、旧快照、新快照及原文依据。二进制或科学内容变动走目标版本及组件登记。
3. 发布者的撤回通知须指向固定发行或组件。暂停所涉载荷的使用，留合法的墓碑、时间、理由及来源。其他组件独立判断。文章更新单独关联文章记录，影响科学结论或资源使用时依相应证据另行复核。 [11.12 生命周期](../withdrawal_correction_design_next/README.md) · [DataCite 墓碑](https://support.datacite.org/docs/tombstone-pages) · [Crossref 更新](https://www.crossref.org/documentation/register-maintain-records/maintaining-your-metadata/registering-updates/)
4. 派生活动保留输入及输出的固定身份、证据定位、程序及配置版本。暂停的输入沿已核派生关系标记下游用途待审。普通引用不触发派生状态。输出审核对每个输入的实际用途和持续义务独立核查。 [12.13 溯源](../processing_lineage_next/README.md) · [W3C PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/#wasDerivedFrom)

## 后续独立验收

工程审查需验证真实写入的原子性、并发重试、崩溃后恢复、旧版引用和按范围撤回后的缓存传播，再对依法获准的组件实测字节恢复及完整性。科学审查须核对资产边界、记录语义、派生关系和适用用途。权利审查核对有效许可、主体及条件。三者各留签名依据，项目关卡单列。后续只读投影至少保留资产、发行、分发、状态、有效期及可公开证据指针，遇到撤回或不一致及时刷新。 [12.11 加工与复跑](../ai_ready_workflow_next/README.md) · [主计划](../../../MASTER_PLAN.md)

## 执行记录与复跑

- [`source_receipts.json`](source_receipts.json) 登记七份官方原证的版本、URL、响应状态、获取时间、SHA-256 和正文位置。另保存固定提交内十二份上游工件的摘要。官方文档均取得 HTTP 200，已核对正文锚点和原始字节摘要。
- [`governance.py`](governance.py) 提供本地纯合成参考实现。内存中的匹配结果只能进入独立审查。 [`verification.json`](verification.json) 保存 48 项检查，覆盖稳定身份、同字节跨发行、过期及冲突权限、原子写入语义、事件重放、元数据局部更正、撤回、墓碑、上游撤回与衍生发布复核。
- 直接复跑现有 M1 验证，原研究与迁移例各 35 项全部通过，17 项分类边界例全部通过。现有 Schema 和 A/E 生效规则沿用原文件。

```bash
set -o pipefail
report_dir=11_validation/audit_reports/scientific_asset_management_next
python -B "$report_dir/verify.py" | cmp "$report_dir/verification.json" -
python -B 01_research/phase_07a/m1/test_classification.py
```

建议按 13.05 的架构设计及合成范围验收。真实载荷读取、访问授权与部署均为 0。实际生产原子性、权利和科学审核仍待正式验证，G2 与 G3 保持开放。
