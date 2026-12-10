# A08 农业观测和生产统计专业证据复核

以 `a94b822d59341980d6df68a0920a4e8435254f30` 为固定基线。补齐原 A08 的九项候选范围证据，均未与第 2–11 批重复。保存 14 份可回查原证和 21 个定位。每项保留科学观测对象、上下文、纳排、统计单位、评测参考及 AI 使用范围。 [逐项复核](adjudications.psv) · [原证定位](evidence_receipts.json)

| DREQ | 复核后的科学边界 |
| --- | --- |
| 0389、0390 | 区域作物进度是达到阶段的百分比，个体物候由其实际观测窗取得。USDA Objective Yield 区分直接计数、称重和按面积扩展。建议 0390 将实收小区量值与统计推定产量分开，保留原面积标准化链。 [USDA 作物进度](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Crop_Progress_and_Condition/index.php) · [USDA 客观产量](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Objective_Yield/index.php) |
| 0391、0399、0402 | 影像尺度、对象身份和独立参考值须同时可回查。苹果可采与食用成熟有不同定义，发运和到达检验时钟也有各自语义。UPOV 此处仅引用适用苹果的观察性状定义。 [MIAPPE 1.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7317793/) · [PlantCV 尺度及派生读数](https://plantcv.readthedocs.io/en/stable/analyze_size/) · [UPOV TG/14/10](https://www.upov.int/edocs/tgdocs/en/tg014.pdf) · [USDA 到货检查](https://www.ams.usda.gov/rules-regulations/paca/good-delivery) |
| 0417、0418 | US-Ne1 的登记明确农业站点与公开 DOI。交换量须与实际田块足迹及期间核对。G2F 2018 登记显示田间表型包含天气与土壤组件，实际配对仍要测时间和地块键。两个 DOI 的独立版本字段均未披露。 [US-Ne1 登记](https://api.datacite.org/dois/10.17190/AMF/1246084) · [G2F 2018 登记](https://api.datacite.org/dois/10.25739/anqq-sg86) |
| 0430、0457 | 动物本体福利观察与场级风险代理具有不同的评估单位。草地管理记录、样带干量和期间生产力需要各自出处及共同样地和时段。本批证据支持划界，草地具体事件—生产力发布对仍待逐例确认。 [EFSA 奶牛福利资料原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10186071/) · [NEON 草本干量元数据](https://data.neonscience.org/api/v0/products/DP1.10023.001) · [USDA LTAR 草地监测站点](https://ltar.ars.usda.gov/sites/cper/) |

15 次未用作直接原证的访问保留具体记录。EFSA 出版页返回 403 后，从 NCBI 找到公开原文。OpenAgrar 表面显示 HTTP 200，内容实际是安全检查页，已排除。美国农业统计、植物观测词汇和草地项目的替代证据仅支持其原有范围。科学数据载荷下载 0，正式准入 0，G2 保持开放。 [访问记录](retrieval_notes.json)

从仓库根目录运行 `python -B 01_research/phase_05/specialist_batch12/verify.py`，复现原 698 项注册表哈希、历史批次去重、证据绑定、逐项评测条件及 0390 候选处置差异。程序使用留存回执，不重新请求外部来源。 [复跑结果](verification.json)
