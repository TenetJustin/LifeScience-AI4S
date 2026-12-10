# A01 一级非操作性编目边界复核

基线为 `a7c91780fdef17815ab50d9ad371e945faea3957`，候选版本为 `m1-draft.1`。现行 A01 的定义与排除字段逐字重复。本轮只提交可附记的收录和排除候选片段。原定义、早期未采纳提案、分类依据及四条直系子边保留。两项片段需要独立科学复审，适用范围限于已经核对的安全编目边界。[节点表](../../../02_taxonomy/m1/candidate_nodes.json) · [历史提案](../../../02_taxonomy/science_review/proposal_scope.json) · [候选片段和作用域](scope_candidates.json)

## 可证范围

- 独立编目的必要条件是能够定位真实公开档案或明确界定的记录范围，并能确定自然发生的动物代际关系本身属于主要交付。NOAA 公页证明自然动物可按母系社会群组描述，这一层次只提供群组语境。公开群组标签、同群活动或分类学层级不足以作为任何单条关系的证据。[NOAA Fisheries 物种页](https://www.fisheries.noaa.gov/species/killer-whale)
- 2019 年公开论文确认引用了自然动物的历年观察档案，也说明分析使用的代际角色。论文自身主要研究结局是存活，论文的 DOI 定位的是这项公开研究。档案的独立发行、版本及记录范围依然待证，未核任何单条关系。出版社页面返回 HTTP 403，用正式文献库的同一篇公开文章和 Crossref 登记补证。两份渠道回执只计作一个已确认科学作品；若今后定位历史档案的镜像，仍须先核同一固定对象与版本。[正式文献库转载](https://pmc.ncbi.nlm.nih.gov/articles/PMC6936675/) · [DOI 登记](https://api.crossref.org/works/10.1073/pnas.1903844116)
- 美国 Census 的 ACS 2023 五年表 B11001 元数据明确是住户类型的总数估计。人口或家庭类型统计的单位属于汇总层次。未请求估计值或个人资料，不能由公开汇总推定某条记录存在或某两个相邻条目有亲属关系。[美国 Census 公开表元数据](https://api.census.gov/data/2023/acs/acs5/groups/B11001.json)
- ANZSRC 31、3105、GB/T 13745 的 180、NSFC 2026 的 C06 和 OECD FORD 1.6 仅用于核对标准标题、层级和版本。五项保持 `related`，这些学科标题不能证明档案身份、实际记录范围或等价映射。[权威引用审计](../../../02_taxonomy/m1/authority_audit.json)

## 执行与复跑

新增四份成功公开回执、一份原出版途径的 HTTP 阻塞回执。只保存链接、访问时间、哈希、定位结果和作用域，未取任何数据载荷。4 项公开案例中，3 项只能支持相邻科学内容或背景，1 项档案身份待证。另有 12 项影子编目及 6 项历史身份影子验收，覆盖同母本、镜像、不同版本、仅被引用、汇总与单条记录边界，以及混合主要结果的竞争状态。影子中的局部编目正例没有转成真实资产。分类体系的全域范围及未抽查分支仍待独立审查，G2 继续开放。[公开证据回执](source_receipts.json) · [限定获取脚本](capture_public_metadata.py) · [实际复验](verification.json)

在仓库根目录运行下列命令，验证应与已保存记录逐字节一致。离线回放不重新获取网页。

```bash
set -o pipefail
python -B 11_validation/audit_reports/heredity_top_level_boundaries_next/verify.py \
  | cmp - 11_validation/audit_reports/heredity_top_level_boundaries_next/verification.json
```
