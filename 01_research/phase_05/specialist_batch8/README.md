# A08 农业、林草与渔业资源监测的专业证据复核

基线 `397589817c8200f403ae444841b4043424b30d31`。从原 A08 候选库选取九项尚待重点范围证据的观测及其派生需求，保留原 DREQ ID、同期独立复核和历史体例。本次均取得可定位的范围证据，三项建议按观察单位或证据性质拆分。记录涵盖观察单位、必要科学上下文、纳排、评测单位、参考和切分条件以及 AI 使用边界。正式准入 0 项，G2 开放。 [逐项裁决](adjudications.psv)

| 原 DREQ | 已核实的关键区分 |
| --- | --- |
| 0413、0414 | 土壤理化与养分原值依样点和层位核对。根区水量平衡中的灌溉项、来源可追的实际灌溉事件与定深含水率是不同类型。NEON DP1.00094.001 公开说明对传感器深度文件有更正，字段不能用产品全局范围代填。 [USDA 土壤手册 v4.0](https://www.nrcs.usda.gov/sites/default/files/2025-05/Field-Book-for-Describing-and-Sampling-Soils-Ver4.pdf) · [FAO 水量平衡定义](https://www.fao.org/4/x0490e/x0490e0e.htm) · [NEON 元数据](https://data.neonscience.org/api/v0/products/DP1.00094.001) |
| 0416、0420 | 农田物种组成须保留调查事件、指定分类群和努力量，空缺记录不能视为未检出。遥感资产与地面性状需要真实空间和时间匹配、各自来源及独立参考。遥感分类置信度不能作为独立评测准确率。 [Darwin Core](https://dwc.tdwg.org/terms/) · [NASA HLS](https://hls.gsfc.nasa.gov/data-products/) · [USDA CDL](https://www.nass.usda.gov/research-and-science/cropland/release) |
| 0446、0447、0448 | ICES 的作业、长度计数与测龄记录分别有明确数据单位。调查丰度及年龄结构建议拆分。商业捕捞量与同口径努力量在可核查配对时保留，派生比率、种群评估估计、评估参考点和最终状态判定分别追溯。 [ICES 调查服务文档](https://datras.ices.dk/WebServices/Webservices.aspx) · [FAO 努力量规范](https://www.fao.org/cwp-on-fishery-statistics/handbook/capture-fisheries-statistics/fishing-effort/en/) · [NOAA 评估状态与参考点](https://www.fisheries.noaa.gov/national/sustainable-fisheries/status-stocks-2024) |
| 0452、0456 | 林木个体结构实测、林分尺度推断、草地样带干重与跨期生产力具有不同单位及证据。两项建议拆分，可通过真实时间与空间键关联。 [NEON 林木结构元数据](https://data.neonscience.org/api/v0/products/DP1.10098.001) · [NEON 草本干量元数据](https://data.neonscience.org/api/v0/products/DP1.10023.001) |

可用来源为 15 份官方规范、原始出版或产品元数据，共 24 处精确定位。另有 19 个未采纳作为本批证据的尝试，含可用导航入口、未提供正文、代理连接受阻与站点错误，均登记实际结果和替代定位。三条 NEON 回执读取产品描述及公开状况。待证的资料实例包括单独可查的 HLS—农田现场配对和农田灌溉事件—土壤传感器配对。依据本轮权威原文可界定其纳排条件。 [证据定位](evidence_receipts.json) · [访问记录](retrieval_notes.json)

从仓库根目录运行 `python -B 01_research/phase_05/specialist_batch8/verify.py`。检查 698 项原注册表哈希、先前第 2 至 7 批的 ID 去重、来源回执和逐条证据链接，复现本批九项候选范围及三个处置差异。原始下载仅限来源文本、标准及元数据，本批数据载荷获取量为 0。 [实际复验结果](verification.json)
