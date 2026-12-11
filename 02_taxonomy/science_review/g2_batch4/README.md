# G2 复判 · 独立工程细胞与组织工程

基线为 `aae7ddccefa09fd6509d5b6799dbdd9d2fda89bb`，候选树版本为 `m1-draft.1`。本批复核 Phase 03 冲突 S09 和 SCI-02 第 197 条跨轨映射。 [既有迁移](../../m1/node_history.json) · [既有审查矩阵](../mapping_proposals.jsonl)

| 对象 | 复判 |
| --- | --- |
| S09 原父子包含冲突 | 在 M1 候选树中，原 `E05.03.01.01` 已重挂到 `E05.02.03`，迁移索引保留旧路径。组织或类器官的评价单位是整体构建体时走组织路径。现有 E05.03.01 与下一层唯一叶的范围近同，进一步细分或合并仍须科学审查。 |
| 第 197 条 | `A09.04.01` 和 `E05.02.03` 的共同范围限独立交付且可独立解释的工程细胞直接评价，保持条件候选。仍需绑定一个独立发布的工程细胞功能资产正例。 |
| A09.03.02 的残余竞争 | 现有叶定义宽于 A09.03 的代谢、生产目标范围，脱离祖先读取时容易和 A09.04.01 重叠。建议把父级的目标条件写进叶定义，保留四个既有节点及路径，随后复判第 195 条。 [逐条复判](review.json) |

原论文对人源软骨构建体报告组织学和力学结果，支持组织路径。EMA MACI 的历史 EPAR 主研究报告患者疼痛和膝功能，支持患者结局与组织或细胞工程结果分开。两项都作为原始研究或监管结果复判，均未取得独立研究数据集。EMA 现行页面标明该欧盟上市许可于 2018 年届满。 [论文摘要及数据可用性](https://doi.org/10.1186/s13018-025-05604-7) · [EMA 主研究摘要，第 2 页](https://www.ema.europa.eu/en/documents/overview/maci-epar-summary-public_en.pdf) · [EMA 产品历史](https://www.ema.europa.eu/en/medicines/human/EPAR/maci)

MeSH 2026 的 Tissue Engineering 定义是组织工程术语锚点。NSFC 2026 的 C10 同时覆盖生物材料、成像与组织工程，支持领域定位。美国 21 CFR § 600.3(s) 中的效价可由适当实验室检测或受控临床数据表征，因此单凭效价一词无法确定科学观测单位。三套来源各自承担范围参考，A/E 关系仍按实际交付裁决。 [MeSH 描述符](https://id.nlm.nih.gov/mesh/2026/D023822.json) · [NSFC C10 原图](https://www.nsfc.gov.cn/u/cms/www/202601/16171425o8u5.jpg) · [eCFR 效价定义](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-F/part-600/subpart-A/section-600.3)

从仓库根目录运行 `python -B 02_taxonomy/science_review/g2_batch4/verify.py`。程序复核历史和候选路径、权威原证索引、映射保留状态及五项边界案例。两项原证和三项合成夹具分别计数。联网原证由发布方 URL、内容摘要和取证时间定位。 [原证回执](source_receipts.json) · [实际复验日志](verification.json)

本批保持 G2 开放，修订提案和候选树分开保存。
