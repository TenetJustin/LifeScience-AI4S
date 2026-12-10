# G2 复判 · 细胞、组织和整体衰老的观察尺度

固定基线 `325ca9ccb5e7c6c93492fbd4016a48539ad08b6b`。本批复查 S03 与第 33、43、49 条，分别记录观察单元、主要结果、时间和证据等级。9 项拟议前后值待主线复核。 [候选修订](proposed_edits.json) · [逐项裁决](review.json)

| 公开原证 | 科学范围 |
| --- | --- |
| 正常人体皮肤的细胞状态观察 | Dimri 原文的体内皮肤部分描述细胞位置可辨的状态代理及供者年龄关联，支持 A03.02.01 / E01.05.02.01 的细胞主题候选。代理证据与细胞状态确证分开，供者年龄不作为同体纵向。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/7568133/) · [SenNet 组织范围建议](https://www.nature.com/articles/s41580-024-00738-8) |
| 人体不同部位皮肤厚度和弹性 | 论文报告组织属性与年龄的部位性关联。细胞状态和多器官整合衰老均缺直接结果，局部组织科学主类保留待审。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/7999594/) |
| BLSA 个体有氧能力的自然随访 | 作者报告同一个体的整合身体功能重复观测，并对随年龄变化率进行估计。整体衰老研究候选 A04.04.01 / E01.07.02.01，纵向实测和衍生变化率分别登记。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/16043637/) |
| BLSA 官方项目与数据用法 | NIH 说明项目及按研究申请使用数据的机制。本文涉及的底层文件、变量集和版本仍待按具体使用范围核对。 [BLSA 项目](https://www.blsa.nih.gov/about) · [数据使用说明](https://www.blsa.nih.gov/blsa-data-use) |

跨尺度面板可以保留明确的组成关系。只有年龄字段或者没有独立主要结果的混合交付仍待核查。第 33、43、49 条保存原条件候选，S06 的老年临床节点沿用既有记录。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch16/verify.py | cmp - 02_taxonomy/science_review/g2_batch16/verification.json`。复跑覆盖四项原证、两个合成反例、九项前后值及原映射。未下载研究数据载荷，G2 开放。 [证据回执](source_receipts.json) · [实际复验](verification.json)
