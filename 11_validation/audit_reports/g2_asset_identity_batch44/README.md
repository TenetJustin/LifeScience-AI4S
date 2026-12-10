# M1-SCI-03 第 44 批英国农业年鉴历史附件重定向

固定基线 `8c36807a0e40f68a2c81b5d6d4cbb816a151fbec`。补核既有英国农业年鉴第 7 章的作物生产、价值和供应统计。正式发行、文件分发与更正事件分别登记，第 178 条科学边界保持原值。 [原科学复核](../../../02_taxonomy/science_review/g2_batch46/README.md) · [结构化判定](review.json)

## 同一分发目标与两份不同年版

| 官方年版 | 出版日 | 第 7 章所列附件 | 当次匿名 HEAD |
| --- | --- | --- | --- |
| [2024 年版](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2024) | 2025-07-10 | [AUK-chapter7-20250710.ods](https://assets.publishing.service.gov.uk/media/684bfdc1928e5ebb68e3f95b/AUK-chapter7-20250710.ods) | 301 |
| [2025 年版](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2025) | 2026-07-09 | [AUK-chapter7-20260709.ods](https://assets.publishing.service.gov.uk/media/6a3d141feaee00074150f4db/AUK-chapter7-20260709.ods) | 301 |

两个公开章节各有不同出版内容 ID 和附件 URL，但两个附件的单跳响应都指向同一个当前作物工作簿。另行对精确目标 HEAD 得到 200、ODS 媒体类型、179,811 字节、ETag `"6a462c34-2be63"`。滚动数据目录也列这个目标。可确认现行公开对象；2024 年版历史工作簿仍缺可独立下载并冻结的发行。工作簿内容相同性、各年表值和内容哈希未核。 [逐项响应头](source_receipts.json) · [当前数据目录](https://www.gov.uk/government/statistical-data-sets/agriculture-in-the-united-kingdom-data-sets)

## 更正范围

2026 年 9 月 3 日，2025 年版母刊更新公告明确指出第 8 章的家禽统计更正，滚动数据目录另列第 14 章的相关更正。第 7 章文章也显示同一母刊更新时间，公告未列作物表数值更改。第 8 章公开列有独立修订工作簿，HEAD 200、142,436 字节，服务端日期为 2026-09-03。各修改事项不延伸到其他作物表，实际改动的单元格仍待核。 [2025 年版母刊变化记录](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2025#full-publication-update-history) · [滚动目录变化记录](https://www.gov.uk/government/statistical-data-sets/agriculture-in-the-united-kingdom-data-sets#full-publication-update-history) · [第 8 章工作簿](https://assets.publishing.service.gov.uk/media/6a994f51f5b35599aec19158/AUK-chapter8-20260709i.ods)

## 权利与验收

两年版页脚均声明适用 Open Government Licence v3.0 并保留另行声明的例外。GOV.UK 通用条款明确允许按许可条件复用；页脚原指的 National Archives 许可文本入口本轮 HEAD 403。工作簿内部例外尚未确认。 [GOV.UK 通用条款](https://www.gov.uk/help/terms-conditions) · [原链接](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

正式请求共 15 次，11 次 200、3 次 301、1 次 403。Defra 年版 API 仅保留发布、更新及附件链接元数据。未跟随重定向或请求工作簿正文，无索引级别以下的个人、位置或统计记录。G2、G3 保持开放。 [采集脚本](collect.py) · [来源回执](source_receipts.json)

六项离线检查用固定 Git 基线和 Python 标准库重放，包含将当前文件误认为历史年版文件、把其他章节更正误归作物表等负例。 [检查脚本](verify.py) · [实际结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch44/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch44/verification.json
```
