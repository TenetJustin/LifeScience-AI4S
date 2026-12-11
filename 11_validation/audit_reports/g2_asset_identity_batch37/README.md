# M1-SCI-03 第 37 批 SEER CSR 聚合统计发行核验

基于 `a691ee78eeceeec18eac2111050a41e596e02d50`，补证第 151 条中 NCI SEER Cancer Statistics Review（CSR）年版、目录组件及权利。两轨候选 A07.09.01、E03.05.01.01 保留。 [第 151 条原审查](../../../02_taxonomy/science_review/g2_batch36/README.md) · [结构化判定](review.json)

## 年版与已发布组件

| NCI 归档版 | 正式发行 | 报告注明的输入批次 | 已核精确分发 |
| --- | --- | --- | --- |
| [CSR 1975–2017](https://seer.cancer.gov/archive/csr/1975_2017/index.html) | 2020-04-15 | 2019 年 11 月 SEER 提交 | [总览](https://seer.cancer.gov/archive/csr/1975_2017/results_merged/sect_01_overview.pdf)、[Cancer Prevalence 专题](https://seer.cancer.gov/archive/csr/1975_2017/results_merged/topic_prevalence.pdf) |
| [CSR 1975–2018](https://seer.cancer.gov/archive/csr/1975_2018/index.html) | 2021-04-15 | 2020 年 11 月 SEER 提交 | [总览](https://seer.cancer.gov/archive/csr/1975_2018/results_merged/sect_01_overview.pdf)、[2014–2018 发病及死亡计数附录](https://seer.cancer.gov/archive/csr/1975_2018/results_merged/topic_apxcount.pdf)、[同期率的标准误附录](https://seer.cancer.gov/archive/csr/1975_2018/results_merged/topic_apxse.pdf) |

五个分发对象均返回 PDF 媒体类型及 HEAD 200。两份同名总览输出来自不同年版，字节数及 ETag 不同。两文件的 `Last-Modified` 分别为 2021-04-15 和 2022-04-15，分别比出版日迟一年。服务时间单独登记，无法据此确定报告的新修订版本或内容变化。规范引用中的 1975–2018 旧地址返回 302，指向上表固定档案；未自动跟随。 [逐项回执](source_receipts.json)

1975–2018 档案明确说明，旧系列曾将 29 个部位和亚部位统计按专题章独立发布。从 2021-04-15 起，详细部位统计转由 SEER*Explorer 提供，该年版仍保留五章。Explorer 入口 HEAD 返回 301 指向应用页。未将其当作 2021 年发布数据或某个固定导出。发病及死亡计数附录与率的标准误附录保留各自统计角色。2020 年 11 月版本的数据库说明列出多种数据产品，只能与该报告声明的输入提交批次对上。具体发表指标到产品、登记区及记录范围的关系仍待证。 [1975–2018 发行说明](https://seer.cancer.gov/archive/csr/1975_2018/index.html) · [2020 年 11 月输入批次技术目录](https://seer.cancer.gov/data-software/documentation/seerstat/nov2020/)

## 权利与访问边界

两个官方档案均明示报告材料属于公有领域，可无需许可复制，并建议标明出处。NCI 当前对底层 SEER 研究数据库另设访问申请和协议。本批登记该访问边界，未取得历史 2020 年底库许可、账号授权或具体训练用途结论。 [两版报告权利声明](https://seer.cancer.gov/archive/csr/1975_2017/index.html) · [底层数据库访问规则](https://seer.cancer.gov/data/access.html)

## 执行与复验

正式回执涵盖四个官方 HTML 页面及七个不跟随的 HEAD，共九次 200、一次 301 和一次 302。未提交表单、接触账号、请求统计 PDF 或底层数据库正文，也未保留记录级资料。G2、G3 保持开放。 [采集程序](collect.py) · [证据回执](source_receipts.json)

从仓库根目录运行 Python 标准库及固定 Git 原案回放，七项检查包含报告许可错误传递、动态入口误作固定发行、服务时间误写成出版日期等负例。 [校验程序](verify.py) · [实际复验结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch37/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch37/verification.json
```
