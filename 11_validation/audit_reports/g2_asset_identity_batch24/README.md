# 第 89 条 UKBMS 分物种指数与趋势发行核验

固定基线为 `8e37f8ee93440ccdec97706537a35ecc721b1c5b`。本批复核已有两件 2024 年系列的 EIDC 发布与授权边界。第 89 条 A06.03.01 ↔ E02.02.01.01 保持「局部条件相同」候选，G2 继续开放。 [原判据](../../../02_taxonomy/science_review/g2_batch27/README.md)

| 发布物 | 官方身份与出版日 | 直接科学交付 |
| --- | --- | --- |
| UKBMS Collated indices 2024 | DOI `10.5285/a70d8b0b-0ef5-484e-8195-42bcfd818229`，EIDC 发布日 2025-12-18 | 按物种和年度汇总多个监测站点的相对丰度指数。全国或地区尺度仍按物种单独出指数。 [EIDC 原题录](https://catalogue.ceh.ac.uk/documents/a70d8b0b-0ef5-484e-8195-42bcfd818229) · [DataCite](https://api.datacite.org/dois/10.5285/a70d8b0b-0ef5-484e-8195-42bcfd818229) |
| UKBMS Species trends 2024 | DOI `10.5285/4cf966ef-4d8e-48de-8368-3a68faf6fbbf`，EIDC 发布日 2025-12-17 | 从分物种年度综合指数估计各时间窗的趋势。实际交付为趋势估计，不据此推算个体总量。 [EIDC 原题录](https://catalogue.ceh.ac.uk/documents/4cf966ef-4d8e-48de-8368-3a68faf6fbbf) · [DataCite](https://api.datacite.org/dois/10.5285/4cf966ef-4d8e-48de-8368-3a68faf6fbbf) |

`2024` 是题名的统计年标签，两件题录的范围字段均为 `2024-01-01/2024-12-31`。DataCite 的独立 `version` 字段均为空，`Submitted` 日期和 EIDC 的出版日各自保留。指标和趋势利用历史时序，实际逐物种时间覆盖未核。发布者把两件产品登记为同一系列的独立成员。趋势题录给出年度综合指数的输入类型，目录关系未绑定到本批另一件发布的精确 DOI 或文件摘要，因此两包间的确切来源链待证。 [官方集合](https://catalogue.ceh.ac.uk/documents/d8844dbe-4b21-4643-b9ad-ac1ca15f964d?format=json) · [趋势发行 lineage](https://catalogue.ceh.ac.uk/documents/4cf966ef-4d8e-48de-8368-3a68faf6fbbf?format=json)

## 数据分发与支持资料

各 EIDC `/download` 入口匿名 HEAD 返回 302，并指向同机构公开 HTML 下载提示页。提示页原链接提供数据 ZIP。两条数据 ZIP 与两条支持资料 ZIP 分别进行匿名 HEAD，四条均返回 200 和具体附件名，均未返回 `Content-Length` 或 `ETag`。两类 ZIP 在各自发行中恰好同名，目录角色和精确路径分别固定。数据内容的声明格式为 CSV，本批未打开 ZIP 核验内部清单、大小或文件摘要。 [两套的原目录资源](source_receipts.json)

| 发布物 | 数据分发定位 | 支持资料定位 |
| --- | --- | --- |
| Collated indices 2024 | `/data/a70d8b0b-0ef5-484e-8195-42bcfd818229.zip` | `/sd/a70d8b0b-0ef5-484e-8195-42bcfd818229.zip` |
| Species trends 2024 | `/data/4cf966ef-4d8e-48de-8368-3a68faf6fbbf.zip` | `/sd/4cf966ef-4d8e-48de-8368-3a68faf6fbbf.zip` |

## 许可与原始记录边界

两个精确发行均链接 EIDC 的 **Open Government Licence - UKBMS**。可读的专用条款要求研究报告或出版物完整引用元数据所列出处及 DOI，并对源自这些已许可数据的信息或图像附上 UKBMS 指定署名，含相应的版权与数据库权利方。英国国家档案馆通用 OGL 页面返回 403，适用范围以本批实取的 EIDC 专用条款为证据。UKBMS 将已发布汇总与原始数据、站点表格的申请流程分开说明，本批未办理任何请求，也未核实际副本的后续使用资格。 [EIDC 专用条款](https://eidc.ac.uk/licences/ogl-ukbms/plain) · [UKBMS 数据申请说明](https://ukbms.org/request-data) · [通用条款受阻地址](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)

## 执行记录与复跑

最终固定 16 条公开收据，13 次 200、两次 302、一次 403。预查两个 EIDC `format=xml` 响应 406，正式核验使用发行者 `format=json`。脚本只读取题录、许可和已核对响应类型的 HTML 下载提示页。ZIP 始终使用 HEAD。未下载数据或支持资料 ZIP，未提交表单、变更历史映射或批准资产准入。 [精确地址、实际状态和元数据摘要](source_receipts.json)

`review.json` 保存资产身份、可定位分发以及待验证项。`verification.json` 保存 7 组离线检查，四个负例覆盖同名支持 ZIP 冒充数据 ZIP、推定确切血缘、把授权延伸到原始记录、把统计年当出版日。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch24/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch24/verification.json
```
