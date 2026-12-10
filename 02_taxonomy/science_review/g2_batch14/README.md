# G2 复判 · 整株物候与植物器官发育

固定基线 `1d87e1c3a84fa445e55499f7152a46edf616451e`。复判 S14、第 41 条的共同器官科学范围和第 52 条的条件宽窄关系。9 项候选旧新值交主线复核，沿用原候选状态。 [拟议修订](proposed_edits.json) · [逐项裁决](review.json)

| 已核原证 | 候选范围 |
| --- | --- |
| Harvard Forest HF003 v.37 | 发布方的固定版本 DOI 为 `10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91`。对标记木本植物个体观察芽叶和季节进程，整体科学单元是植株，支持 A05.01.02 / E01.07.03.02。DataCite 的版本字段为空，v.37 来自作者发行引用。 [作者档案](https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003) · [数据登记](https://api.datacite.org/dois/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91) |
| 《Early flower development in Arabidopsis》 | 原文直接描述花部形态形成和发育阶段。在传统 A 轨以植物特有发育范围候选，在 E 轨以器官尺度候选 E01.06.01.04。作品 DOI 标明论文研究范围，数据发布待核。 [原始研究作者摘要](https://pubmed.ncbi.nlm.nih.gov/2152125/) |
| USA-NPN 观察数据 | DOI `10.5066/f78s4n1v` 的登记摘要明示定制和动态下载，门户涵盖植物与动物。未产生具体植物观察查询或固定结果快照，主归暂缓。 [DOI 登记](https://api.datacite.org/dois/10.5066/f78s4n1v) · [官方数据入口](https://www.usanpn.org/data/observational) |
| MODIS MCD12Q2 061 | NASA CMR 给出明确版本与 500 米栅格按年地表物候指标。像元信号与直接植物个体及器官观测分开，主路径待按实际科学用途和交付范围复核。 [NASA CMR 登记](https://cmr.earthdata.nasa.gov/search/collections.umm_json?short_name=MCD12Q2&version=061&page_size=5) · [版本 DOI](https://doi.org/10.5067/MODIS/MCD12Q2.061) |

实际比较支持条件性的分类差异。A 的植物专题保留明确植物特有的局部结构范围，E 在全株物候和局部器官形成之间分开。是否出现“花”“叶”“芽”没有足够的归属判别力。第 41 条维持其已证共同范围，第 52 条保持较宽候选。两条均未授权自动转换。

从仓库根目录运行 `python -B 02_taxonomy/science_review/g2_batch14/verify.py | cmp - 02_taxonomy/science_review/g2_batch14/verification.json`。复跑覆盖四项原证、两个合成反例、前后值和映射状态。未下载载荷或执行动态观测数据查询，G2 开放。 [证据回执](source_receipts.json) · [实际复验](verification.json)
