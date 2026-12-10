# 第 101 条外来植物记录与生态影响边界复核

固定基线 `7a1759e7131953540e0ce4be7e1f23078ebbac43`。本批复核 A06.05.03 与 E02.03.02.03 的宏观植物局部共同范围。这一候选保留第 91 条一般分布和第 99 条保护目标或成效的独立边界，两轨节点原值未改。 [分布对照](../g2_batch28/README.md) · [保护对照](../g2_batch22/README.md)

一般出现、来源明确的外来或自然化状态、长期状态观察、与本地生态结局的统计关联以及有独立证据的影响判断各自保留依据。一次观测不能证明种群建立，清单标签不能证明影响，观察关联也不能自动归因。保护地的行政边界及正式标准可作依据或背景，不能替代具体科学观测。

| 实际发布 | 核验结果 |
| --- | --- |
| Global Naturalized Alien Flora 2.02 | 具体 Zenodo 修订 v3 发布于 2025-09-12。主要交付是地区清单，标签按原来源保存。产品 2.02 与仓储 v3 分开记录。支持第 101 条的状态登记候选，实际出现、建立和影响的逐条证据留待核。 [具体发布](https://zenodo.org/records/17105725) |
| DataLumos 长期植被观察 v1 | 归档题录显示实际观察时间窗 2001–2018，转载发布年为 2026。长期被动观察用于记录已有植被的状态。原生和非本地植物的比较不能独立确证生态影响或因果。 [固定档案](https://doi.org/10.3886/e249190v1) |
| 外来植物覆盖与本地丰富度关联 v1 | 论文与 Figshare 数据有独立 DOI。研究主题已核，观察关联和独立生态影响证据分别保留。Figshare 报告的仓储公开日期为 2026-10-30；DataCite 的 Issued 字段为 2025-08-25。未把两者混作现场观察日期。 [数据版次](https://api.figshare.com/v2/articles/29980012/versions/1) · [论文](https://doi.org/10.1016/j.pld.2026.10.021) |
| IUCN EICAT 首版 | 机构书目与 Crossref 确认环境影响分类规范的出版身份。它提供证据类型框架。本批未取得对任一上述观察结果的独立应用评估。 [IUCN 书目](https://portals.iucn.org/library/node/49101) |

## 执行与复跑

- 核对第 91 条地理出现及第 99 条保护资料的既有对照，保留二者原值，仅提出第 101 条一处条件字段修订。
- 4 个已有实际发行证据，另对 2 个前批案例复跑。保存 9 条有效题录响应及 3 条阻塞。IUCN 的 DataCite 查询返回 404，改用机构书目与 Crossref。候选政府项目入口返回 403，原数据 DOI 的候选检索返回 404，暂只用独立 DataLumos 转载版，原机构文档和文件一致性待证。
- 9 项合成用例通过复跑。只使用公开元数据，未获取任何科学文件或敏感位置，未记录可操作性资料。生态影响及因果未独立验证，G2 维持开放。

[review.json](review.json) 保存原映射与实际证据范围。[proposed_edits.json](proposed_edits.json) 保存候选前后值。[source_receipts.json](source_receipts.json) 保存访问回执和定位。[verification.json](verification.json) 保存离线结果。

从包含固定基线的 Git 仓库根目录运行。

```sh
python -B 02_taxonomy/science_review/g2_batch32/verify.py | cmp - 02_taxonomy/science_review/g2_batch32/verification.json
```
