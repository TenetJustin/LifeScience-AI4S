# Phase 04.06 宏观虚拟器官与模型证据范围

固定基线 8e37f8ee93440ccdec97706537a35ecc721b1c5b。本批覆盖普通非感染性临床健康的宏观心脏几何资料、器官计算结果的证据角色及非生物物理对照。实际核查限正式论文、公开题录、指导文档和先前保全的来源回执。 [证据索引](evidence.json) · [执行记录](EXECUTION.md)

## 器官资料与发布身份

Strocchi 等的期刊摘要界定公开的 24 例宏观虚拟四腔心脏几何队列，同一论文的 Data Availability 显式链接精确发行。由临床影像派生的器官几何可作形态表示或计算研究输入。原始观测和后续计算结果各自需要发行及证据，器官几何的可用性只支持其已记录的研究用途。 [原论文摘要及数据可用性](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0235145) · [发布登记](https://api.datacite.org/dois/10.5281/zenodo.3890034)

| 身份 | 可证状态 |
| --- | --- |
| 科学资料记录与家族 | DOI 10.5281/zenodo.3890034 记录的类型为 Dataset，发行日期为 2020-06-11，显式版本字段为空。与概念 DOI 10.5281/zenodo.3890033 之间各有反向版本关系。 [发行记录](https://api.datacite.org/dois/10.5281/zenodo.3890034) · [概念 DOI](https://api.datacite.org/dois/10.5281/zenodo.3890033) |
| 派生软件家族及两项发行 | 软件家族有独立概念 DOI 10.5281/zenodo.20871241。1.0.0 和 1.1.0 各有发行 DOI，数据登记均声明派生自原科学发行。该已证关系只说明来源和软件发布身份。 [软件概念 DOI](https://api.datacite.org/dois/10.5281/zenodo.20871241) · [1.0.0 记录](https://api.datacite.org/dois/10.5281/zenodo.20871242) · [1.1.0 记录](https://api.datacite.org/dois/10.5281/zenodo.24987600) |

## 校准、观测和外部验证

| 证据类型 | 策略与判定 |
| --- | --- |
| 原观察、派生几何及运行结果 | 原观察保存观察单元、用途和访问范围。几何引用其输入来源及发布身份；计算输出关联实际运行、所用发行和比较条件。缺直接观测来源时，结果保留为模型输出或派生表示。 [原论文](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0235145) · [事实与模型角色](../fact_inference_review_next/README.md) |
| 软件技术核验与校准 | 软件核验关系到实现和计算结果的可信度。用参与模型形成的数据比较其拟合结果时保存校准角色及已知重叠。同一物理变量或数据文件具有不同用途时，按具体运行登记。 [FDA 指南第 9–10、20、23 页](https://www.fda.gov/media/154985/download#page=9) |
| 外部验证 | 按拟应用问题核对模型发行、独立参照、外部对象范围、可比评价终点及实际比较结果。校准与验证数据的分离须有证据。FDA 2023 年非约束性指导提供可信度评价原则，项目并未由此取得独立科学验证或产品许可。 [FDA 指南第 20、36 页](https://www.fda.gov/media/154985/download#page=20) |
| 非生物物理对照 | GraphCast 作者用 ERA5 再分析作为评价参照，ERA5 的产品记录说明它是由观测约束的状态估计。保留参照的形成方式和使用作用，直接测量、资料同源和参照独立性分别核对。 [作者原文 Verification methods](https://arxiv.org/html/2212.12794v2#Sx3) · [ERA5 产品说明](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) |

对 Phase 05 候选记录可以登记稳定对象身份、输入或输出角色、模型及数据发行、评价分组和终点、独立性依据、许可及适用范围。分类或类型准入继续按科学审查决定。 [Phase 04 数据需求映射](../phase04_mapping_next/README.md)

**建议 04.06 部分完成。** 当前可证范围是一个宏观器官例、两项软件派生、校准与验证边界及一个非生物对照。固定器官发行仍缺在本项目可回查的独立比较成员、参考版本、评价终点和适用范围。其他宏观器官、跨器官生命系统证据和微观模型研究未获验收。八项合成条件仅复查证据边界，无真实个体记录、模型归档获取及实际计算。 [回执](verification.json) · [原件复核](document_snapshot_replay.json)
