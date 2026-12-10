# M1-SCI-03 · HRS-HCAP 发行与 NYC 街树观察分发

固定基线 `325ca9ccb5e7c6c93492fbd4016a48539ad08b6b`。本轮为已登记的临床患病率和城市树木观察压力案例补核正式发行、数据范围及权利信息，只读公开题录、字典与响应头。 [临床前批](../../../02_taxonomy/science_review/g2_batch10/README.md) · [生态前批](../../../02_taxonomy/science_review/g2_batch6/README.md) · [逐项裁决](review.json)

## HRS-HCAP 2016 波次

| 机构发布 | 直接交付范围与边界 |
| --- | --- |
| Respondent and Informant Data，Final V2.0，`10.7826/CAQJ5681` | 2024-09 发布，来源说明列受访者和知情人数据、算法诊断分类与抽样权重。 [高校项目题录](https://hrsdata.isr.umich.edu/data-products/2016-hcap-respondent-informant-data) · [Crossref 数据发行登记](https://api.crossref.org/works/10.7826/CAQJ5681) |
| Summary Cognitive and Functional Measures，Final V1.0，`10.7826/CVDB3973` | 2024-09 发布，包含认知和功能汇总措施，产品说明明确从前述受访者和知情人资料引入算法诊断变量。该已声明的字段来源保留为组件联系。 [高校项目题录](https://hrsdata.isr.umich.edu/data-products/2016-hcap-summary-cognitive-and-functional) · [Crossref 数据发行登记](https://api.crossref.org/works/10.7826/CVDB3973) |

两个 DOI 的公开 HEAD 均返回 302 并指向 Crossref 登记的密歇根大学入口。DataCite 对两个精确标识返回 404，Crossref 均登记为 Dataset，版本在题名和发布方说明中明确。两项高校页面要求先获授权再登录取得文件，Crossref 未给出许可证。未请求任何受控数据或申请资料；实际发放清单、加权分析程序和具体复用权利均待核。 [公开版本和访问回执](source_receipts.json)

2022 年痴呆与轻度认知障碍患病率估计论文的 DOI 单独登记。HRS-HCAP 2016 为调查波次，2024 两项为后发数据产品。现有原证不能把 2022 论文绑定到这两个具体版本。对论文主结果保留人群患病估计候选 A07.09.01 / E03.05.01.01，具体使用的数据快照需作者或机构提供直接证据。 [原始论文登记](https://api.crossref.org/works/10.1001/jamaneurol.2022.3543)

## NYC 2015 Street Tree Census

NYC 公共数据集 `uvpi-gqnh` 由 Department of Parks and Recreation 发布。官方数据字典说明直接观测为树种、直径及观察者对树木状况的判断。死树或树桩可不填写该判断。保留 A06.03.03 / E02.02.01.03 作为生态观察候选；字段中的健康对象是树木。 [NYC 资产登记](https://data.cityofnewyork.us/api/views/uvpi-gqnh.json) · [发布方数据字典](https://data.cityofnewyork.us/api/views/uvpi-gqnh/files/8705bfd6-993c-40c5-8620-0c81191c7e25)

公开 CSV 入口匿名 HEAD 为 HTTP 200，返回 `Content-Length: 0`。官方目录缓存的 `tree_id` 非空计数为 683,788。两项测量范围不同，CSV 实际大小、实际行数与摘要仍待核。目录记录数据于 2017-10-04 更新、元数据于 2024-11-12 更新，CSV 响应头另列 Last-Modified。未核到不可变发行标识。两个目录接口的许可字段均为空，补查的旧版城市开放数据条款路径返回 404，继续保留数据集适用许可未明。 [结构化目录](https://data.cityofnewyork.us/api/views/metadata/v1/uvpi-gqnh) · [CSV 分发回执](source_receipts.json)

## 实际运行与复验

2026-12-11 北京时间 02 时最终执行 14 条公开题录、字典或 HEAD 请求。9 次 HTTP 200、两个 DOI HEAD 302、3 次 HTTP 404。初次获取还观察到 HRS 旧路径向正式题名路径 301 和 NYC 部分元数据请求 503；改走正式 HTTPS 路径和有界公开 HTTP 客户端复验。NYC 字典仅追随公开文档跳转，CSV HEAD 不跟随跳转。6 项离线断言通过。未获取临床或生态数据载荷，无正式准入，G2 保持开放。 [实际回执](source_receipts.json) · [实际复验](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch16/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch16/verify.py
```

在线复跑需要 curl 和 pdftotext。离线命令仅重放保存的登记与公开文件头。
