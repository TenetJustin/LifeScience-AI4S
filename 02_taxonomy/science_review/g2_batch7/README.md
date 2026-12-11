# G2 复判 · 林木经营产出与森林生态过程

本批固定 `a43124bd50640c6975553c278853c1aa532300f5`，复判 S17 和第 95、171 条候选映射。范围限定森林经营产出、森林碳交换与近邻存量。 [既有冲突](../../m1/conflict_review.json) · [逐项裁决](review.json)

| 实证或近邻 | 候选处置 |
| --- | --- |
| FAO 原木生产和加工品贸易 | 在 2024 年统计公布表中，Roundwood 的 Production 栏支持 A08.08.02 / E04.03.03.01。纸及纸板的出口栏在本次双类范围之外。核验级别是统计指标定义和可定位公布栏位。 [FAO 统计表](https://www.fao.org/forestry/statistics/data/en) |
| FRA 2025 森林评估 | 表 56–58 独立标明以生产为首要指定用途的森林面积，属于经营目标指标。森林蓄积量、碳存量和经营目标在正式定义中分别登记。综合评估主归暂缓，面积指标只证明用途指定。 [数字报告](https://openknowledge.fao.org/server/api/core/bitstreams/2dee6e93-1988-4659-aa89-30dd20b43b15/content/cd6709en.html) · [正式定义](https://www.fao.org/3/cc4691en/cc4691en.pdf) |
| Harvard Forest US-Ha1 | 数据登记直接描述森林碳通量，支持 A06.04.01 / E02.03.01.01。AmeriFlux、FLUXNET2015 和 FLUXNET-1F 各有 DOI，登记版本字段均为空。文件同一性、具体封装与许可待核。 [OSTI 主登记](https://www.osti.gov/api/v1/records/1246059) · [FLUXNET2015](https://api.datacite.org/dois/10.18140/FLX/1440071) · [FLUXNET-1F](https://api.datacite.org/dois/10.17190/AMF/1871137) |
| GEDI L4B Version 2 | 对每个网格给出平均地上生物量密度的统计估计。生物量密度、碳存量、碳交换与木材产量须分别举证。此产品暂存与空间生态的参见关系，主归待独立复判。 [ORNL DAAC 说明](https://daac.ornl.gov/cgi-bin/dsviewer.pl?ds_id=2017) · [登记 DOI](https://doi.org/10.3334/ORNLDAAC/2017) |

以可独立定位的交付科学结果选主归。一个经营林的碳通量时间序列可走生态路径，其可追溯林业管理记录可保留为参见。单次蓄积量和经营区地点不足以判定经营目标或生态过程。两项映射继续是条件同范围候选。FAOSTAT 独立下载物、US-Ha1 固定文件版本和权利以及其他林草子类待补证。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch7/verify.py | cmp - 02_taxonomy/science_review/g2_batch7/verification.json`。复跑包含六个来源案例、两个合成近邻、当前映射和历史候选状态，来源失败回执一并保留。未下载研究数据载荷，G2 保持开放。 [原证回执](source_receipts.json) · [实际验证](verification.json)
