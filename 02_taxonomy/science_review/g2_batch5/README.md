# G2 复判 · 自然状态动态与联合干预

本批固定提交 `8022d4da6bb323c375c28c67998388efd4069b7b`，复查 M1 候选树的 S16 冲突和 SCI-02 第 36、37、227 条映射。候选分类树与原研究记录保留，G2 开放。 [机器可读裁决](review.json) · [既有冲突](../../m1/conflict_review.json) · [既有映射](../mapping_proposals.jsonl)

| 实证对照 | 对本批裁决的影响 |
| --- | --- |
| PLOS 人乳腺上皮细胞论文 Figure 1 | 单个细胞的位置为连续实测，移动状态标签来自后续分析。原文包含多个细胞背景。该图证明同单位时间观察可与推断标签共存，整篇论文和独立交付的自然状态数据集身份仍须分别检验。 [原图](https://doi.org/10.1371/journal.pone.0009636.g001) |
| E-MTAB-6967 | 仓储描述报告不同阶段的全胚采样。单细胞是测量分辨率，全胚发育是发布研究范围。阶段间资料不能据此标记为同一细胞纵向观测。 [发布方 API](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-6967) |
| 小麦热旱联合研究 | 论文报告对照、单项及联合处理。研究主结果覆盖组织表达和植物性状，独立细胞尺度须另有原证。论文给出的 PRJCA040691 对应页面响应成功，但正文明确项目未释放，单项数据版本和访问均待核。 [原论文及数据可用性](https://doi.org/10.1186/s12870-025-07615-2) · [CNCB 实际发布状态](https://ngdc.cncb.ac.cn/bioproject/browse/PRJCA040691) |

时间点、重复剂量与重复单位须按设计角色登记。联合归属要求至少两个可分辨的计划干预轴和相应对照，同一配套方案包含多个条件只能支持该方案整体的归因。NIST 引用承担因子、水平和重复的设计术语依据。能识别因素贡献的其他设计可逐案审查。未经处理的同细胞观测和有依据的拟时序可分别作为自然动态候选，采样阶段或模型排序保留各自的证据性质。 [NIST 全因子设计](https://www.itl.nist.gov/div898/handbook/pri/section3/pri333.htm) · [NIST 重复与随机化示例](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3332.htm)

本批支持保留 S16 的候选拆分和第 36、37、227 条现有条件。版本锁定且独立发布的细胞级联合干预正例、自然细胞同单位正例仍待补齐。数据载荷获取为 0，正式科学验收与自动跨轨转换均待后续证据。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch5/verify.py | cmp - 02_taxonomy/science_review/g2_batch5/verification.json`。程序按候选树复核映射方向、三项原证对照、六项合成边界与来源回执，结果作为本批复跑日志。 [来源回执](source_receipts.json) · [实际复跑结果](verification.json)
