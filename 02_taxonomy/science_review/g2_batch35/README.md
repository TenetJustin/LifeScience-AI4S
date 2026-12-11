# 第 136 条医疗服务使用、可及性与人群结局复核

固定基线 `cfc24599b84f6bec5853e3972e0f240607a267dd`。本批复核 A07.10.03 与 E03.03.03.03「医疗服务与健康结局」的公共统计子范围。第 151 条「人群疾病分布及流行规律」继续按直接目标及分母另审。本批保留第 136 条「局部条件相同」候选，两轨节点和值均未改。

行政记录可以形成有效的医疗服务使用统计。判定要确认交付单位是护理或入院事件、去重的人、家庭回答，还是有住民分母的人群率。服务或政策相关指标要按实际比较目的核对。仅有死因和死亡率，或只报告可避免性等类别时，不能据此确认个体已经接受相关服务或观察到医疗效果。

| 已定位发布或登记 | 科学边界 |
| --- | --- |
| NHS England Hospital Admitted Patient Care Activity, 2023–24 | 2024-09-26 固定统计发行。官方说明其直接统计护理事件数，另列入院事件数。事件可以在同一个人身上重复出现，不等同患者人数、住民发病率或服务后的健康结局。行政来源不影响已明确的医疗服务利用角色。 [正式发行](https://digital.nhs.uk/data-and-information/publications/statistical/hospital-admitted-patient-care-activity/2023-24) |
| CDC/NHIS 家庭因费用未获医疗，2013 与 2018 | 2020-06-12 固定公开摘要。脚注的回答对象是全家是否有人因费用未能获得所需医疗，统计单位为家庭。支持医疗可及性候选。未把两次调查解释为同一家庭的纵向随访，也未折算为个人未就医率。 [CDC 出版](https://www.cdc.gov/mmwr/volumes/69/wr/mm6923a4.htm) |
| NCHS DQS 的两个费用端点 | 独立注册分别指成年人因费用延迟就医，以及因费用未获得需要的医疗。当前两个题录所指页面都返回 404。只证指标名称的科学差异，未取得某个固定导出、分母或参考期间。 [延迟登记](https://doi.org/10.15620/nchs/2025ccc36604) · [未获得登记](https://doi.org/10.15620/nchs/2025a8df4bef) |
| ONS 2023 年登记死亡统计 | 2024-10-10 发布年度公报，直接交付死亡登记及人群死亡率。登记日期与死亡发生日期分别处理。2023 版数据目录页显示 2026-09-25，同时保留两个日期，仅以后者记录当次页面信息，未确认为文件独立修订日期。 [公报](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/bulletins/deathsregistrationsummarytables/2023) · [2023 版目录](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/deathsregisteredinenglandandwalesseriesdrreferencetables/2023) |
| ONS 2023 年可避免死亡 | 公报与补充表目录均列 2025-04-28。按规范死因分组报告可治疗、可预防及合计等人群统计。政策用途可参见医疗服务。分类名称和年龄标准率不能代替个体服务暴露、可对照就医结局或归因证据。 [公报](https://www.ons.gov.uk/peoplepopulationandcommunity/healthandsocialcare/causesofdeath/bulletins/avoidablemortalityinenglandandwales/2023) · [2023 版目录](https://www.ons.gov.uk/peoplepopulationandcommunity/healthandsocialcare/causesofdeath/datasets/avoidablemortalityinenglandandwalessupplementarydatatables/2023) |

## 执行与复跑

- 固定基线的一个候选字段，通过 4 个固定出版及 2 个仅登记主题的角色比对。登记了 10 条支持性回执、4 条 404 及合法替代说明。
- 8 项合成用例通过，包括多事件与去重患者、家庭回答、两种费用端点、死因分母、关于可避免死亡的归因不足，以及具有实际服务结局链接的候选。
- 本批仅查公共出版及目录，未下载数据、读取个人记录或获取干预内容。现有材料支持服务利用及可及性科学范围，实际医疗服务效果尚未核验。G2 维持开放。

[review.json](review.json) 保存映射前值、出版案例及待证。[proposed_edits.json](proposed_edits.json) 保存候选字段前后值。[source_receipts.json](source_receipts.json) 保存原证和访问状态。[verification.json](verification.json) 保存结构检验。

从包含固定基线的 Git 仓库根目录运行。

```sh
python -B 02_taxonomy/science_review/g2_batch35/verify.py | cmp - 02_taxonomy/science_review/g2_batch35/verification.json
```
