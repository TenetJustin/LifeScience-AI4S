# A10 / E06 一级方法学边界独立复核

基线为 `a691ee78eeceeec18eac2111050a41e596e02d50`，候选版本为 `m1-draft.1`。A10 和 E06 的原定义与排除字段逐字重复，收录字段只引用领域名。本轮为两轨分别给出定义、收录及排除字段候选，共六项。分类依据、节点和边沿用既有树。保留较早独立提案及其来源，待科学复审时对照。[现行节点](../../../02_taxonomy/m1/candidate_nodes.json) · [早期提案](../../../02_taxonomy/science_review/proposal_scope.json) · [独立候选字段](scope_candidates.json)

## 边界和实证

先确定记录针对论文、方法描述、工作流、实际执行、科学数据发行还是发行内的组件，再检查主要交付与辅助角色。生命科学方法性能、适用性或可复现性可以是主要科学对象。研究使用某工具、模型或评分材料时，具体科学观察与推导结果保留自身用途和可定位的原发行。若方法和具体科学结果都是实质主要交付且分发边界未确定，保留竞争或待证。A10 延续传统专业领域依据，E06 延续宏观科学知识领域依据。[判据及案例](scope_candidates.json)

| 已定位实证 | 审查范围 |
| --- | --- |
| GeoLifeCLEF 2024 | 主办方确认独立竞赛评测。题材归属不改变赛包的主要研究任务。可读目录所列出现记录组件保留训练输入角色，独立发布未证。此前匿名请求竞赛数据目录返回 401，数据权利和独立版号继续待证。[官方赛题](https://www.imageclef.org/node/317) · [组件原证回执](../../../11_validation/audit_reports/g2_asset_identity_batch11/source_receipts.json) |
| LAB-Bench | 已存原题录支持记录其模型评测目的。未读取题库，未核真实调用、运行和输入分发，也未推定评测结果的真实性。[已存证据](../../../07_evidence/m1/source_observations.json) |
| eddy4R 0.2.0 | 出版原文和 DOI 登记均可定位生态观测数据处理方法论文。摘要明确按场景验证方法，科学观测在此为用例。本轮核验范围限于论文及其主目的，独立脚本、工作流或测试资产发行尚待具体定位。[GMD 原文](https://gmd.copernicus.org/articles/10/3189/2017/) |
| targets | JOSS 论文和 DOI 登记明确交付通用 R 流水线工具。仅此证据支持工具关系。具体生命科学方法学归属还需定位固定任务和主要验证结果。[JOSS 原文](https://joss.theoj.org/papers/10.21105/joss.02959) |
| NEON 独立观测及 USGS 推导结果 | NEON 固定点计数发行的出现记录留在观测角色。USGS 题录的主要交付是河流生态过程估计，即便使用模型也按其科学结果识别。数据 DOI 不提供方法或输入文件的独立发行证据。[NEON 固定发行](https://doi.org/10.48443/3nka-yg96) · [USGS 数据题录](https://doi.org/10.5066/F70864KX) |

Workflow Run RO-Crate 0.6 支持工作流、形式参数与具体执行分列。PROV-O 可以记录来源、活动与产出，尚需核源码引用、实际运行或输出元数据才能确认具体关联。符合工作流格式本身也不确认数据使用权或方法学归属。A10 和 E06 各复查四条权威分类引用，保留 `related`。计算、信息科学和相关专业主题提供上下文，规范与代码均不直接给出本项目的资产归属。[Workflow Run RO-Crate 0.6](https://www.researchobject.org/workflow-run-crate/profiles/0.6/workflow_run_crate/) · [PROV-O 推荐标准](https://www.w3.org/TR/2013/REC-prov-o-20130430/) · [M1 权威审计](../../../02_taxonomy/m1/authority_audit.json)

## 执行与复跑

两项新文献分别取得出版者页面及 DOI 注册题录，共四份成功回执，保存定位、时间、哈希和可核字段。初次解析 GMD 页面时，引用元标签以 DOI URL 表示标识，旧探针只认裸 DOI。修正解析后，两种格式均能绑定相同 DOI。前次回执保留；未保存或访问任何真实科学载荷。对新访问仅保存来源元数据与回执，后续重新获取时内容哈希和访问时间可能变化。[首次解析回执](initial_publication_probe.json) · [最终文献回执](publication_source_receipts.json) · [元数据获取程序](capture_publication_evidence.py)

离线复跑核对固定版本中的两个一级候选节点、10 条直系子边、8 条权威所在行、2 份溯源规范及 7 项公开案例。7 项公开案例中，3 项局部支持方法学范围，2 项支持工具或输入等辅助角色，2 项是具体领域观察或结果。16 项影子案例覆盖了实质共同结果、无法定位资产、范围不明和辅助角色的回退。规范只证其字段角色，真实运行、实际分发和方法学效果均继续待证。[实际核验记录](verification.json)

在仓库根目录执行该命令，应得到与保存记录逐字节相同的结果。

```bash
set -o pipefail
python -B 11_validation/audit_reports/methods_top_level_boundaries_next/verify.py \
  | cmp - 11_validation/audit_reports/methods_top_level_boundaries_next/verification.json
```

这六项字段可进入独立科学复审和候选投影。全部子树涵盖范围、未抽查的专业与治理方法、真实运行证据、竞赛分发和权利仍待核。G2 维持开放。
