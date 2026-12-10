# A00.01 / E00.01 综合参考辅助边界

固定基线 `8a125893bb43afdc23e9fa00577d64372306365a`，候选版本 `m1-draft.1`。两处二级节点在原审计中有同级范围和权威来源待审。此次核对其编目作用、实际交付角色和分轨入围条件，保留 R01 草案和第 224–226 条既有条件关系。当前候选入口仍待真实履行科学条件。[候选裁决](review.json) · [R01 范围审查](../../../02_taxonomy/science_review/g2_batch20/README.md)

## 作用轴和一级范围

先辨认能独立定位的实际交付，再判定它是否直接提供科学事实关系、共同用途的科学文本语料或可回查的综合结论。综合编目只能由明确定义的科学用途触发。A 与 E 各自需证明至少两个非辅助一级的实质科学内容都为该交付必需，并有证据显示按领域分拆、保留原有链接及标识后仍不能恢复共同科研用途。有一个明确共同问题时，应核其能否由本轨一个一级单独承载。不同轨道的一级范围可能导致不同判断。许可和再利用边界另核，任何一次结构复跑都只提供局部证据。[第 224 条范围](../../../02_taxonomy/science_review/g2_batch17/README.md) · [第 225 条范围](../../../02_taxonomy/science_review/g2_batch18/README.md) · [第 226 条范围](../../../02_taxonomy/science_review/g2_batch19/README.md)

| 已定位交付 | 实际角色与裁决 |
| --- | --- |
| NLM Catalog 与 Crossref 公开接口 | 官方原文确认是书目或学术元数据检索。多种文献类型和丰富检索范围可以支持查找。固定语料、跨领域科学事实以及共同用途仍需逐一定位。[NLM Catalog](https://www.ncbi.nlm.nih.gov/nlmcatalog/) · [Crossref 目录说明](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) |
| MeSH | 官方明确是用于索引、编目与检索的受控层级术语。词表服务于内容组织，未因此确认它交付跨领域事实或科学综合结果。[NLM MeSH](https://www.nlm.nih.gov/mesh/meshhome.html) |
| PLOS ONE | 出版方明确接受多学科原创研究，Crossref 固定 ISSN 1932-6203 识别该期刊实体。已证对象是期刊题名与 ISSN。广泛出版范围不能证明已发布一个生命科学语料或固定综合科学资产。[期刊说明](https://journals.plos.org/plosone/s/journal-information) · [期刊登记](https://api.crossref.org/journals/1932-6203) |
| 专题知识与独立评测 | 2023 年能量参考量共识报告以具体专业问题形成结论。GeoLifeCLEF 2024 的直接交付范围为评测任务，题材中的生态观察仍须另行核对；竞赛不继承所有题材的科学角色。[能量参考报告](https://doi.org/10.17226/26818) · [GeoLifeCLEF 官方赛题](https://www.imageclef.org/node/317) |
| IPBES Nexus v5 | 固定报告和联合综合主题已被先前原证确立。逐条结论的分轨一级依据，以及实际拆分后能否恢复共同用途，均未完成核验。因此保留综合候选待证。[v5 发行页](https://zenodo.org/records/15673657) · [先前的逐项证据](../../../02_taxonomy/science_review/g2_batch19/review.json) |

## 执行及实际缺口

新获取五份官方书目、术语和期刊角色证据，Europe PMC、FAO AGRIS 和 Kew POWO 候选页面均记录 HTTP 403。它们未用于形成缺少原证的分类事实。离线复跑核定 7 个真实交付角色和 16 个影子反例。影子例包含同一农业与食品对象沿 A08/A14 在 A 可满足两个一级而在 E04 仍为一个一级、已知可拆分恢复共同用途、二者混计、辅助类误作科学一级等边界。当前没有真实交付被证明满足全部条件。图谱、文献和综合结论的正式验收仍需同版实证、分轨内容对账、实际拆分及独立权限核验。没有下载科学资产、文本语料、模型代码或个体资料，G2 保持开放。[来源回执](source_receipts.json) · [定点获取脚本](capture_roles.py) · [实际复跑结果](verification.json)

在仓库根目录执行以下离线复核。

```bash
set -o pipefail
python -B 11_validation/audit_reports/auxiliary_cross_track_scope_closure_next/verify.py \
  | cmp - 11_validation/audit_reports/auxiliary_cross_track_scope_closure_next/verification.json
```
