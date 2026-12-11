# G2 独立科学复核 · 人群疾病分布

复核以 `96996f798fe87b2084173d50d47d2631647c6aa2` 的 M1 分类候选为基线。第 151 条连接 A07.09.01 与 E03.05.01.01。独立证据支持维持 `conditional_same_scope`，并细化两轨共享的非感染性人群汇总范围。提案仅修改第 151 条的 `scope_condition`。相邻的第 136 条就医服务分支继续按实际交付对象判定。两轨节点、正式分类号和 G2 保持原状态。

## 官方发行与科学判据

| 固定出版对象 | 实际计量内容 | 归类影响 |
| --- | --- | --- |
| NHS England 癌症登记统计 England 2022，发布于 2024 年 10 月 17 日 | 按地理和年龄层计算的登记新诊断数和人群率。发布页明确记录使用 2021 年普查更新人口，以及部分分区年龄别率存在分母错误 | 两轨候选中可保留新诊断统计。对比旧率前须核对同一统计期、地理、分层及人口版本。是否同时更改病例数待核 |
| NCI SEER Cancer Statistics Review 1975–2018，2021 年 4 月发布 | 2020 年 11 月提交资料形成的统计汇编，包含不同计量。期间新发可按原发癌计数，同一人可有多例。固定日期的患病统计以既往确诊且该日存活的人为单位 | 两种指标可共享人群疾病分布主题，保留各自人群、计量单位和时间口径。个别指标的具体数据库版本尚未由归档页确认 |
| NHS England QOF 2023–24，发布于 2024 年 8 月 29 日 | 用疾病登记人数占基层诊所注册名单人数的比例表示记录患病率。质量附录说明有诊所缺少名单人数 | 第 151 条只覆盖该发行中的记录患病率部分。服务绩效另判。注册人群与全住民范围分别记录，缺失名单分母留空 |

癌症登记发布页提供分母更正及普查更新依据。能重现率变化的具体文件版本、变更数值及方向仍需另核。 [NHS England 原发行](https://digital.nhs.uk/data-and-information/publications/statistical/cancer-registration-statistics/england-2022)

SEER 官方归档证明固定汇编的发表与输入资料时间，定义页给出两种指标的真实计量边界。既往诊断后存活的统计口径不能推出当前疾病活动状态。 [SEER 固定归档](https://seer.cancer.gov/csr/1975_2018/) · [新发定义](https://seer.cancer.gov/statistics/types/incidence.html) · [患病定义](https://seer.cancer.gov/statistics/types/prevalence.html)

QOF 官方发行、技术附录和质量附录分别证明了版本、登记患病率公式和分母缺失。只对相应指标分配第 151 条候选，整份混合发布需逐个交付组件检查。 [固定发行](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24) · [技术附录](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24/technical-annex) · [数据质量附录](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24/data-quality-annex)

前案回归保留 HCAP 人群患病率的候选路径与 HES 住院事件的服务活动路径。诊断编码可描述住院事件，仍须另找总体分母和计数依据才可推导人群率。汇编、登记率与就医事件之间未建立自动转换。

## 执行记录与复跑

核验以七处发布者原文为依据。来源收录了实际 UTC 获取时间、HTTP 状态、重定向、定位短引、页面字节数和 SHA-256。原始统计表、登记个案及临床数据文件未下载。离线测试会从固定 Git 提交读取原映射及节点，校验提案影响范围，重放两项已有资产判据和九项合成反例或正例。在线原文以后可能更新，页面哈希标识此次取得的 HTML 响应。

| 文件 | 内容 |
| --- | --- |
| `source_receipts.json` | 官方原文来源、版本与实际获取记录 |
| `review.json` | 固定原值、三个出版对象、可复核样例和未决范围 |
| `proposed_edits.json` | 可单项审阅的候选前后值 |
| `verify.py` | 使用 Python 标准库与 Git 原提交的离线重放 |
| `verification.json` | 本次实际重放结果 |

在仓库根目录运行。

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch36/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch36/verification.json
```

如保存了取得的七份原发布者 HTML，可以将其按证据 ID 加 `.raw` 存档，并用 `--html-dir` 额外复核每份字节数及 SHA-256。没有该参数时，离线核验只检查登记的来源元数据和候选判据。
