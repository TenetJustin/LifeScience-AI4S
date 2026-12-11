# 蝶类群落论文的样方汇总与矩阵行轴

固定基线 `8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4`。承接 DREQ-0234 对 Dryad 已发布矩阵组件的定位，复查固定版公开说明和相关论文的统计文字。Dryad v1 的 `usageNotes` 仍将交付描述为物种丰度矩阵及关联环境变量，未写明工作簿行键。 [固定版本说明](https://datadryad.org/api/v2/versions/13369) · [前轮矩阵身份核验](../g2_batch60/README.md)

White Rose 机构仓储将 `10.1111/btp.12421` 所附文本标为 Accepted Version。该稿 PDF 第 7 页第 6 行明确说样线按样方汇总，第 8 页第 24 行说明模型纳入调查轮次作为随机截距。论文分析因此有明确的样方内汇总范围，调查轮次进入模型。这两处是已确认的统计语义。 [机构仓储记录](https://eprints.whiterose.ac.uk/id/eprint/129734/) · [开放作者稿](https://eprints.whiterose.ac.uk/id/eprint/129734/1/Norfolk_2017_biotropica_preformatting.pdf)

公开文字未把论文的统计单位与工作簿实际行轴对应。仍需能明确区分样方、样方与调查轮次的组合、或其他汇总单位的出版说明。矩阵的比较分母、去重和零值与缺失语义也仍未证。此前的事件内计数候选范围不扩大，A/E 第 89–91 条关系保持原值。 [结构化复核](review.json)

Wiley 的原刊入口返回 403，以同 DOI 的开放作者稿核验统计文字。检索索引将稿件标为 submittedVersion，版本身份采用实际托管方记录。六项来源响应及五个判断样例通过复跑。原响应哈希有据，仓库未保存整份作者稿，没有读取工作簿、观测数据或位置记录。无正式准入或关卡关闭，G2 保持开放。 [来源回执](source_receipts.json) · [验证结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch61/verify.py | cmp - 02_taxonomy/science_review/g2_batch61/verification.json
```

可另外传入 `--response-dir` 核对原始响应。该模式使用 `pdftotext` 检查已定位的两个统计句。
