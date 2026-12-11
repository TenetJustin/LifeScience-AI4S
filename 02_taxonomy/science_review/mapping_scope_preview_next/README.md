# A/E 映射条件联合预览

以固定提交 96996f798fe87b2084173d50d47d2631647c6aa2 的 m1-draft.1 为基线，共回放 19 条映射条件和两处景观与空间生态候选节点的 6 个定义与纳排字段。制成可读取的双向记录，保留修改前值、提案原件、各批验证回执、每轨的祖先路径和仍缺依据。其余 209 条映射继续从固定基线查看。 [机器预览](preview.json) · [验证回执](verification.json) · [固定基线的映射登记](../mapping_proposals.jsonl)

第 84 条保留 A 向 E 较窄和 E 向 A 较广候选。第 98 条将两轨景观条件与两个候选节点一起回放。第 62 条另附发行复判中已知的证据边界，灰雁叫声论文补充发行的外层清单为一件 Word 文档，独立录音与同个体配对仍待证。第 136 条保留医疗活动、可及性和死亡结局的单位差异及配对缺口。 [第 84 条原复核](../g2_batch28/README.md) · [第 98 条原复核](../g2_batch21/README.md) · [灰雁发行复核](../../../11_validation/audit_reports/g2_asset_identity_batch31/README.md) · [第 136 条原复核](../g2_batch35/README.md)

本次覆盖第 17–19、21–35 批的范围提案。第 20 批 R01 与 S13 的历史联合预览继续单独保留。批次原件、固定基线、正式编码和科研验证保持原记录。结构回放可检验原值、端点与路径完整性。祖先科学包含、影响相邻资产的实际范围以及 G2 签核继续按已有标准复核。 [R01 历史联合预览](../combined_scoped_preview/verification_with_r01.json)

18 个纳入批次及灰雁发行复判均已逐批复跑，输出与各自保存的回执一致。从仓库根目录执行下列命令，可复跑联合预览和四项负例。已保存记录用于比对，输出的预览不用于自动跨轨转换。

    set -o pipefail
    audit=02_taxonomy/science_review/mapping_scope_preview_next
    python -B "$audit/verify.py" | cmp - "$audit/verification.json"
    python -B "$audit/verify.py" --preview | cmp - "$audit/preview.json"
