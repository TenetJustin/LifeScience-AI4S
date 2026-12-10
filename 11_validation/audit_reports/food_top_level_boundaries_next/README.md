# A14 食品科学一级边界及 E04.06 参见

基线为 `e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4`，候选版本为 `m1-draft.1`。A14 的现行定义与排除文本逐字重复，收录文本仅复用领域名称。本轮提出 A14 的定义、收录与排除三项字段候选，保留旧定义范围、先前未采纳提案和现有三个直接子类别。[现行树](../../../02_taxonomy/m1/candidate_nodes.json) · [先前提案](../../../02_taxonomy/science_review/proposal_scope.json) · [候选及证据明细](scope_candidates.json)

E 轨将食品科学放在 E04 农业、动物健康与食品生命科学之下的 E04.06。A14 在 A 轨为一级，两者只是参见。SR Legacy 题录能正面支持两个组成末端 A14.01.01 与 E04.06.01.01 的局部共覆盖。历史跨表该末端行含有条件的既有等价项，状态为 `phase03_conditional_carried`。保留该历史记录，一级与二级整体范围仍需独立论证。7 条已登记分类标准关系保留为 `related`。ANZSRC 将 Food sciences 3006 放在包含食品学科的 30 之下，GB/T 13745 的 550 和 NSFC 的 C20 则各给出食品学科入口，反映的是各自的组织单位。[既有跨表](../../../02_taxonomy/m1/crosswalk.json) · [M1 权威核验](../../../02_taxonomy/m1/authority_audit.json)

## 已证边界

| 官方案例 | 可证的对象与边界 |
| --- | --- |
| USDA FoodData Central SR Legacy 2018-04 | 食品条目与营养素组合，含量基准为每 100 克可食部。固定发行允许定位该食品成分成果。技术说明区分分析、计算、插补等来源，单条数值的来源与准确性仍需具体核查。本轮沿用既有公开题录、技术说明及核验记录。[官方发行目录](https://fdc.nal.usda.gov/download-datasets/) · [原技术说明](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR-Legacy/SR-Legacy_Doc.pdf) |
| USDA AMS 苹果质级 | 官方质级针对商品及等级标准。只能确认等级表达和适用对象，具体食品批次的实测结果或实际评级仍需样本、批次和出处证据。[苹果等级规范](https://www.ams.usda.gov/grades-standards/apple-grades-standards) |
| FDA Nutrition Facts 标签 | 官方说明的份量、含量和每日参考值百分比属于声明语境。盒装或产品标签能保存其声明和标示基准，不能凭说明页补进具体产品实测值。将每份标示与每 100 克可食部比较时，需核同一食品、营养量、来源和份量换算基准。[FDA 指南](https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label) |
| EFSA FoodEx2 | 标准用于食品分类与描述，类别码可以帮助规范身份。同一类别码可能对应不同食品条目或样本。原机构独立报告落地页 HTTP 403，当前分别用可读的 EFSA 官方说明核作用域、出版者 DOI 登记核 revision 2 与 2015 年 5 月，报告全文尚待取得。[EFSA 官方说明](https://www.efsa.europa.eu/en/data/data-standardisation) · [版次 DOI 登记](https://api.crossref.org/works/10.2903/sp.efsa.2015.EN-804) |
| USDA 作物产量与 NHS 人群健康汇总 | USDA 固定年报按区域记录农业产出，NHS 固定 QOF 数据按基层登记人群统计临床登记率。其主要单位分别是生产统计口径和登记人群。食品名作为协变量或可能用途时，不能替代食品条目或样品的实际交付。[USDA 指定年报](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) · [NHS 指定年报](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24) |

同一固定发行若同时交付食品及人群或生产层面的实质主要结果，先核具体发行和可独立定位的组件，暂留竞争。标签、等级和分类码即便同时出现，也无法确定已做直接测量。候选只覆盖已有证据的边界，其他专业食品分支仍按原研究范围继续审查。[边界原证及影子测试](scope_candidates.json)

## 执行记录与复跑

本轮定点记录 4 个官方公开页面或注册题录的成功回执及 2 个 HTTP 阻塞回执。最初 AMS 复数路径为 404，已有正确官方路径。EFSA 报告落地页受阻时保留状态，补证来源按版次与语义分别登记。回执含 URL、时间、定位、响应哈希或真实状态。未下载食品数据、载荷、受限资料或个人记录。[获取脚本](capture_official_evidence.py) · [官方回执](official_source_receipts.json)

离线复跑使用固定 Git 的 6 条直系子边、7 条分类标准引用、7 份历史回执与 6 个公开案例。另运行 14 个分类影子案例及 5 个字段可比性案例，覆盖初级生产、同名分类、混合主要结果与份量换算尚未核实等情形。上下文通过仅表示可按已证范围对照。实值和测量等价另需验证，本轮未引入食品级判断、营养分析结果或正式路径。[实际验证记录](verification.json)

在仓库根目录执行以下命令，应取得与保存记录逐字节相同的输出。

```bash
set -o pipefail
python -B 11_validation/audit_reports/food_top_level_boundaries_next/verify.py \
  | cmp - 11_validation/audit_reports/food_top_level_boundaries_next/verification.json
```

A14 三项字段可进入独立科学复审和候选投影，E04.06 继续作为参见。实际批次质级数据、FoodEx2 版本报告原件和跨轨整体范围仍待核。G2 维持开放。
