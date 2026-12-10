# M1-SCI-03 第 36 批 NHS QOF 年版与更正工作簿

基于 `07cb124ce765d277cece1598f916a35cef514774`，补核第 151 条的 NHS England QOF 2023–24 登记患病率案例。两轨候选 A07.09.01 与 E03.05.01.01 维持原值。 [第 151 条复核](../../../02_taxonomy/science_review/g2_batch36/README.md) · [结构化判定](review.json)

## 年版与同年更正

| 官方年版 | 公开日期 | 已核全国及区域工作簿 |
| --- | --- | --- |
| [2022–23](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2022-23) | 2023-09-07 | [345,980 字节，HEAD 200](https://files.digital.nhs.uk/15/54AB27/qof-2223-nat-reg-ach-prev-pca.xlsx) |
| [2023–24](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24) | 2024-08-29 | [文件名 v1.1，350,604 字节，HEAD 200](https://files.digital.nhs.uk/36/E555DE/qof-2324-nat-reg-ach-prev-pca-v1.1.xlsx) |
| [2024–25](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2024-25) | 2025-08-28 | [359,735 字节，HEAD 200](https://files.digital.nhs.uk/53/9DC070/qof-2425-nat-reg-ach-prev-pca.xlsx) |

2024-09-03，NHS England 公告更正 2023–24 年版全国、区域和基层工作簿中 CHOL001 的列头描述。本轮定位到全国／区域和心血管基层两个带 `v1.1` 文件名的对象，两者服务端响应日期均为 9 月 3 日，分别记录 ETag 与字节数。后者为 18,420,393 字节，HEAD 200。公开目录在这两个文件名下仅显示 v1.1。此前同一年度工作簿的确切路径和版本名、单元格数值变化均留待核验。相邻年版属于各自报告期间。 [本年更正公告](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24) · [基层更正工作簿](https://files.digital.nhs.uk/5F/AD0EB1/qof-2324-prev-ach-pca-cv-prac-v1.1.xlsx) · [原始响应头](source_receipts.json)

## 指标适用范围

两份更正工作簿的资源卡并列患病率、绩效达成和个性化护理调整。另一个公开工作簿只以基层绩效达成为直接范围，HEAD 200。第 151 条仅在已确定提供登记患病率的指标层登记。技术附录规定一般以报告年结束后紧接的 4 月 1 日 GP 注册名单为计算基础，限定年龄的登记使用对应年龄的名单子集。质量附录明确，一项登记由 LD003 改为 LD004 后，描述仍相同，但因临床编码范围改变，相关登记患病率不宜与前期直接比较。 [绩效工作簿](https://files.digital.nhs.uk/A5/B7B819/qof-2324-prac-dom-ach.xlsx) · [技术附录](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24/technical-annex) · [质量附录](https://digital.nhs.uk/data-and-information/publications/statistical/quality-and-outcomes-framework-achievement-prevalence-and-exceptions-data/2023-24/data-quality-annex)

## 执行与复验

五次公开目录或附录 GET 与五次匿名文件 HEAD 均返回 200。未跟随重定向、请求或读取工作簿正文，未收个体资料或位置。G2、G3 保持开放。离线回放使用 Python 标准库和固定 Git 提交。九项检查包含跨年误作同年旧版、从列头公告推断单元格变化、以及用绩效工作簿替代患病率等负例。 [采集程序](collect.py) · [原始回执](source_receipts.json) · [复验程序](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch36/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch36/verification.json
```
