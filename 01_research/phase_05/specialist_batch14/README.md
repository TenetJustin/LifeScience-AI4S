# A08 土壤、园艺、牧草与林业观测证据复核

基线 `0862b18b4792aef9af4f72a0e50bbc50625b33b9`。从原注册表中独立复核九项没有在第 2–13 批逐项审改的需求。八项已取得可定位的范围证据，0425 的牧草成分与实际摄取配对保留待补。留存 14 份公开原证的 22 个定位。每项记录观察语境、纳排、实测与派生量的区分、AI 用途和独立评测条件。 [逐项裁决](adjudications.psv) · [原证定位](evidence_receipts.json)

| DREQ | 新增科学与数据边界 |
| --- | --- |
| 0398、0400、0401 | 番茄叶长等器官性状应与独立生理读数分开。设施目标状态与传感器实测各存来源。保护性设施面积和销售额在园艺普查中是不同统计单元，不能从汇总表恢复逐小区配对。建议 0398 依观察单位拆分。 [UPOV 番茄描述字段](https://www.upov.int/edocs/tgdocs/en/tg044.pdf) · [MIAPPE 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7317793/) · [USDA 园艺普查](https://www.nass.usda.gov/Publications/AgCensus/2022/Online_Resources/Census_of_Horticulture_Specialties/) |
| 0415、0419 | 土壤层位、水分深度和植物生长的同地块证据只能支持实际测量范围内的关联。NEON 将实际事件报告和场地访问属性分列。建议 0419 拆开事件日志与状态时序，比较时保留发生/报告时点、覆盖和缺失。 [USDA 土壤野外手册](https://www.nrcs.usda.gov/sites/default/files/2025-05/Field-Book-for-Describing-and-Sampling-Soils-Ver4.pdf) · [NEON 日期和事件记录元数据](https://data.neonscience.org/api/v0/products/DP1.10111.001) |
| 0421、0425 | 资源投入、实际产出与环境绩效必须先确定经营单位、时期、统计权重及分母。Feedipedia 成分表说明平均值、预测值及样本数属于总体参考，不能当作饲料批次实测。0425 仍缺与实际摄取记录的独立对应证据。 [USDA 多阶段 ARMS](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Ag_Resource_Management/) · [联合国 SDG 2.4.1](https://unstats.un.org/sdgs/metadata/files/Metadata-02-04-01.pdf) · [Feedipedia 苜蓿成分表说明](https://www.feedipedia.org/node/275) |
| 0449、0454 | 林木材料证书和种源关系属于身份元数据。种质护照的收藏号须与保有机构共同定位，草类资料仍以本源标识和材料出处为准。森林管理事件和木本植物复测是独立记录，必须找到实际作业时空、林分与个体的对应证据。 [林木材料身份历史公报](https://www.legislation.gov.uk/eudr/1999/105/pdfs/eudr_19990105_adopted_en.pdf) · [FAO/Bioversity MCPD v2.1](https://cgspace.cgiar.org/bitstreams/7947d48c-5cf1-4164-8c61-fa276d658463/download) · [NEON 植被结构](https://data.neonscience.org/api/v0/products/DP1.10098.001) |

23 次未直接采用的访问保留实际状态、正文是否完整及替代证据。林业统计服务的历史手册入口本轮受访问限制，采用可读的独立事件与林木观测产品元数据。MCPD 初次 PDF 响应不完整，延长公开请求时间后取得完整原件。局限保留在各条目的实际资料及科学设计范围内。未下载科学数据载荷，正式准入 0 项，G2 开放。 [访问回执与限制](retrieval_notes.json)

从仓库根目录执行 `python -B 01_research/phase_05/specialist_batch14/verify.py`。核对原 698 项注册表哈希、历史 ID 去重、逐项证据、参考单位和研究处置状态。脚本从留存回执复跑，不重新请求网络。 [验证结果](verification.json)
