# 07.05 专业元数据属性候选设计

固定 Git 基线 `694aa11a86a319f550584f50fcf20ff43b0c8589`。从 07.03 的版本化证据导出三个候选剖面，覆盖宏观生态出现记录、非敏感公开汇总统计和科学资料固定发行。剖面版本为 `0.1.0-draft`。各条件适用于本轮样本；正式 07.05 保持部分完成，G2 开放。[候选 Schema](profiles.schema.json) · [规则与源证依据](basis.json) · [实测回执](verification.json) · [07.03 字段映射](../professional_metadata_standards_next/field_matching.json)

## 专业字段与适用条件

| 剖面 | 必需属性与适用范围 |
| --- | --- |
| 生态出现记录 | 记录标识、分类身份及其权威版本、状态与原证标识及定位必需。已检出和未检出均绑定实际调查的事件、日期范围、覆盖及协议，保留源状态字面。明确未检出还须提供受调查分类与调查努力的证据，受调查分类必须与其声称相符。未报告、调查范围不明或记录待核可以保留为 `unknown` 并说明原因。TDWG 原字面 `notDetected` 明确映射为项目 `not_detected`，不能把单次未检出推成真实缺席。 [Darwin Core 字段核验](../professional_metadata_standards_next/README.md) · [自然出现与调查范围原证](../../../02_taxonomy/science_review/g2_batch23/README.md) |
| 公开汇总统计 | 记录指标、计量方式、分子单位、人群范围和观察期、源定位；出版日独立保存。护理事件、家庭回答和住民或注册人群等口径分别保留。发布计数不要求凭空补分母；率必须明确分母状态。已知分母需保存正分母值、单位、人群、参考期和适用性证据。若采用更早一期人口数据，只有发行方明确说明其适用时才使用 `explicit_publisher_method`。缺报或被抑制的分母留待证。标准化率另需已定位的标准人群和方法证据。剖面保存汇总元数据，无患者或样本级数值。 [公开统计量原证](../../../02_taxonomy/science_review/g2_batch35/README.md) · [发病、患病和登记分母对照](../../../02_taxonomy/science_review/g2_batch36/README.md) |
| 固定发行 | 固定发行标识、出处、分发组件、入口类型及 URL，和用途权利的独立作用域必需。源未提供版本标签时继续缺省，元数据包键及概念标识保留原角色。访问观察可另记组件、时点、方法、结果和出处。HEAD 可支持响应头见证。权利须绑定同一发行、同一组件和明确用途，权利待核、权利冲突与访问受限分别登记。此剖面只记录权利证据状态，动作审批继续走既有治理流程。 [DataCite、EML、DCAT 字段核验](../professional_metadata_standards_next/README.md) · [已核发行及授权范围](../rights_scope_independent_next/README.md) · [11.13 完整用途依据](../compliance_checklist_next/README.md) |

候选剖面单独保存，不向 M1 严格对象加入未经审查的新字段。生态检测状态和事件号可按当前关系 Schema 提供对应值；公开汇总的结构化分母仍留候选。归档版和公开仓库版的历史记录不变，正式专业 Schema 及迁移须待各类型确认后安排。[候选数据集 Schema](../../../01_research/phase_07a/m1/dataset.schema.json) · [原元数据版本说明](../../../01_research/phase_07a/m1/metadata-version.json)

## 实际复跑

执行了 25 个合成案例，7 个达到候选元数据复核条件，13 个未通过结构或字段一致性，5 个保留待证。正例包括具备调查覆盖与努力的未检出、有发行方方法支持的更早分母参考期，以及省略版签但发行身份明确的记录。反例包括调查事件缺失、分类覆盖错配、分母时段和人口范围冲突、标准化依据缺失、错发行或错组件的权利及用元数据访问声称取得响应头。待证例保留未报告出现、被抑制的分母、已知 HEAD 但无适用授权，以及受限访问等状态。已重跑 07.03 原脚本，输出和仓库原回执逐字节一致。[逐案结果](verification.json)

当前检查可验证结构、局部一致性及文档中明示的限制。规范原件和真实数据未重新获取，未运行真实专业实例或批量转换。完整专属属性及正式标准适配仍需依据实际确认的数据类型、合法样本和独立科学审查。[项目总计划](../../../MASTER_PLAN.md)

## 复跑

从仓库根目录执行。需 Python 3、`jsonschema`、`referencing`、Git 与固定提交对象。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/professional_metadata_profiles_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

也可用 `python -B "$audit_dir/verify.py" --input <本地安全元数据.json>` 检查一个明确提供的候选对象。程序只读取指定本地元数据，输出元数据复核状态，无批准或网络调用。[复跑脚本](verify.py)
