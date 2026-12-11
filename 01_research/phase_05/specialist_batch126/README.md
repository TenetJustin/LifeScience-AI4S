# Phase 05 第 126 批 · 环境健康综合评分与分指标复用

在固定提交 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7` 上复核 DREQ-0690。此前核过环境监测、健康估计和发布图谱的证据角色。本批取得同版字段结构和真实后续用途，维持待证。449 项待补候选仍有 316 项完成重点范围补证，余 133 项。正式准入 0 项，G2 开放。

California OEHHA 的 CalEnviroScreen 4.0 正式结果标为 2021 年 10 月版。州政府目录说明其按普查区综合环境、健康和社会经济信息。正式图层第 0 层分别定义普查区标识、单项环境与健康指标、综合分和分位字段。开放目录最近更新日期、图层服务更新日期与 2021 年研究发布版次分别识别。本批检验字段结构，键唯一性和具体业务行未经检查。[州政府目录](https://data.ca.gov/@california-office-of-environmental-health-hazard-assessment/calenviroscreen-4-0) · [官方发布](https://www.arcgis.com/sharing/rest/content/items/b6e0a01c423b489f8d98af641445da28?f=json) · [官方字段结构](https://services1.arcgis.com/PCHfdHz4GlDNAhBb/arcgis/rest/services/CalEnviroScreen_4_0_Results_/FeatureServer/0?f=pjson)

2026 年研究明确使用 4.0 版的分领域指标，并以普查区哮喘急诊率为研究结果。原著区分已发布的每万人急诊率和研究中据此推得的汇总例数。本批记录公共卫生统计及其分指标复用；作为协变量的环境暴露字段不足以证明独立的生态系统科学观测层，也没有同一用途、保留关联键后的综合评分复现对照。A07/E03 的健康用途有原证支持，R01 跨域辅助归属及独立数据类型仍待论证。[正式期刊论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13238009/)

`adjudications.psv` 保存观测单位、纳排、规则边界和原 DREQ 状态。`evidence_receipts.json` 保存五个采用来源及七个原证锚点。`retrieval_notes.json` 保存四个 HTTP 200 验证挑战、跳转循环、两个 503 和一次零结果检索。其余官方目录、发布元数据和原著可读。未请求逐条数据、精确地理记录或分发载荷。

从仓库根目录复跑。

```sh
python -B 01_research/phase_05/specialist_batch126/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 126
python -B 09_scripts/phase05/verify_scope_batches.py --through 127
```

可在第一条命令加 `--source-cache <目录>` 复查响应散列和锚点，文件名为证据收据的 `cache_key` 加 `.fetch`。
