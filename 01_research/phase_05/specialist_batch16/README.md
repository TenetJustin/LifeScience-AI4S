# A08 农田观测、园艺和农业统计范围复核

基线 `8a3453d30487912f45d4e1ba0f68fdd4d4bcc3a0`。本批共复核九条原 DREQ，均与第 2–15 批去重。初始待补重点范围的六项中，四项新增可回查范围证据，两项只获得普通植物观察的局部证据。另三项属于原注册表已重点解释的内容，独立存档复验，不计入本批新增范围。 [首次逐项复核](adjudications.psv) · [此前已证条目复验](baseline_rechecks.psv)

| 原 DREQ | 核验结果 |
| --- | --- |
| 0393 | 已记录的农业管理事件与同小区收获值可以按身份与时段连接。回顾性共变保持观察证据属性，只有原研究设计确认实际分配和可比性，才支持相应的推断。 [MIAPPE 观测单位和事件](https://pmc.ncbi.nlm.nih.gov/articles/PMC7317793/) · [USDA 农业资源调查](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Ag_Resource_Management/) |
| 0395 | 材料护照以保有机构和收藏号定位。苹果叶片等性状须绑定实际观察对象和时间，保留在独立的观测记录中。 [FAO/Bioversity 护照标准 v2.1](https://cgspace.cgiar.org/bitstreams/7947d48c-5cf1-4164-8c61-fa276d658463/download) · [UPOV 苹果描述性状，特征 7](https://www.upov.int/edocs/tgdocs/en/tg014.pdf) |
| 0403、0428 | 可追溯的批号、交接和实际质量检查可组成有证据的批次链。出生统计、畜群库存和乳产性能按各自单位与时期保存。均不能从地区／批次汇总反推出单个生物对象的观察。 [FDA 食品批次标识](https://www.fda.gov/food/food-safety-modernization-act-fsma/traceability-lot-code) · [USDA 到达检查](https://www.ams.usda.gov/rules-regulations/paca/good-delivery) · [USDA 出生与库存统计](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Cattle_Inventory/index.php) · [USDA 乳产目录](https://www.ers.usda.gov/data-products/dairy-data) |
| 0408、0409 | 仅复核公开普通植物现场图像标签及植被观察和实收量的可支持范围。现有原证未覆盖原候选的全部对象，也不能证明同一地块中植被记录与实际产量的固定版本配对。两个候选均保留待证。 [现场图像论文](https://doi.org/10.1038/s41598-018-38343-3) · [作者提交的产量比较摘要](https://api.crossref.org/works/10.1614/WT-D-16-00046.1) |

0394 的多地点多年观察、0443 的水体理化监测和 0455 的牧草营养与产出已用独立原证复验。网络覆盖、传感器现场观察和养殖水域统计的证明范围分别登记。牧草样品中实际成分与面积和期间上的产出有独立单位，保留其各自来源。 [独立复验](baseline_rechecks.psv)

17 份公开规范、原始文献、统计目录及产品元数据共支持 18 个定位。另有 8 次访问未取得可读原证，保存真实状态和已用替代途径。科学数据载荷下载 0，正式准入 0 项，G2 开放。 [证据回执](evidence_receipts.json) · [访问记录](retrieval_notes.json)

在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch16/verify.py`。核查 698 项原注册表哈希、两类复核产物中的 ID 去重、先前范围状态、证据链接及评测字段。结果须与留存的验证文件一致。 [复跑结果](verification.json)
