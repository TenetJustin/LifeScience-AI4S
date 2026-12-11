# A06 / E02 一级生态领域边界独立复核

基线为 `07cb124ce765d277cece1598f916a35cef514774`，候选版本为 `m1-draft.1`。两轨的现行排除文本逐字重复各自定义，收录文本以领域名代替可检验条件。本轮给出 A06、E02 各两项独立审查字段，保留现行分类依据、定义和树结构。早期独立提案已提供排除措辞，本轮把该提案与新增字段分开保留，其中未经本轮复核的条款仍待专项审查。[现行节点](../../../02_taxonomy/m1/candidate_nodes.json) · [早期提案](../../../02_taxonomy/science_review/proposal_scope.json) · [复核及字段候选](scope_candidates.json)

## 分界依据与证据

以可定位发行或组件的主要交付、观测单位或推导单位为分界。经营场地、设施或模型可以是生态研究的场景和出处。仅有场地或工具信息时，生态结果仍待证。若同一发行同时交付两个实质主要结果，且无法证实可分开的发行或组件，保留竞争归属。对 A 与 E 分别使用各自领域依据，保留原路径层级及现有候选关系。[规则和影子测试](scope_candidates.json)

| 边界 | 本轮可支持的判断及原证 |
| --- | --- |
| 野外出现、群落与生命历史 | NEON 的指定版本支持观测到的鸟类出现组件。BioTIME 的一个版本 DOI 同时可落实到产品 2.0 和仓储 v4，提供群落样本事件内的丰度信息。新近纪化石 v1.0 支持带时代约束的化石出现。未检、直接相互作用、演化速率与已证亲缘仍分别待证。[NEON](https://doi.org/10.48443/3nka-yg96) · [BioTIME](https://zenodo.org/records/15222193) · [化石出现](https://zenodo.org/records/24168231) |
| 农林经营与生态恢复 | FAO 年度木材生产栏及 USDA 农作物面积和产量均交付经营指标。公开统计栏位的身份只能定位到栏位。海藻冠层固定 v1 同时有环境关联结果和自然恢复记录，两套竞争子路径均留在各自同一一级领域，仍需保留子路径竞争及因果不确定性。[FAO 统计表](https://www.fao.org/forestry/statistics/data/en) · [USDA 指定年报](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) · [冠层恢复 v1](https://zenodo.org/records/14537845) |
| 人群和设施 | NHS 指定年报的事件数量描述服务使用，单位与人群人数或野外样点不同。设施运行量与在设施场地交付的独立生态观察在影子记录中分别验证。真实设施案例及人群暴露与生态并列结果仍待核。[NHS 指定年报](https://digital.nhs.uk/data-and-information/publications/statistical/hospital-admitted-patient-care-activity/2023-24) · [影子案例 F03、F04、F11、F12](scope_candidates.json) |
| 物理背景、科学估计与评测 | NOAA 古气候档案提供温度代用量。USGS 河流题录直接交付生态系统过程估计，元数据所列覆盖期和独立版本字符串分开保留，输入也要独立记录。GeoLifeCLEF 2024 官方页证明其标准化预测评测任务。赛题涉及物种分布不足以赋予整包生态观测角色，可独立定位的观察发行按其实际交付复核。[NOAA 题录](https://doi.org/10.25921/4ry2-g808) · [USGS 题录](https://doi.org/10.5066/F70864KX) · [GeoLifeCLEF 官方赛题](https://www.imageclef.org/node/317) |

每轨 5 个已登记的权威标准引用继续保留为 `related`。GB/T 13745 的 18044 与 NSFC 2026 的 C03 支持生态学定位。ANZSRC 2020 的 3103 与 3104 支持生态和演化主题，其中 3103 的定义明确排除其环境应用。OECD FORD 1.6 是较广的生物科学口径。上述分类单位与项目的实际资产交付单位有别。对保护与恢复边界的细化使用已定位研究产出，尚无依据将任一标准行判为等价或包含。[M1 权威审计](../../../02_taxonomy/m1/authority_audit.json) · [GB/T 13745](https://openstd.samr.gov.cn/bzgk/std/viewGbImg?fileName=9k4eticRDu6WguHQ49m2otNCp3eB5k5Rn9kV0qCFzNQMJI%2FQg%2FpEk9YdPhzq%2Bho3) · [NSFC 2026](https://www.nsfc.gov.cn/u/cms/www/202601/161714171ug2.jpg) · [ANZSRC 工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [OECD 2015 表 2.2](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf)

## 复跑和待核

使用固定 Git 读取两棵候选树记录及 8 条直系子边、10 条权威关系记录、10 个公开题录案例及其 18 份获取回执。5 个题录支持局部生态范围，另 5 个支持相邻角色或背景区分。14 个影子案例覆盖身份缺失、未知科学角色和混合主要结果。复跑核了历史回执的官方 URL、摘要、版本信息及原分类角色，可凭存档哈希回查。原件未重新联网请求，真实资产载荷和未抽查的子树边界继续待核。[已保存的核验输出](verification.json)

在仓库根目录执行以下命令，输出应与核验记录逐字节一致。

```bash
set -o pipefail
python -B 11_validation/audit_reports/ecology_top_level_boundaries_next/verify.py \
  | cmp - 11_validation/audit_reports/ecology_top_level_boundaries_next/verification.json
```

本轮四个字段仅可进入独立科学复审。当前建议先保留两套方案及全部竞争记录，之后对在同一固定发行中并列经营、生态或人群结果的案例单独核查交付身份。G2 维持开放。
