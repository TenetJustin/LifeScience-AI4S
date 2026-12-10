# 第 226 条综合科学知识资源复核

固定基线 `c54f261f260ddde1aff59cca0d66c5067929f810`。A00.01.03 与 E00.01.03 保留原关系历史及「部分重叠」候选。新增一条映射条件提案。两轨节点旧值未改，G2 维持开放。

先按实际交付区分综合判断、专业名录、事实图谱、文献语料和文献索引。综合科学知识资源的候选需要分别按 A、E 的一级领域定位综合结论、依据和适用范围，再确认已有的标识与交叉引用能否在分拆后恢复原有结论与范围。可查询事实关系和独立文本集合分别对应第 224 与第 225 条的邻接边界。图谱与知识综合可以共用底层证据。同一发布如有可独立指认的交付组件，需先分别核对其科学用途。 [第 224 条](../g2_batch17/README.md) · [第 225 条](../g2_batch18/README.md)

## 真实发布对照

| 证据对象 | 核验结果 |
| --- | --- |
| IPBES Nexus 政策摘要 | 机构发布记录明确标识 v5，发行日期为 2025-06-16，具体 DOI 为 10.5281/zenodo.15673657。原存档描述联审生物多样性、水、食物及健康的关联。2024 是记录推荐的引用年，与 v5 的发行日期分开。另核实 v1 和概念 DOI 的关系。 [v5 原发布](https://zenodo.org/records/15673657) · [v1 原发布](https://zenodo.org/records/13850290) · [概念 DOI 登记](https://api.datacite.org/dois/10.5281/zenodo.13850289) |
| National Academies 《Dietary Reference Intakes for Energy》 | 2023 年共识报告的核心交付是能量摄入参考知识。专家综合、不同人群的观测与多来源证据不直接证明涉及不同一级科学领域。 [报告 DOI](https://doi.org/10.17226/26818) |
| 中国生物物种名录 2023 年版 | GBIF 记录识别为 Checklist，版次 1.1。ChecklistBank 的对应题名另有独立导入 DOI 和版本字段，两处未做载荷一致性核对。多物种覆盖和分类关系均属于专题名录的范围。 [GBIF 登记](https://api.gbif.org/v1/dataset/7e276a96-73ea-4efc-8ffb-e74ef573ef6c) · [ChecklistBank 登记](https://api.datacite.org/dois/10.48580/dfvgk.v34) |
| Cochrane CENTRAL | 官方说明其实现试验报告书目索引。索引记录不交付该领域对这些报告的综合科学判断。未锁定索引具体发行。 [发布者说明](https://www.cochranelibrary.com/central/about-central) |
| OpenBiodiv | 期刊源核实交付类别为生物多样性事实图谱。论文 DOI 不标识图谱版次，未观察到独立的专家知识综合交付。这个案例供相邻边界复看。 [期刊原文入口](https://bdj.pensoft.net/article/67671/) |

IPBES 是跨主题综合知识的实证候选。两轨分开记录科学主题可能对应的一级，例如果有直接人类健康结果，A 可考虑 A07，E 可考虑 E03。若具体食物结论分属农业和食品性质，A08 与 A14 分列，E04 在同一一级接纳这些主题。标题里的「水」需先看到与生物或生态的科学关系才计入。逐结论证据定位与拆分可重建性尚待查，候选一级未计为已证命中。真实双轨重叠和现实单轨差异均未达到验收。5 个合成反例验证了两个一级粒度、交叉引用恢复、共同登记及无结论证据定位的边界。

## 执行与复跑

- 读取固定基线和相邻提案，确认只提第 226 条映射条件的前后值。未发现同字段提案。
- 访问公开机构、出版者及其登记页。保留 12 条有效取证或阻塞记录，选择 10 条支持案例判断。IPBES 项目站返回 403，转查作者存档及 DataCite。Cochrane 候选路由返回 404，转查 Cochrane Library 的 CENTRAL 发布说明。仅使用公开元数据，没有获取研究资产载荷。
- 核定实际产品角色及可证版次，核对真实案例限制与五项合成规则。未进行真实试点或正文拆分试验。

[review.json](review.json) 保存映射原值和结构化裁决。[proposed_edits.json](proposed_edits.json) 保存候选条件的前后值及相邻提案检查。[source_receipts.json](source_receipts.json) 保存来源响应、版本定位和阻塞记录。[verification.json](verification.json) 保存离线复跑结果。

从仓库根目录使用 Python 3 和含固定基线的 Git 仓库复跑。

```sh
python -B 02_taxonomy/science_review/g2_batch19/verify.py | cmp - 02_taxonomy/science_review/g2_batch19/verification.json
```
