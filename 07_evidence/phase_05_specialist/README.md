# Phase 05 专业研究证据索引

[定位清单](locators.tsv) 记录已核查的公开技术说明、标准、原论文和资料来源。此次检索限定在定义与观测单位所需的参考范围。

[获取回执](receipts.json) 保留请求地址、有效地址、时间、响应状态、字节数、SHA-256 和短定位。79 个定位成功，27 次返回未找到预设定位，15 次请求失败。失败与不匹配记录保留供复核，不计入条目的正向证据。没有将第三方网页全文或原始数据归档至公开仓库。

[原证解释](interpreted_fields.psv) 给出 51 项字段、研究设计和来源边界说明。实际支持的事实可按原文定位回看。DataCite 或论文题录、机构门户与已发布正式数据包的证据用途有别。

`V02-Sxx` 引用 [原 V0.2 来源表](../../01_research/phase_07a/upstream/phase05_v0.2/phase05_batch02/evidence_anchors_v0.2.csv)。`P03-SRC-25` 和 `P03-SRC-26` 继承正式登记的 [Phase 03 快照及登记号](../phase_03/registry.json)。`EDAM-OLS` 通过 [项目证据登记](../evidence_registry.json) 回查。继承来源在 [研究注册表](../../01_research/phase_05/specialist/registry.jsonl) 中保持各自状态。

需要复查时，可从仓库根目录运行 `python -B 09_scripts/phase05/collect_sources.py NEW_RECEIPTS.json`。PDF 文本定位依赖 `pdftotext`。脚本只请求本次登记的参考资料地址，并将复查结果存到新文件。
