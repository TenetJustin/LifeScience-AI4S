# G2 复判 · 整库、临床组件与独立发行

执行 `python -B 02_taxonomy/science_review/g2_batch9/verify.py --preview` 可输出候选节点及 S18 规则预览，先验证前值和范围案例，正式分类注册表按原状态保留。

固定基线 `631d8306ee64780125f63ae0546843b194df472c`。本批复审 S18 及第 129、133 条，区分有官方范围的内部组件与取得独立数据集身份。两条映射保留条件同范围，六项字段修订待主线采纳。 [原冲突](../../m1/conflict_review.json) · [前后值](proposed_edits.json) · [逐项裁决](review.json)

| 固定对象 | 范围裁决 |
| --- | --- |
| MIMIC-IV 3.1 | 固定版 DOI `10.13026/kpb9-mt58` 有 `hosp` 与 `icu` 两个来自不同系统的模块。全包走综合病历候选 A07.08.03 / E03.03.02.03，需凭证及数据使用协议。 [发布方](https://physionet.org/content/mimiciv/3.1/) · [版本登记](https://api.datacite.org/dois/10.13026/kpb9-mt58) |
| MIMIC-IV 3.1 的 ICU 组件 | 根据固定版数据说明和 MIT 组件文档，按急诊与重症的范围作组件候选 A07.07.02 / E03.03.01.02。目录访问 403，独立发行身份和文件级信息留空。 [母版数据说明](https://physionet.org/content/mimiciv/3.1/) · [组件文档](https://mimic.mit.edu/docs/iv/modules/icu/) |
| MIMIC-IV-ED 2.2 | 独立 DOI `10.13026/5ntk-km72`，用于急诊记录的候选主路径有原证。访问需凭证和协议。可与 MIMIC-IV 关联的依据不锁定具体的跨版配对。 [公开发行信息](https://physionet.org/content/mimic-iv-ed/2.2/) · [版本登记](https://api.datacite.org/dois/10.13026/5ntk-km72) |
| MIMIC-IV Clinical Database Demo 2.2 | 独立 DOI `10.13026/dp1f-ex47`，是含住院与 ICU 范围的 Demo，走综合病历候选。发布页给出的 Open Database License v1.0 适用于 Demo，其他发行的条款各自登记。 [Demo 发布信息](https://physionet.org/content/mimic-iv-demo/2.2/) · [版本登记](https://api.datacite.org/dois/10.13026/dp1f-ex47) |
| 概念 DOI | `10.13026/07hj-2a80` 关联多项版本记录，研究归属和权限须绑定具体发行。 [概念登记](https://api.datacite.org/dois/10.13026/07hj-2a80) |

组件的重症方向与母包的综合方向可同时记录，通过组成关系保留来源。无可复验范围的本地筛选、来源混杂的版本拼接保持待证。受控数据文件、跨版兼容与数据权利须逐一核实。未尝试取得研究数据载荷。 [来源回执](source_receipts.json)

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch9/verify.py | cmp - 02_taxonomy/science_review/g2_batch9/verification.json`。复跑会检查六项准确前值、三个发行的 DOI 及版本、五项来源案例和两个合成近邻。G2 开放。 [实际复验](verification.json)
