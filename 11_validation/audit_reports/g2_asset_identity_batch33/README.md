# M1-SCI-03 第 33 批 NHS England 癌症登记发行核验

固定基线 `3a14f5548af42c9dff40655c688a22359dc72e5e`。补核第 151 条已有的 NHS England 2022 压力案例，并保留 A07.09.01 和 E03.05.01.01 两轨候选。原审查将登记新诊断及人口率归入人群疾病分布，留待核实实际文件和更正的范围。 [原独立审查](../../../02_taxonomy/science_review/g2_batch36/README.md) · [本批判定](review.json)

## 出版、纠错和重列

| 官方事件 | 已核范围 | 仍待核 |
| --- | --- | --- |
| 2024-10-17 England 2022 原版出版 | 2022 年英格兰登记统计版的出版日期 | 最早分发包的固定标识 |
| 2024-11-12 纠错公告 | 表 1–4 的分区年龄别率使用了错误人口分母。发布方确认更正 Government office regions、Cancer alliances 和 Integrated care boards 的相关率 | 该次纠错是否改变计数分子、实际单元差异及方向 |
| 2025-06-05 按 2021 年普查人口重列 | 发布方明确对诊断年份 2012–2022 的发病计数及发病率进行重列。下载包的发病指标限于英格兰整体的计数及年龄标准化率；分区指标由交互平台另行提供 | 重列中哪些计数改变、变化方向、固定交互快照与下载包的字段或数值对应关系 |

旧审查的「是否同时更改病例数待核」现可按两次事件细分。2025 年公告明确重列了计数，2024 年公告只明确了分母和相关率的纠错。发布声明证明重列范围，未核查表内结果。交互页说明其发病率按每 10 万人口的新登记计算，年龄标准化率是年龄别率的加权平均。该页是持续更新的附属数据产品。 [官方版目录与两次公告](https://digital.nhs.uk/data-and-information/publications/statistical/cancer-registration-statistics/england-2022) · [交互产品的范围及定义](https://digital.nhs.uk/ndrs/data/data-outputs/cancer-data-hub/cancer-registration-statistics)

## 分发与权利

| 官方资源卡 | 匿名 HEAD | 字节数 |
| --- | ---: | ---: |
| [2025 年 6 月重列 ZIP](https://files.digital.nhs.uk/44/127F60/Cancer_registration_data_tables_updated_June2025.zip) | 200 | 2,802,632 |
| [已被取代的 OpenDocument 表归档](https://files.digital.nhs.uk/ED/018956/cancer_registrations_2022_OpenDocument_spreadsheet_update.zip) | 200 | 47,456,094 |
| [已被取代的机器可读表归档](https://files.digital.nhs.uk/37/B19FB1/cancer_registrations_2022_machine_readable_datafiles_update.zip) | 200 | 11,088,704 |
| [已被取代的配套元数据归档](https://files.digital.nhs.uk/DB/C4A2B5/Cancer_registrations_2022_metadata_update.zip) | 200 | 394,000 |
| [癌症分组定义附录 ODS](https://files.digital.nhs.uk/AA/084F46/Appendix_A_cancer_registrations_2022.ods) | 200 | 311,555 |

旧包标记保留官方拼写 `SUPERSEEDED`。每个对象均单独记录 ETag、媒体类型、字节数与服务端 `Last-Modified`。重列包的服务端时间为 2025 年 6 月 2 日，发布公告为 6 月 5 日；三份旧 ZIP 的服务端时间为 2024 年 11 月 11 日，纠错公告为 11 月 12 日。分别保留这两种时间，未将响应头写作档案版号、官方发布日或内容校验哈希。未打开归档，内部成员、文件级确切版本与记录内容待核。 [原发布目录](https://digital.nhs.uk/data-and-information/publications/statistical/cancer-registration-statistics/england-2022) · [分发响应头](source_receipts.json)

原发行的 `license` 元数据链接至 NHS England 《Terms and conditions》。第 8.1–8.4 节对版权和数据库权采用当前版 OGL，保留明示例外；在遵守站点和 OGL 条款时允许包括商业使用在内的再利用，并要求署名。未核查档案内例外、第三方权利或具体训练场景。 [NHS England 条款](https://digital.nhs.uk/about-nhs-digital/terms-and-conditions)

## 执行与复验

初查使用现有 QOF、住院服务统计及 NPS 项目题录入口作选例，均取得页面，随后集中核 NHS England 癌症登记。正式回执保留三次公开出版题录或条款 GET、五次分发 HEAD，八次均返回 200。未下载 ZIP、ODS 或个案记录，未调用仪表板的数据接口。G2 与 G3 均保持开放。 [采集脚本](collect.py) · [实际回执](source_receipts.json)

从仓库根目录重放。离线使用 Python 标准库和固定 Git 基线，分别校验公告角色、分发状态、许可边界及反例。 [校验脚本](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch33/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch33/verification.json
```
