# Phase 05 第 54 批 · 海洋站点时序与综合图谱边界

固定基线 `f9e5a9112345180d4f1115c71a9680a7bbe7130b`。与第 2–53 批排重后复核两条原 DREQ，一条获得限定范围补证，一条继续待证。仅保留公开元数据与已发表文字证据。未获取科学数据行、附件、敏感信息或操作资料。正式准入为零，G2 保持开放。

- **DREQ-0626** 西英吉利海峡 L4 的确切观测发布与多年度父集合均可定位。发布字段明示日期时间、水层、普通钙质微藻类群总丰度和离散度，以水体体积为分母。对照时序须先按站点、水层、时间窗及分母对齐。类群层观测未经本批重新鉴定到物种，逐时覆盖、缺失、配对及单体记录也未复核。 [观测成员 PANGAEA 元数据](https://doi.pangaea.de/10.1594/PANGAEA.774288?format=metadata_jsonld) · [成员注册与父级关系](https://api.datacite.org/dois/10.1594/pangaea.774288) · [多年度父集合](https://api.datacite.org/dois/10.1594/pangaea.756537)
- **DREQ-0690** 授粉缺口原著在同一地区层模型链明确评估农业产量差距及人群健康估计，对照候选范围为 A08/A07 与 E04/E03。生态授粉作为模型和实证背景；独立发布的种群观测层未核。区域健康结局是反事实估计，观测对象与科学用途应单独标识。现有原文未证独立可查询图谱的具体发布身份，也未证分拆后能否保留原共同任务。保留 R01 既有条件与待证状态。 [公开原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC9749483/) · [R01 既有审查](../../../02_taxonomy/science_review/g2_batch20/README.md)

## 产出和复跑

- `adjudications.psv` 保存各原 DREQ 的观察和评价单位、纳排定义、适用范围、证据引用与缺口。
- `evidence_receipts.json` 保存四份实际读取的正式公开响应及七个锚点。响应哈希、成员 DOI、集合关系与发布时点独立登记。编号版本未声明。
- `retrieval_notes.json` 保存 15 个未采用的正式记录、窄查询或入口结果。另行核到的 Helgoland Roads 2015 成员标记为受限访问，未下载。L4 备选论文 DOI 正文入口返回 403，观测证据取自独立正式数据元数据。
- `verify.py` 可离线复核结构、基线、排重、成员和父 DOI、原证关联及待证延续。通过 `--source-cache` 可按原响应缓存验证字节和哈希。`verification.json` 和 `scope_reconciliation.json` 保存复跑结果。累计候选范围补证由 243/449 增至 244/449，余 205 项。

从仓库根目录执行。

```sh
python -B 01_research/phase_05/specialist_batch54/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 54
```
