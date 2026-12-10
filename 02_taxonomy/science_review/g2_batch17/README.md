# 第 224 条跨轨综合科学图谱映射复核

固定仓库基线 `9de23389bf0c53b48435ee871ceb0f36d71a2920`。历史关系为等价。本批保留现有的部分重叠候选和待科学审查状态。提出一处映射条件改写，保留节点和映射原值，G2 维持开放。

两轨各自核查同一已指认的交付版本。需要明确各轨涉及的至少两个一级科学领域、实质科学内容及可追溯的领域间关系。还需要说明按领域拆分后，发布时保留的稳定关联能否还原共同科学用途。只要保留的关联能恢复用途，就缺少不可合理拆分的证据。A 的农业、食品分类分属 A08 与 A14，E 归于 E04，故同一假想资产在两轨的跨一级判断可以不同。这个反例验证边界逻辑，实际资产仍需另证。

E 旧排除项「有明确主问题」可能把面向一个共同且确实需要多领域的研究问题的图谱也排除。建议和 S13 的排除项修订一并审查，区分能落在单一科学主题的中心问题与依赖多个一级科学领域事实及关系的共同用途。本批提案和第 12 批涉及同一对辅助叶，第 12 批改的是两个节点的候选排除项，本批只改第 224 条的条件。 [第 12 批提案](../g2_batch12/proposed_edits.json)

## 真实来源支持的边界

| 已识别交付 | 可复核边界 |
| --- | --- |
| OpenBiodiv-LOD 作者论文 | 文献和分类学骨干服务同一生物多样性科学主题。有科学事实图谱证据，具体图谱版本和另一个一级主域仍待证。 [期刊论文](https://doi.org/10.3897/bdj.9.e67671) |
| OpenBiodiv-O 独立 Collection | 本体集合提供术语和语义结构，其 DOI 与科学事实库分开。DataCite 的独立版本字段为空。 [发布集合](https://doi.org/10.6084/m9.figshare.c.3980559.v1) |
| OpenBiodiv 的 FAIRsharing 登记 | DOI 登记类型虽为 Dataset，原登记的标题和说明指向资料录入记录。 [DOI 元数据](https://api.datacite.org/dois/10.25504/fairsharing.fed2a5) |
| KnowWhereGraph Seed Graph Repository | Figshare 明确标识版本 1，其描述和论文提出跨域整合与共同空间查询。还需核实哪些已发布事实关系支持同一研究用途及拆分后的损失，生产图版本另核。 [指定版本元数据](https://api.figshare.com/v2/articles/28422698/versions/1) · [研究论文](https://doi.org/10.1609/aimag.v43i1.19120) |
| OpenAlex Snapshot | 文档确认索引用不同实体分区交付，尚未核定任何具体快照版本。书目覆盖面不能证明关于科学对象的领域间事实关系。 [发布者文档](https://help.openalex.org/access/snapshot/) |

5 个真实角色与边界案例均未证明第 224 条的映射在同一发布版本中成立。仍需一个可固定的发布单元，使两轨独立满足条件，以及至少一次可复核的拆分对照。还未找到实际单轨通过的样本。

## 复跑与文件

- [review.json](review.json) 保存映射完整旧值、真实案例、四条合成反例和待证问题。
- [source_receipts.json](source_receipts.json) 保存七条官方页或出版登记的实际 HTTP 回执、字节数、哈希、证据位置和提取事实。哈希覆盖当次响应体。复跑从登记值读取，现时来源的 HTTP 响应可能有变化。
- [proposed_edits.json](proposed_edits.json) 保存唯一字段的前后值、同对象历史提案与待应用标记。
- [verification.json](verification.json) 保存离线复跑结果，未下载资产载荷或执行线上查询。

复跑需 Python 3 及含固定基线提交的 Git 仓库，由仓库根目录执行。

```sh
python -B 02_taxonomy/science_review/g2_batch17/verify.py | cmp - 02_taxonomy/science_review/g2_batch17/verification.json
```
