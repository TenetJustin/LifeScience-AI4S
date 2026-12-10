# A02 与 A13 的分子及药学一级范围复核

以固定提交 e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4 为基线。两节点的定义与排除均有机械重复。本轮分别提出收录与排除的四项候选字段，保存原值、前次未采纳草案及候选值。证据覆盖普通化学标识、代谢物观察、药品监管与报告资料等已核范围。 [候选字段](preview.json) · [逐项边界](review.json)

| 实际证据角色 | 分类适用性 |
| --- | --- |
| 化学参考身份和普通样本观察 | ChEBI 原说明提供结构、命名与本体的参考语义，资料中出现一个化合物标识无法证明已测得样本属性。第 65 批的普通代谢物字典提供量纲和非检出边界，真实样本、分母和用途仍依对应发行复核。 [EMBL-EBI 说明](https://www.ebi.ac.uk/training/online/courses/chebi-quick-tour/what-is-chebi/) · [原观察复核](../../../01_research/phase_05/specialist_batch65/README.md) |
| 活性物质与已批准产品 | WHO ATC 提供活性物质分组背景，FDA Orange Book 公布药品产品以及评价范围。需分别保留成分身份、具体监管产品、适用范围和版本信息。人类治疗物质的已核直接交付可在 E03.04 评议，A 轨按 A13 的范围评议。 [ATC](https://www.who.int/tools/atc-ddd-toolkit/atc-classification) · [FDA Orange Book](https://www.fda.gov/drugs/drug-approvals-and-databases/approved-drug-products-therapeutic-equivalence-evaluations-orange-book) |
| 报告式安全监测与临床结局 | 旧 FAERS 链接本次进入 AEMS 的官方说明，页面分列相关报告式监测。项目支持安全性候选主题，具体发行、报告覆盖与事件率分母仍需证据。若患者康复或人群健康为主要成果，则依医学范围归属，药品保留观察背景。 [FDA 说明](https://www.fda.gov/drugs/surveillance-post-drug-approval-activities/fda-adverse-event-monitoring-system-aems) · [医学范围复核](../health_top_level_boundaries_next/README.md) |

四份官方页面的可定位回执和五个分类标准代码已核对。九个合成场景和三项负例用于审查字段，代码不分派真实资产。尚未在本次范围内核实全部传统分子与药学子领域、具体监管下载版以及独立临床结果。G2 开放。 [原始回执](source_receipts.json) · [机器验证结果](verification.json)

    set -o pipefail
    p=02_taxonomy/science_review/molecular_and_therapeutic_boundaries_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
    python -B "$p/verify.py" --preview | cmp - "$p/preview.json"
