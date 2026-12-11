# G2 复判 · 跨动物类群资料与比较研究

基线为 `0862b18b4792aef9af4f72a0e50bbc50625b33b9`。复判 S04 与第 54、56、58 条。A05.03 及子节点当前“只有单个类群研究”的排除过宽：真实的同一大类群内多物种比较也可能属于该支系。12 项字段前后值待主线核查应用。 [历史裁决](../g2_batch1/adjudications.json) · [逐项裁决](review.json) · [拟议修订](proposed_edits.json)

| 实证 | 候选处置 |
| --- | --- |
| 138 个鸟种飞行速度 | 一项独立原始研究在鸟纲内比较飞行速度和形态等科学变量。支持 A05.03.02 / E01.07.05.02，能够检验只用单个大类群便排除比较主题的旧规则。 [PLOS 原文](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0050197) |
| 474 个物种最大速度研究 | 论文主要结果是跨类群、运动方式和生态系统的动物体重与最大移动速度关系，候选为整体功能比较。未用摘要推定全部样本物种和数据许可。 [Nature Ecology & Evolution 原文](https://www.nature.com/articles/s41559-017-0241-4) |
| EltonTraits 1.0 | 版本登记描述鸟类和哺乳类的物种摄食性状汇编，范围仍在脊椎动物。候选仅针对可核实的整体性状范围。亲缘或生态应用可根据实际派生结果另判。 [版本集合](https://api.datacite.org/dois/10.6084/m9.figshare.c.3306933.v1) · [原出版物](https://doi.org/10.1890/13-1917.1) |
| AnAge Build 15 | 官方版本相同的蜜蜂、大山雀记录支持统一生命史主题下有无脊椎和脊椎动物。浏览器同时列出动物和其他界，主归暂缓的是未切分的完整发行。动物范围可作组件候选，尚无独立动物文件版。 [版本说明](https://genomics.senescence.info/species/) · [类群浏览](https://genomics.senescence.info/species/browser.php) · [昆虫条目](https://genomics.senescence.info/species/entry.php?species=Apis_mellifera) · [鸟类条目](https://genomics.senescence.info/species/entry.php?species=Parus_major) |
| GBIF Backbone Taxonomy | 登记为名称整合所用的管理分类和 Checklist，范围判断与动物整体功能、比较研究分开。 [GBIF 登记](https://api.gbif.org/v1/dataset/d7dddbf4-2cf0-4f39-9b2a-bb099caae36c) |

第 54、58 条保存条件同范围，第 56 条维持空关系。AnAge 补入正向组件证据，独立动物范围明确且固定版可核的跨类群汇编仍待证。未取得数据载荷或验证文件许可。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch11/verify.py | cmp - 02_taxonomy/science_review/g2_batch11/verification.json`。复跑检查六项原证、两个合成反例、三个原映射状态及 12 项前后值。G2 保持开放。 [来源回执](source_receipts.json) · [实际复验](verification.json)
