# G2 复判 · 神经疾病的诊断和病因证据

基线为 `a94b822d59341980d6df68a0920a4e8435254f30`。复判 S05 和第 118、120 条，把临床诊断、病因证据及研究主范围分别登记。11 项候选前后值待主线评估。 [拟议修订](proposed_edits.json) · [逐项裁决](review.json)

| 来源案例 | 主要裁决 |
| --- | --- |
| 病理解剖确证 AD 人群的认知轨迹 | 原论文限定病理支持的 AD 捐献者，研究认知与功能轨迹，另以脑血管病作为共病分组。按该研究范围进入神经退行候选 A07.05.03 / E03.02.02.03。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/35444054/) |
| 临床遗忘型 MCI 的神经病理对照 | 原文按临床定义单列 aMCI 组，并报告多种病理。多数该组病例未满足当时 AD 病理标准。该临床问题保留病因未定状态，候选 A07.05.01 / E03.02.02.01。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/16682536/) |
| ARMR 的偏头痛临床观察 | 专科医生记录 ICHD 头痛诊断，所研究的偏头痛临床范围支持同一节点的明确非退行性子范围。论文报告的分组未确认为独立发行数据集。 [原始研究 DOI](https://doi.org/10.1111/head.13688) · [ICHD-3 诊断主题](https://ichd-3.org/1-migraine/1-1-migraine-without-aura/) |
| HRS-HCAP 全因痴呆与 MCI 患病估计 | 主要交付加权人群患病率，按 A07.09.01 / E03.05.01.01 候选。调查所用综合临床表型不支持每位病例的退行病因。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/36279130/) |
| NACC NP 集合和 v11 说明 | 公开资料说明了神经病理集合与其他临床来源的用途，并记录申请方式。v11 指表单和文档，患者级固定发布与具体病因分组待核。 [数据产品说明](https://www.naccdata.org/about-nacc-data/neuropathology-data/) · [表单 v11](https://www.naccdata.org/data-forms-and-documentation/neuropathology-np-v11/) |

Alzheimer’s Association 2024 年病种标准和 NIA 的 MCI 说明支持区分疾病依据与临床综合征。工作组标准的适用对象是 AD。其他神经疾病须按各自诊断依据核验；字段存在、认知得分和人群患病率各有独立证据角色。 [工作组标准发布](https://www.alz.org/research/for_researchers/diagnostic-criteria-guidelines) · [NIA MCI](https://www.nia.nih.gov/health/memory-loss-and-forgetfulness/what-mild-cognitive-impairment)

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch10/verify.py | cmp - 02_taxonomy/science_review/g2_batch10/verification.json`。复跑包括五项原证、两个合成近邻、11 项候选前后值和两条既有映射。未取得数据载荷，G2 开放。 [来源回执](source_receipts.json) · [实际复验](verification.json)
