# 第 225 条综合生命科学文献语料映射复核

固定基线 `84eaf727bad9cda65232a0d6c3aee89d8f3a2bd4`。A00.01.02 与 E00.01.02 保留原关系历史和「部分重叠」候选。新增一条映射条件提案，未修改分类节点，G2 维持开放。

先固定实际交付版本、文本对象和编制目的。两轨分别核实至少两个一级生命科学领域，检查该批文章全文或摘要是否共同服务一个可回查的采样、标注或科学分析用途。沿领域拆分后，若现有选择规则和标识可重建该用途，就缺少不可拆分的证据。共同用途与单一专题不能仅看资源名称。旧 E 规则「有明确主问题」可能误排刻意围绕一个跨领域问题编制的语料，保留原值并另列待证。第 224 条的图谱规则和 S13 的排除项是相邻议题，未发现同值字段建议。 [批 17 记录](../g2_batch17/proposed_edits.json) · [S13 记录](../g2_batch12/proposed_edits.json)

## 真实案例

| 交付身份 | 核验结果 |
| --- | --- |
| PMC Open Access Subset | 确认文章和预印本的开放复用子集，许可随内容变化。官方页面支持文本语料角色，具体待审交付版本、两轨覆盖以及拆分损失仍待证。 [发布说明](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) · [PMC 文章数据集](https://pmc.ncbi.nlm.nih.gov/tools/textmining/) |
| PubMed annual baseline | 年度完整快照包含引文和摘要。现有说明没有用于本次核验的具体年度版本，也没有证明在该快照里另行编制了满足两轨规则的摘要语料。 [NLM 下载说明](https://pubmed.ncbi.nlm.nih.gov/download/) |
| S2ORC 2020-07-05 | 官方历史记录明确发行日期和 2020-04-14 的文章覆盖截止日。跨学科学术语料包含实质文本，当前缺独立生命科学子语料版本及其共同科学用途证据。统计和 DOI 均需指向对应交付。 [版本记录](https://github.com/allenai/s2orc#news-and-releases) · [原论文](https://aclanthology.org/2020.acl-main.447/) |
| BioASQ13 2025 Training 13b | 官方确认该届训练集存在。题目、参考答案和证据文献联合构成科研问答评测资产。独立交付的文献语料需另外核验，细分修订号留空。 [发布清单](https://participants-area.bioasq.org/datasets/) · [任务说明](https://www.bioasq.org/participate/challenges) |

真实案例明确了引用索引、实质文本语料、通用研究语料及评测资产的组织差别。仍缺真实可定位的生命科学语料在两轨的具体领域构成、共同用途和拆分对照，也缺仅在单轨成立的已核真实案例。五项合成反例分别复跑了 A08/A14 在 E04 合流、两轨均有条件通过、拆分可恢复、问答交付和未版本化派生语料。

## 执行记录与复跑

1. 读取基线第 225 条和上一批相邻提案。后续建议只更动该条的条件字段。
2. 并行访问八条发布者或出版机构页面，保存响应哈希和可回查证词。NLM 旧路由虽然返回 HTTP 200，页面声明停止维护，留作访问记录。实际裁决引用另外七条来源，资产载荷未下载。
3. 对真实交付角色、发布日期和覆盖范围作判断，再离线复演字段和五个合成样例。未做全量文本剖析。

[review.json](review.json) 保存完整前值、案例、待证项和合成用例。[proposed_edits.json](proposed_edits.json) 保存可复跑前后值和历史项碰撞检查。[source_receipts.json](source_receipts.json) 保存响应记录、页面中的短定位文字和证据释义。复跑使用 [verify.py](verify.py)，需要 Python 3 及包含基线提交的 Git 仓库。

```sh
python -B 02_taxonomy/science_review/g2_batch18/verify.py | cmp - 02_taxonomy/science_review/g2_batch18/verification.json
```
