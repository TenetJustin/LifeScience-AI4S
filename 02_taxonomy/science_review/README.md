# M1 独立科学审查候选层

继承固定的 [m1-draft.1](https://github.com/TenetJustin/LifeScience-AI4S/tree/f0cefa60a968b017950a774f941921c3d1b95649/02_taxonomy/m1) 及 [PR #2 独立审查](https://github.com/TenetJustin/LifeScience-AI4S/pull/2)。

| 文件 | 含义 |
| --- | --- |
| [节点范围提案](proposal_scope.json) | 为 22 个一级节点更正定义等于排除的字段，接收 83 个 E 模板节点的定义与专属纳排。逐条保存前值、建议值和来源评论。 |
| [同级组及继承提案](group_reviews.json) | 接收涉及 199 个标记节点的 90 个父级组，以及涉及 472 个节点的 103 组排除字段建议。标记反映待复核范围。 |
| [映射提案](mapping_proposals.jsonl) | 227 个既有端点对保留原关系，单列两端祖先路径及候选范围。新增放射生物学候选桥接。全部关系待科学复判，自动转换授权为零。 |

映射复核先应用补充裁决，原 227 项包含条件同范围 202、候选较广 10、候选较窄 9、候选重叠 4、未决 2。三个综合辅助类按各轨跨一级判据保留为重叠候选。新增放射生物学第 228 项只含细胞、组织层的直接生物响应。关系适用性还需独立正例、近邻反例、祖先范围及资产发布边界。 [科学审查接收](../../11_validation/audit_reports/governance/README.md)

重建时从 GitHub PR #2 获取评论 JSON，运行 `python -B 09_scripts/governance/import_m1_science.py PR2_COMMENTS.json`。原始评论号和正文摘要可按 [证据登记](../../07_evidence/governance/m1_science_intake.json) 对照。历史分类和研究资产保存在原路径。

S04、S05、S06、S18 与 6 个专业案例通过联合预览，逐条回放固定层字段并报告受影响祖先范围。正式路径条件继续按 G2 科学验收。 [候选边界预览](combined_scoped_preview/README.md)

S13 续批加入联合预览，复核 RDF 表示下的受控术语、目录互操作、科学事实和治理评测四类内容。映射第 224 条仍候选部分重叠，实际同范围待证。 [S13 复判与原证](g2_batch12/README.md) · [合并复跑](combined_scoped_preview/verification_through12.json)

S14 加入自然物候与局部器官形成的独立证据。与 S10 重叠的三个候选字段已登记各原值及联合修订，保留关卡待审。 [S14 复判](g2_batch14/README.md) · [对账](combined_scoped_preview/reconciliation_through14.json)

第 224 条独立核对五项发布边界，待证关系继续作为部分重叠候选。新证支持分开检查两轨跨一级覆盖、科学事实关系及实际拆分后的共同用途。节点字段与当前候选预览保持固定。 [第 224 条独立复核](g2_batch17/README.md)
