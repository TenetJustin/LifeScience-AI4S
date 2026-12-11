# 05.10 文献、数据发行和候选范围关系复核

以固定提交 `9a815858aaa8d81b9b147bb6d9b4c5402e891561` 的公开题录、发布方回执和逐项审查为原证。复核五组材料中的 11 条有类型关系，原证字段、关系方向及可支持的结论在回执中分别登记。正式类型准入为零。 [机器回执](verification.json) · [独立科学验收要求](../governance/g2_readiness_next/README.md)

| 证据用途 | 可复核结论与范围 |
| --- | --- |
| 同一发行可供多次审查 | Salish 的两份审查基于同一版本与 DOI。恢复主题和环境关联主题可各自引用这一发行，资产身份只记一次，主归仍保留竞争。 [环境关联](../../../02_taxonomy/science_review/g2_batch25/README.md) · [自然恢复](../../../02_taxonomy/science_review/g2_batch26/README.md) |
| 合集与论文 | PANGAEA 的三个成员分别登记 `IsPartOf`，合集与论文登记 `IsSupplementTo`。计数、百分比和定年的共同背景可复用，真实记录对应还需样本键、观察窗和实测字段。 [合集与发行复核](../g2_asset_identity_batch26/README.md) |
| 双向引用 | USGS 数据与论文的 DOI 引用可以从两方登记核对。论文的记录类别可用于说明数据角色，具体文件清单及复用权限仍待定。 [河流代谢发行复核](../g2_asset_identity_batch28/README.md) |
| 附档支持候选范围 | 田块观察论文与它的 Figshare 附档各有 DOI。论文和发布方清单支持候选单位和研究范围，附档中的具体配对与原始测量仍待行级核验。 [田块观察范围](../../../01_research/phase_05/specialist_batch48/README.md) |
| 发行与专业需求的联系 | 野生鸟类观察的 Dryad v3 与具体 DREQ 关联，支持目录已定位的社会亲代记录范围。遗传关系需单列实际证据。 [社会亲代范围](../../../01_research/phase_05/specialist_batch58/README.md) |

四个离线合成对照检查共同论文或合集、不同单位、不同发行和已证记录关联的判据。本轮复用原证的成果限于可回查文献、发布和候选范围，实际记录级关联验收为零。05.10 登记为部分完成，继续按领域补齐知识主张及其可回查证据。 [Phase 05 登记](../../../01_research/phase_05/specialist/README.md)

```bash
set -o pipefail
review=11_validation/audit_reports/phase05_evidence_roles_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
```
