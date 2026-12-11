# M1-SCI-03 · GEDI 栅格发布与 SPRINT 临床数据边界

基于 `631d8306ee64780125f63ae0546843b194df472c`，复查 G2 中的森林生态近邻和生命周期医学近邻。各来源按数据产品、目录登记、原始研究、使用指南及访问条款分别定位。 [森林生态前批](../../../02_taxonomy/science_review/g2_batch7/README.md) · [临床边界前批](../../../02_taxonomy/science_review/g2_batch8/README.md) · [结构化判定](review.json)

## GEDI L4B 网格地上生物量密度

| 发行 | 可定位证据 |
| --- | --- |
| Version 2 | DOI `10.3334/ORNLDAAC/2017`、NASA CMR `C3495301474-ORNL_CLOUD`。观测期 2019-04-18 至 2021-08-04。ORNL 发布页列 2022-03-29，并明确数据访问受限。 [DataCite 版本](https://api.datacite.org/dois/10.3334/ORNLDAAC/2017) · [ORNL 原始发布](https://daac.ornl.gov/cgi-bin/dsviewer.pl?ds_id=2017) |
| Version 2.1 | DOI `10.3334/ORNLDAAC/2299`、NASA CMR `C2792577683-ORNL_CLOUD`。观测期扩展至 2023-03-16，ORNL 版本史列 2023-10-29。CMR 此次列十个粒度记录，查到标准误栅格 `G2792578595-ORNL_CLOUD` 及 AGBD 栅格 `G2792578596-ORNL_CLOUD`，两条都带公示文件大小和 SHA-256。 [DataCite 版本](https://api.datacite.org/dois/10.3334/ORNLDAAC/2299) · [NASA CMR 精确粒度查询](https://cmr.earthdata.nasa.gov/search/granules.umm_json?collection_concept_id=C2792577683-ORNL_CLOUD&page_size=2) |

直接科学对象是 1 km × 1 km 网格内的地上生物量密度统计推断与均值标准误。发布说明把抽样、L4A 模型输入和 L4B 网格估计的角色分别界定。生物量密度值与单位时间碳交换、木材产量及经营目标不同；两个版本的观测期和产品定义应先核再比较。暂保留空间生态参见，不据此直接变更森林经营与生态过程的主路径。 [ORNL 原始发布页](https://daac.ornl.gov/cgi-bin/dsviewer.pl?ds_id=2017) · [NASA 2.1 集合元数据](https://cmr.earthdata.nasa.gov/search/collections.umm_json?page_size=2&doi=10.3334%2FORNLDAAC%2F2299)

Version 2.1 的 CMR 元数据公开可读，并列出受保护的数据路径。ORNL 与 Earthdata 的该版本展示页实测 HTTP 403；CMR 指向的 NASA 通用用途政策实测 HTTP 404，ORNL 指引替代入口 HTTP 403。DataCite 的权利列表为空，具体取件权限与项目用途许可均待核。公示 SHA-256 已登记，未取得文件比对。 [访问与证据收据](source_receipts.json)

## SPRINT 主申请集合与临床模块

BioLINCC 的申请集合 `HLB02021925a` 在发布页列数据最近更新为 2025-12-18。关联目录使用同一 accession，目录元数据的更新日期写 2020-07-22。公开《2017 年发行数据使用指南》注明 2020-07-14 更新，并区分 `primarysurv`、`primaryall` 等裁定心血管结局数据和 `mri_total_base` 等 MIND MRI 基线派生数据。2017 指南支持具体模块概念与名称，未确认 2025 年申请包的实际文件版本。发布页说明当前集合含早期 SPRINT-POP、主 SPRINT、MIND、MRI 及部分附属研究。单独 POP 与 MIND 两个尝试页面均返回 404，其当前独立登记仍待核。 [BioLINCC 主资产登记](https://biolincc.nhlbi.nih.gov/studies/sprint/) · [目录](https://biolincc.nhlbi.nih.gov/catalog/sprint/) · [公开使用指南第 2–3 页](https://biolincc.nhlbi.nih.gov/media/studies/sprint/SPRINT_Guide_to_Use_of_Data_Sets.pdf)

临床试验登记 `NCT01206062` 确认最低入组 50 岁，主要结果是心肌梗死、急性冠脉综合征、卒中、心力衰竭及心血管死亡的复合结局。对已界定的主要临床结果，保留 A07.04.01 / E03.02.01.01 候选。MIND 的影像观察和 75 岁及以上的论文适用人群分别记录，年龄子集的独立数据发行仍未定位。 [ClinicalTrials.gov 试验登记](https://clinicaltrials.gov/api/v2/studies/NCT01206062) · [既有年龄子集研究](https://pubmed.ncbi.nlm.nih.gov/27195814/)

BioLINCC 页面的商业限制字段为 No，数据分发仍须注册、提交具体研究计划及适用的机构审查文件、获得项目批准并签署 RMDA。逐项权限和发放包版本尚未核，未进入申请或账户流程。 [BioLINCC 研究数据申请规则](https://biolincc.nhlbi.nih.gov/faq/#dataset-requirements)

## 实际复验

2026-12-11 北京时间 00 时执行 17 次有界公开请求，11 次 HTTP 200、3 次 HTTP 403、3 次 HTTP 404。离线复跑八项检查全部通过。仅获取登记元数据、发布网页与公开指南，未申请研究数据，未获取栅格或临床数据，未进行正式准入。 [实际结果](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch9/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch9/verify.py
```

在线收集需要 `pdftotext` 提取公开指南的文档锚点。离线验证使用已保存收据。新收据独立保存，以保留访问状态和来源字段的历史差异。
