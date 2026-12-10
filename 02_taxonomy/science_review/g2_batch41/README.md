# G2 独立科学复核 · 农林牧渔生产与自然生态

固定基线 `a691ee78eeceeec18eac2111050a41e596e02d50`。A08、E04 的定义与排除字段原文相同。本批分别拟定定义、收录和排除，按可独立定位的交付科学对象区分生产统计和自然生态结果。A08 的既有育种及动物健康范围继续待专项审查。E04 仍含食品科学子域，A 轨食品科学在 A14。两轨在已核生产统计上共享候选范围，其他一级边界分别审查。 [既有一级投影](../first_level_scope_projection_next/README.md)

## 正式发行对照

| 发布对象 | 支持的实际交付 | 候选边界 |
| --- | --- | --- |
| 《Agriculture in the United Kingdom 2024》第 7 章，2025 年 7 月 10 日发行 | Defra 表 7.1 所列作物生产、生产价值、供应及用途是不同栏目 | 已定位的作物生产组件进入 A08/E04 生产范围。独立供应贸易和用途指标另审。 [年报](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2024) · [作物原章](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2024/chapter-7-crops) |
| 同一版第 8 章 | 表 8.1a 的畜产生产结果可回查 | A08/E04 的畜牧生产结果。食品加工、独立动物健康结果按各自证据判定。 [畜牧原章](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2024/chapter-8-livestock) |
| 《Forestry Statistics 2025》第 2 章，2025 年 9 月 25 日发行 | 英国原木供给和后续加工量在同章列出，各有统计口径 | 可定位的原木经营产出进入 A08/E04。环境监测与加工产品分开核查。 [年刊](https://www.forestresearch.gov.uk/tools-and-resources/statistics/publications/forestry-statistics/forestry-statistics-2025/) · [自产原木原章](https://www.forestresearch.gov.uk/tools-and-resources/statistics/publications/forestry-statistics/forestry-statistics-2025/2025-2-uk-grown-timber/) |
| 《Scottish Fish Farm Production Survey 2024》，2025 年 10 月 28 日发行 | ISBN 9781806432561 的报告以授权养殖经营主体为调查对象，交付养殖生产、价值、就业等统计 | A08/E04 只在此判定养殖产出范围，其他指标分别审查。 [苏格兰政府原发行](https://www.gov.scot/publications/scottish-fish-farm-production-survey-2024/) |
| 《UK Sea Fisheries Statistics 2024》商业上岸章节，2025 年 12 月 2 日发行 | Marine Management Organisation 登记商业捕获的上岸统计。2026 年 10 月 6 日更新日志记录格式更正，发布页列有 V2 文件名 | 野生动物商业捕捞产出仍在 A08/E04。上岸指标与自然鱼类种群丰度及人工养殖产量分别保存。当前核验只定位发布页的版本标识。 [官方发行及修订记录](https://www.gov.uk/government/statistics/uk-sea-fisheries-annual-statistics-report-2024) |
| 《Wild bird populations in the UK and England, 1970 to 2025》，2026 年 10 月 13 日发行 | Defra 按调查估计野鸟种群指数，农田及林地是生境分组 | A06/E02 自然生态候选。该指数可研究种群趋势，农业产出和管理效果须另有科学资料。 [固定发布](https://www.gov.uk/government/statistics/wild-bird-populations-in-the-uk/wild-bird-populations-in-the-uk-and-england-1970-to-2025) |

原木章节曾定位到会跳转至 **2021** 年章节的旧式地址，HTTP 成功返回也未满足版次条件。改用 2025 年刊明确指向的章节链接。森林自然过程沿用既有碳交换案例。经营地块的碳通量先按生态过程判断，已经核实且可单独定位的经营记录可参见 A08/E04。混合统计包在组件不能独立识别时仍保留竞争归属。 [既有森林生产和生态复核](../g2_batch7/README.md)

## 执行与复现

八份正式出版页响应和一个实际返回旧版的响应都留有时间、字节及 SHA-256。本次验证覆盖 6 个正式出版或组件、2 个既有对照和 9 个合成边界。三组早先一级候选合计已复核 6 个节点。把本批 2 个节点加入候选记录后，22 个待复核的一级节点中已有 8 个提出修订，另外 14 个缺专项复核。这是研究候选计数，当前树和 G2 保持原状。

| 文件 | 说明 |
| --- | --- |
| `source_receipts.json` | 官方原文定位和实取回执，包含 2021 版误返与正确替代 |
| `review.json` | 正式案例、既有案例、合成控制及未核范围 |
| `proposed_edits.json` | A08 和 E04 的 6 项前后值、旧提案与相关节点 |
| `verification.json` | 实际离线验证结果 |
| `verify.py` | 从固定 Git 提交与本批 JSON 复跑 |

在仓库根目录执行。

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch41/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch41/verification.json
```

核验时同时使用 `--response-dir` 检查已取得的发布页响应大小及哈希。未下载统计附件和研究数据、未核数值更正、未取得地点级记录。育种、动物医护、加工和农业管理的科学细分继续待专项复核。
