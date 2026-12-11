# G2 复判 · 生命周期与器官疾病的主路径

运行 `python -B 02_taxonomy/science_review/g2_batch8/verify.py --preview` 可输出经同一前值检查的候选树和 S06 冲突规则预览。预览仅输出到标准输出，候选基线与已登记的关卡状态保留。

固定基线 `397589817c8200f403ae444841b4043424b30d31`。S06 原候选规则把生命阶段作为入组条件也纳入阶段医学，和年龄筛选的反例冲突。本批提供九项可按稳定 ID 读取的前后值，建议以生命阶段对主要病种定义、机制、直接结局或照护的实际作用裁决。直接生殖或妇产医学问题仍归该专科。修改覆盖 A/E 的两个同级分支及冲突描述，待主线应用。 [前后值](proposed_edits.json) · [逐项裁断](review.json)

| 真实来源 | 主要归属和边界 |
| --- | --- |
| HAPO 首篇原始研究 | 孕期葡萄糖与孕产、新生儿结果直接构成研究问题。候选以生殖健康及妇产主归。独立的 `phs000096.v4.p1` 是有授权条件的 GEI 登记，表型、基因研究和各模块范围仍待核。 [作者摘要](https://pubmed.ncbi.nlm.nih.gov/18463375/) · [dbGaP 具体版本](https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs000096.v4.p1) |
| 早产儿呼吸暂停原始研究 | 早产和新生儿状态定义临床问题，按儿童及新生儿疾病候选。 [作者摘要](https://pubmed.ncbi.nlm.nih.gov/16707748/) |
| SPRINTT 项目 | 衰弱、肌少症和活动障碍是主要问题及结果，按老年综合征候选。SPRINTT 与 SPRINT 是不同研究。 [作者摘要](https://pubmed.ncbi.nlm.nih.gov/35545258/) |
| SPRINT 主注册问题 | 年龄是资格条件，主要结果是通用心脑血管复合结局，保留心血管候选。BioLINCC 公布的全集含 MIND、MRI 和其他模块，须分别核验。 [NCT01206062](https://clinicaltrials.gov/study/NCT01206062) · [BioLINCC 集合元数据](https://biolincc.nhlbi.nih.gov/studies/sprint/) |
| SPRINT 年龄 75 岁及以上的独立论文 | 明确临床适用年龄组，主要结果仍是通用心血管复合结局。保持心血管主路径，将老年医学保留为参见。作者摘要不能确认可单独取得的数据切片。 [作者摘要](https://pubmed.ncbi.nlm.nih.gov/27195814/) |

官方 ICD-10-CM FY 2026 在 I.C.15.a.1 和 I.C.15.i 区分偶合妊娠背景与妊娠直接相关的临床编码。NIH 的跨生命阶段政策要求按科学问题合理安排入组人群。两者支持临床背景、纳入限制和直接问题的区别，各自用途保留。 [ICD-10-CM 指南](https://www.cms.gov/files/document/fy-2026-icd-10-cm-coding-guidelines.pdf) · [NIH 入组政策](https://grants.nih.gov/policy-and-compliance/policy-topics/inclusion/lifespan)

复跑 `python -B 02_taxonomy/science_review/g2_batch8/verify.py | cmp - 02_taxonomy/science_review/g2_batch8/verification.json`。验证器可在内存核对前值并应用九项修订，无写入候选树。6 项原证案例及 2 个合成近邻保留主路径和参见，4 条映射保持原条件关系。G2 保持开放，登记权限和具体数据版本仍按资产走独立核验。 [回执](source_receipts.json) · [实际验证](verification.json)
