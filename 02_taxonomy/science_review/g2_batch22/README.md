# 第 99 条生物多样性保护映射复核

固定基线 `5c1025d6987cca7ecfe257d4dd4e000fdf4f357b`。本批补证 S17 邻近的 A06.05.01 与 E02.03.02.01。此前第 98 条景观与空间生态学复核仅以合成案例检验保护评价，本批增加实际发布证据。第 99 条维持「局部条件相同」候选，分类树保持原值。 [第 21 批对照](../g2_batch21/review.json)

## 真正的科学交付与对照

| 实际发布或证据对象 | 科学判断 |
| --- | --- |
| NHM 保护区内外站点对照 | 数据 DOI 的登记年为 2015，独立于 2016 年发表的分析论文，数据版次号留空。作者按陆地保护区内外站点组织样点数据，直接交付对照中的观测多样性终点，支持第 99 条的局部候选。此观察对照未在本批验证因果归因。登记注明输入为 2014 年 11 月 PREDICTS 与 2014 年 7 月 WDPA，未核对应的输入原始文件。 [NHM 发布](https://doi.org/10.5519/0095544) · [分析论文](https://doi.org/10.1038/ncomms12306) |
| PREDICTS 2016 历史发行 | 综合观测库汇编不同人类压力与土地利用下的数据，登记为已被后续修订版替代。该发行身份与上述项目使用的 2014 年输入分开。 [版本记录](https://doi.org/10.5519/0066354) |
| PAD-US 4 | USGS 登记发布的是保护地与其他管理用途土地的空间清查，可以支持保护指定和管理范围的研究。边界形态不确认生态状态或保护效果。USGS 也提醒，相邻数据库版本的差异不能直接推读为现实保护变化。 [数据发布 DOI](https://doi.org/10.5066/P96WBCHS) · [USGS 版本说明](https://www.usgs.gov/programs/gap-analysis-project/science/pad-us-data-download) |
| Temporal Human Pressure Index 2 | 独立数据发布明确为估计人类活动压力变化的空间指标。这类指标可进入保护评价，无法代替直接观测的种群与生境响应。 [Dryad 版本登记](https://api.datacite.org/dois/10.5061/dryad.p8cz8w9kf) |
| Geldmann 等人的保护区压力比较 | 论文的比较单位是保护区和匹配的未保护区，终点是压力变化。Cambridge DOI 登记类型为期刊论文归档。期刊说明提供独立压力数据 DOI，另指向需请求的管理评价资料，尚未核实完整处理后的保护比较数据表是否独立发布。 [作者论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC6859326/) · [Cambridge 登记](https://doi.org/10.17863/cam.44811) |

只有发布的主研究问题直接涉及保护对象、管理目标或措施时，才按对应角色评估。成效比较需能回查生态终点，或说明压力、管理评价等代理指标的使用范围，并保留比较单位和时间。主题标签、地图外形、相邻发行版差别及观察关联本身不足以确立保护成效或因果。

## 执行记录

1. 对照第 21 批及两轨原始节点的纳排，保留覆盖生态配置和保护成效的原映射状态。
2. 核查正例的论文引用、数据登记与独立出版身份，记录 9 条支持性响应和 2 条访问阻塞。ScienceBase 直接访问返回 403，改查 USGS 下载说明和 DOI 登记。WDPA 候选入口返回 404，历史发行的独立原文件仍待证。
3. 提出一条映射条件，复跑 5 个真实边界案例及 5 个合成用例。没有获取数据载荷或验证现场实测值、因果可比性及处理后分析数据表。

[review.json](review.json) 保存原映射、候选路径和待证项。[proposed_edits.json](proposed_edits.json) 保存唯一候选字段的前后值及两轨节点旧值。[source_receipts.json](source_receipts.json) 保存定位信息、状态与响应哈希。[verification.json](verification.json) 保存离线复验结果。

从含有固定基线的 Git 仓库根目录使用 Python 3 复跑。

```sh
python -B 02_taxonomy/science_review/g2_batch22/verify.py | cmp - 02_taxonomy/science_review/g2_batch22/verification.json
```
