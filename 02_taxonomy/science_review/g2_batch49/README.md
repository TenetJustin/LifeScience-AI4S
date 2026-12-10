# G2 独立科学复核 · 林草生产与森林生态二级范围

固定基线 `8a125893bb43afdc23e9fa00577d64372306365a`。从 03.02 二级待审清单复核 A08.08 和 E02.03。本批建议只细化 A08.08 的排除范围。已有第 98 条、林木生产第 171 条、E02.03 第 44 批的候选收录和两轨树结构维持原状。 [二级待审清单](../../../11_validation/audit_reports/phase03_level_two_acceptance_next/README.md) · [景观研究复核](../g2_batch44/README.md)

## 新发布对照

| 官方出版及版本 | 可定位的主要交付 | 候选判断 |
| --- | --- | --- |
| ONS《Woodland natural capital accounts, UK》，2024 年 5 月 15 日 | 同一公报同时列出源于 National Forest Inventory 的生态状态指标，以及木材和木质燃料的价值估计 | 对具有独立定位的林地状态指标，按 A06.04/E02.03 生态主题初审。木材价值属于独立经济核算，仍需专门产出证据才能当作林木生产记录。整份公报保持混合范围。 [ONS 固定公报](https://www.ons.gov.uk/economy/environmentalaccounts/bulletins/woodlandnaturalcapitalaccountsuk/2024) |
| Forest Research《Forestry Statistics 2025》第 4 章，2025 年 9 月 25 日 | 原章节分别列出森林碳存量、固碳统计和 Woodland Carbon Code | 区分森林库存、固碳量与计划登记或核算。须另核实际生态交换及管理结果。第 2 章的原木供给为另一项可定位生产统计。 [官方年刊目录](https://www.forestresearch.gov.uk/tools-and-resources/statistics/publications/forestry-statistics/forestry-statistics-2025/) · [碳统计原章](https://www.forestresearch.gov.uk/tools-and-resources/statistics/publications/forestry-statistics/forestry-statistics-2025/2025-4-carbon/) |

同一林地可提供经营产出、生态状态、碳量及景观关系。归类取决于实际发布及主要科学结果。第 41 批证实英国 2025 年林业年刊原木供给的生产口径。第 7 批核实 FAO 按首要生产用途登记的面积，能标明用途，实际产出及管理结果另需证据。第 44 批的森林结构与野鸟关联继续支持景观候选。 [原木生产复核](../g2_batch41/README.md) · [生产用途指标](../g2_batch7/README.md) · [森林景观复核](../g2_batch44/README.md)

## 二级裁定

在 A08.08 候选排除项中写明，生态状态、景观过程或碳过程为主要结果时走生态边界，经营地块、林业发布者或计划标签只是背景。原木等已定位生产交付继续沿 A08.08.02 和 E04.03.03.01。E02.03 仍包含生态、保护和恢复范围。生产节点与生态节点可参见对方的独立组件，未新增二级等价映射。

经营状态与管理成效须分别核验。官方核算材料只证明相应成分和统计范围。管理评价的可定位实际结果、合发组件的数据版本、草地及园林细分的完整范围继续待证。

## 执行回执

复跑覆盖两份新官方刊物的四项出版组件、三个历史对照和九项合成边界。三条成功发布者响应均保存实取时间、字节及 SHA-256。拟访问的一处英国林业绩效题录地址实际返回 404，未将其列为管理结果证据。未下载科学数据、记录或位置。本批仅提出一个候选字段变更。二级边界和 G2 保持开放。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 实际出版者状态、定位、版本与响应哈希 |
| `review.json` | 同刊组件、实际与既有反例、二级基线及待证事项 |
| `proposed_edits.json` | A08.08 排除条件的前后值 |
| `verify.py` | 固定提交和证据的离线复跑 |
| `verification.json` | 实际核验结果 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch49/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch49/verification.json
```

本次还用 `--response-dir` 核对原始发布页的字节数和 SHA-256。
