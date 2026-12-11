# G2 科学验收及后续关卡复核

本次从固定 Git 提交 `a364f96041fac73aa6243c76449e7aaca91ff4a3` 重算当前结论，并加入本轮第 29 批分类复核、第 25 批发行复核和截至第 51 批的范围核验。工程回执、科学复核和关卡决定分别登记。G1 已通过，G2–G5 开放。 [机器回执](verification.json) · [关卡判据](../../../../08_governance/GATE_AUTHORITY.md) · [历史快照](../gate_checkpoint.json)

| G2 工作项 | 本轮可回查的证据 | 下一项验收证据 |
| --- | --- | --- |
| M1-SCI-01 节点范围 | 105 个范围提案、90 个待复核父级组、103 个排除字段建议组。候选联合预览回放涉及 54 个节点，预览中的字段与原候选版本各自可定位。 | 使用可固定发行和反例审查改动及其祖先范围，形成能解释包含关系、相邻分支和交叉入口的独立科学结论。 [范围提案](../../../../02_taxonomy/science_review/proposal_scope.json) · [联合预览](../../../../02_taxonomy/science_review/combined_scoped_preview/verification_with_r01.json) |
| M1-SCI-02 跨轨映射 | 当前登记 228 条，包括 203 项条件同范围、10 项较广、9 项较窄、4 项重叠及 2 项未赋值。自动转换授权为零。独立复核及提案补丁按批次留存。 | 分别验证双轨纳排范围、真实共同发行、单侧反例和父子范围。按同一发行版本登记无法判断的判据。 [映射登记](../../../../02_taxonomy/science_review/mapping_proposals.jsonl) · [第 29 批](../../../../02_taxonomy/science_review/g2_batch29/README.md) |
| M1-SCI-03 真实资产 | 基线 29 组压力案例支持核查资产边界。目录、实际发行、分发组件、权利和科学角色分别核验。 | 先补对结论有决定性影响的同版本证据。四腔心脏历史 v2 仍需对应发布。取得权限之后才可按样本核对实际记录和数据层角色。 [压力案例](../../../../02_taxonomy/m1/stress_review.json) · [批次发行复核](../../g2_asset_identity_batch25/README.md) |
| M1-SCI-04 类型准入 | 698 个 DREQ 保留原始 ID，249 项在基线已有重点来源解释。449 项补证队列累计补齐 240 项，余 209 项，正式准入为零。 | 对每项观察单位、科学内容、独立发布、纳排及替代角色完成科学复判，并登记正式准入决定和可回查版本。 [至第 51 批范围复算](../../g2_scope_coverage_batch51.json) · [DREQ 登记](../../../../01_research/phase_05/specialist/README.md) |

G3 当前只有试点文件定位与文档级核验。正式分类发布条目为零，选定试点缺少已登记的独立验证参照和合规真实检索复验。G4 的目录原型通过 11 个合成浏览器测试，实际资产访问和真实用户会话为零。G5 需要正式 PDF、完整工作簿及跨交付一致性核对。正式交付接收由项目负责人决定。 [试点依据](../../../asset_pilot_precheck_next/README.md) · [原型回执](../../dataset_catalog_prototype_next/verification.json) · [交付打开性](../../release_openability_next/verification.json)

## 复跑

从仓库根目录使用 Python 3 和含固定基线的 Git 仓库。脚本解析固定输入及本轮三份扩展回执，回查候选、工程事实、科学状态、正式发布及类型准入字段。输入位置和 SHA-256 都保存在回执。历史比较可使用 `--mapping-batch 28 --asset-batch 24 --scope-batch 49`，其输入也固定于同一 Git 基线。

```bash
set -o pipefail
review=11_validation/audit_reports/governance/g2_readiness_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
```
