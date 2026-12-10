# 传统与新兴生命科学方向覆盖复核

本轮独立复判 5 组传统学科、跨领域方法与科研评测，逐组核对 Phase 03 历史缺口、m1-draft.1 入口、权威分类排除项和外部资料角色。14.02 部分完成。全面学科覆盖、科学评审及关卡继续开放。 [逐案记录](review.json) · [原始证据](source_receipts.json)

| 样例 | 实际范围和处置 |
| --- | --- |
| 放射生物学 | m1 候选已有两个直接细胞和组织入口。国标放射生物学原表含细胞、分子和整体等下位体例，支持入口保留及跨层检索。联合国公开材料是机制与风险推断综述。资料标题中的「生物机制」无法确认交付含直接观测。 [UNSCEAR Annex C](https://www.unscear.org/unscear/en/publications/2020_2021_3.html) · [国标证据注册表](../../../07_evidence/evidence_registry.json) |
| 林学与森林生态 | ABS 原始详表 3007 含森林多样性、森林生态系统和林木生理，明确排除自然环境中的非生产性森林管理。A/E 林木生产候选与 3007 部分重叠。USFS 项目公开入口此次返回 403，Crossref 只证对应 2010 年 v4.0 使用文档。 [ABS 工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [USFS 旧版文档](https://doi.org/10.2737/rmrs-gtr-245) |
| 植物物候 | 国家物候网门户可定制物候资料。整株直接事件可为植物发育候选，局部器官形态序列和景观季节指标分别取证。项目元数据说明支持此项边界，具体科学单位仍需固定发行补证。 [Nature’s Notebook](https://www.usanpn.org/nn) · [观察数据说明](https://www.usanpn.org/data/observational) · [S14 继承复核](../../../02_taxonomy/science_review/g2_batch14/README.md) |
| One Health | m1 已有跨域标签与主要交付规则。WHO 原文支持整合健康概念。项目自行制定两部门与共同问题、可追溯联结条件，同门户合列缺少联结证明。 [WHO 定义](https://www.who.int/health-topics/one-health) · [联合行动计划](https://www.who.int/publications/i/item/9789240059139) |
| 生物多样性预测评测 | GeoLifeCLEF 2024 用科学记录构造评测。仅出现资料无法给出真实缺失。ABS 4602 明确排除机器学习，4611 又排除特定应用领域的机器学习。两个方法叶的 4602 可作一般背景，提出 4611 相关参见候选。独立出现资料按物种分布审查。 [竞赛项目](https://www.imageclef.org/node/317) · [ANZSRC 发布页](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/latest-release) |

2026-12-10 UTC 回查官方页面和 ABS 机器工作簿，保存实际响应时间、状态及内容摘要。重取工作簿的 SHA-256 与 Phase 01 保存值相同，逐行核对原表第 3 与第 4 工作表相关格。下载范围为公开文献题录、网页和官方标准工作簿。保存最小引文，由发布机构链接追溯原文。可选运行参数 --workbook 用于校验标准文件和单元格。 [验证程序](verify.py) · [执行结果](verification.json)

    python -B 11_validation/audit_reports/traditional_emerging_coverage_next/verify.py
