# M1-SCI-03 第 48 批 NCHS 第 202 号报告与调查来源

采用基线 `ba93acc0241adab029fa39d63a191a3f1f374402`。承接 A07.06 生殖专科与人群统计的范围复核，只核 NCHS 第 202 号报告的确切身份和底层调查目录。此报告仍以第 151 条人口估计为主归候选，以第 121 条生殖健康为参见。 [原 A07.06 复核](../../../02_taxonomy/science_review/g2_batch37/README.md) · [结构化判定](review.json)

## 独立报告和官方分发

CDC Stacks 记录 `147886` 将报告标为第 202 号，题录明确列其来源是 National Survey of Family Growth（NSFG）。主要发表产出是 2015–2019 年的全国人口不孕状况估计。Crossref 登记 DOI `10.15620/cdc/147886`、类型 `report`、出版日 2024-04-24。DOI 匿名 HEAD 302 指向官方档案。DataCite 的精确查询返回 404，PubMed 当次精确 DOI 查询结果为零。 [CDC Stacks](https://stacks.cdc.gov/view/cdc/147886) · [Crossref 正式登记](https://api.crossref.org/works/10.15620/cdc/147886)

CDC Stacks 的引用元数据链接一份 PDF，NCHS 系列也提供第 202 号报告 PDF。两文件的匿名 HEAD 均为 200，媒体类型为 PDF，各为 465,921 字节。内容校验和及两文件的字节同一性未查。Stacks 的 Public Domain 标记出现在报告书目。调查记录、具体取得对象及适用权利另需原证。 [Stacks 报告文件](https://stacks.cdc.gov/view/cdc/147886/cdc_147886_DS1.pdf) · [NCHS 系列附件](https://www.cdc.gov/nchs/data/nhsr/nhsr202.pdf)

## 调查周期与待核范围

NSFG 官方目录分别登记 **2015–2017** 与 **2017–2019** 两个周期，并链接独立的跨周期合并说明。两个旧公开用途页面虽返回 HTTP 200，实际仅含 HTML 刷新指令，目标分别是两个周期的官方文档页；本轮直接查询目录所列的文档地址。年跨度拼成 `2015-2019.html` 的单项诊断 HEAD 结果为 404。已核证据可确认报告来源及两个独立的目录周期，未确认估计实际绑定的精确文件版次、报告对应的合并数据档案或临床就医级交付。 [NSFG 文档总录](https://www.cdc.gov/nchs/nsfg/documentation/index.html) · [2015–2017 文档](https://www.cdc.gov/nchs/nsfg/documentation/2015-2017.html) · [2017–2019 文档](https://www.cdc.gov/nchs/nsfg/documentation/2017-2019.html) · [跨周期出版说明](https://www.cdc.gov/nchs/nsfg/documentation/combining-data.html)

## 执行与复验

14 个正式请求共 11 次 200、一次 302、两次 404。未跟随 HTTP 重定向或 HTML 刷新，未请求或读取报告 PDF、调查个体文件及方法操作。G2、G3 保持开放。 [采集程序](collect.py) · [证据回执](source_receipts.json)

六项离线检查使用固定 Git 基线与 Python 标准库，验证报告级和调查级身份、实际入口、权利边界，以及跨周期目录误作合并数据文件等负例。 [复验程序](verify.py) · [实际回执](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch48/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch48/verification.json
```
