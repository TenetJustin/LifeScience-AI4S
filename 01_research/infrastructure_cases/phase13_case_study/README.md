# 13.01 国内外科学数据基础设施案例研究

以 `c54f261f260ddde1aff59cca0d66c5067929f810` 为基线，选择国内外各两个案例，对照通用仓储、专题汇交和领域出版。比较覆盖标识、版本、再分发权、发现、访问、保存、互操作和运行边界。32 项观察中，25 项有明确文档，5 项有部分证据，2 项保留未核状态。建议在该代表样本范围内验收 13.01。 [Master Plan](../../../MASTER_PLAN.md) · [完整证据矩阵](case_comparison.json)

## 案例对照

| 案例 | 身份、版本与发现 | 权利、访问、保存与运行边界 |
| --- | --- | --- |
| **科学数据银行 ScienceDB** | 中国科学院计算机网络信息中心建设维护。平台介绍列出出版资源唯一标识、发现和更新追溯。组件页面内嵌的官方说明明确支持 DOI 和 CSTR。条款公布 OAI-PMH 元数据服务。独立版本标识及旧版本可得性仍需核对。 | 条款允许免注册浏览，部分服务需要注册。再使用及再分发取决于对应数据许可。建设方声明长期保存，具体期限与恢复能力未核。 [平台介绍](https://www.scidb.cn/about/introduction) · [组件说明](https://www.scidb.cn/help?p=widgets_component) · [服务条款](https://www.scidb.cn/about/terms) |
| **国家地球系统科学数据中心** | 中心按圈层、学科和区域组织数据。检索帮助列出关键词、时间及数据管理方，证明这些发现入口已有公开文档。最新更新时间排序不提供独立发行身份，查阅文档也缺少持久标识的明确证据。 | 公开帮助区分在线下载和离线申请。中心介绍记载汇交、收集和保藏职责。对象级再分发条款、保存周期和机器交换协议待核。 [中心介绍](https://www.geodata.cn/aboutus.html) · [检索帮助](https://www.geodata.cn/help/dataRetrieval.html) |
| **Zenodo** | 支持预留 DOI 或引用既有 DOI。新版本是具有分别记录的元数据、文件和持久标识的相连记录，旧版本元数据仍有编辑入口。元数据以多种标准格式导出，政策说明 OAI-PMH。 | 文件可公开、关闭或禁运，复用按对应数据许可。元数据采用 CC0，电子邮件地址例外。政策描述文件校验和撤回墓碑，并明确功能性保存的承诺边界。CERN 基础设施说明内部修订与备份，具体恢复能力未实测。 [DOI](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/) · [版本](https://help.zenodo.org/docs/deposit/manage-versions/) · [政策](https://about.zenodo.org/policies/) · [基础设施](https://about.zenodo.org/infrastructure/) |
| **PANGAEA** | 领域出版分配 DataCite DOI。影响复现或科学解释的实质修订发新 DOI，轻微编辑更正保留旧标识并记更改历史。门户提供全文与分面检索；另有 OAI-PMH 和 Schema.org/Dataset 文档。 | 数据可受禁运限制。条款通常采用元数据 CC0、数据 CC BY，个别例外另行协商。保存计划声明机构停运后至少十年保留，异地副本覆盖元数据和表状出版物，二进制文件覆盖仍在扩展。 [服务条款](https://www.pangaea.de/about/terms.php) · [保存计划](https://www.pangaea.de/about/preservation.php) · [互操作](https://www.pangaea.de/about/services.php) |

CoreTrustSeal 的外部评估报告列明 PANGAEA 的认证期为 `2026-09-03` 至 `2029-09-02`。报告封面另有 `2020–2026` 字样，`Requirements version` 字段明确列为 `2026-2028`。保存两个版本线索及位置，认证期按单列日期字段转录。该外部文件证实评估结论与声明范围，服务当前可用率和逐资产权限仍待实测。 [CoreTrustSeal 档案与报告](https://doi.org/10.34894/YWNXKE)

国务院办公厅《科学数据管理办法》的适用范围、分级开放与保密审查要求作为国内治理背景。第十九、二十、二十三和二十九条分别支持核对目录开放、访问条件、知识产权和备份机制。具体平台规则、对象许可和审批结果各有独立证据。 [国办发〔2018〕17号](https://www.gov.cn/zhengce/content/2018-04/02/content_5279272.htm)

## A/E 双轨架构设计输入

1. **身份和版本。** 为资产、正式发行和分发组件保留各自的稳定身份。记录外部标识来源与实际所指层级，区分同标识更正、公开新发行和本项目的元数据观测快照。复现请求绑定精确发行。 [DataCite 版本关系](https://support.datacite.org/docs/versioning) · [PANGAEA 保存计划](https://www.pangaea.de/about/preservation.php)
2. **发现、访问和权利。** 独立登记元数据可见、组件访问、再分发及 AI 用途。检索卡片可链接待验证的目录记录，实际授权按发行、组件、用途和时点核对。 [DCAT 3 分发访问权](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/#Property:distribution_access_rights) · [ScienceDB 服务条款](https://www.scidb.cn/about/terms)
3. **双轨发现。** A/E 复用资产和证据索引。分别保存分类体系、版本、候选或正式状态及对应节点，外部主题保留命名空间和映射关系。索引按各轨独立过滤。同一资产可仅有一轨题录，另一轨分类等待本轨证据。 [国家地球系统科学数据中心检索帮助](https://www.geodata.cn/help/dataRetrieval.html)
4. **保存、撤回与恢复。** 对元数据、表和其他组件分别记录文件校验、异地保存范围、墓碑及可依法保留的审计证据。保存承诺单独登记，恢复验证使用具体副本与运行回执。 [Zenodo 撤回与保存](https://about.zenodo.org/policies/) · [PANGAEA 异地副本](https://www.pangaea.de/about/preservation.php)
5. **互操作与验证。** 后续只读适配保留来源格式、版本和变换证据，分别描述 Dataset、Distribution 和 DataService。将提供方声明、独立评估、合成验证及真实运行分列，在获准试点中再验证收割、字段覆盖及稳定性。 [DCAT 3](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) · [PANGAEA 互操作](https://www.pangaea.de/about/services.php)

## 执行记录与复验

- [`source_receipts.json`](source_receipts.json) 保存 18 份用于结论的原证，逐份核对状态、最终地址、UTC 时间、正文大小、SHA-256、版本和定位，共 61 个原文锚点。独立评估 PDF 的提供方临时重定向参数不入库，保留稳定请求地址。动态文档未注明版次时保留获取回执。
- 同一回执保留 13 项未采用请求。部分 ScienceDB 帮助地址虽返回 200，正文只有导航，采用实际可取得的服务条款与页面内容限定结论；另有 404 路径和一个 503。无证字段保留待核，未进行资产目录查询、接口收割、访问申请、数据下载或恢复测试。
- [`verify.py`](verify.py) 与 [`verification.json`](verification.json) 保存 21 项可复跑结构及合成对照。所有检查通过，覆盖跨服务证据误用、国家法规冒充平台实测、独立认证与自身声明混淆、同标识跨发行、再分发与访问错配、A/E 路径自动继承和保存范围错套。

从仓库根目录运行。默认复跑无需网络和外部依赖。持有原始文档快照时可另加 `--source-dir`，按回执中的文件名和 SHA-256 校验原始字节及正文锚点，PDF 需 `pdftotext`。动态页面将来出现摘要差异时，作为新观测记录。

```bash
set -o pipefail
report_dir=01_research/infrastructure_cases/phase13_case_study
python -B "$report_dir/verify.py" | cmp "$report_dir/verification.json" -
```

研究取得公开文档与独立评估的证据。实际运行、正式系统选型、可用性承诺和关卡批准仍依后续工作。G2、G3 保持开放。
