# M1-SCI-03 第 32 批资产身份补核

固定基线 `96996f798fe87b2084173d50d47d2631647c6aa2`。本轮补核已登记的 WorldCover 参照角色和 ONS 年度死亡登记附件，不新增数据资产设施或修改历史记录。G2、G3 保持开放。各来源回执含实际请求状态、获取时点、有限证据及适用范围。 [结构化判定](review.json) · [证据回执](source_receipts.json)

## ESA WorldCover 参照角色

《Product Validation Report V2.0》§2 将 2021 v200 的统计准确度和对 2020 v100 的定性比较分别定义。§2.2 明确记录后者使用 Google Earth 极高分辨率影像及 WorldCover 查看器中的 Sentinel-2 中值合成影像。§3.2 将图 7 归于五个区域的定性展示。各比较对象可支持审查图面合理性；报告未将其发布为 `N00E006` 的独立样本标签。§5 警示，两版差异同时包含算法改进和地表随时间变化，不能据此认定观察到地表覆盖变化。 [ESA 验证报告 §2、§2.2、§3.2、§5，印刷页 9、14、17、23](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)

§2.1.2 明示，CGLS-LC 统计参照标签不会向公众发放。报告参考文献所列 CGLS 方法在 Crossref 查得 2021 年 12 月的期刊论文 `10.1016/j.rse.2021.112686`，登记的关联字段为空。报告所列 WorldCover 2020 V1.1 验证报告旧入口本轮匿名 HEAD 返回 503。方法论文仅补方法谱系，未形成对精确 2021 标签产品的分发证据。此前 JRC 年度水面产品维持有适用范围的对照候选。若要作分片级统计核验，仍需合法可取得的逐样本标签、观测或判读时期、类定义与参照独立性证明。 [ESA 验证报告 §2.1.2、参考文献，印刷页 13、24](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf) · [Crossref 原登记](https://api.crossref.org/works/10.1016/j.rse.2021.112686) · [历史报告旧入口](https://worldcover2020.esa.int/data/docs/WorldCover_PVR_V1.1.pdf) · [前批 JRC 证据](../../asset_reference_fallback/README.md)

## ONS 2023 年度死亡登记

延续 G2 第 35 批的资产日期疑点。2023 年死亡登记公报发布于 **2024 年 10 月 10 日**，公报链接到伴随的死亡登记系列。该系列 2023 版目录显示 **2026 年 9 月 25 日**，其保留历次下载的界面只为本轮指定附件标示 **Latest**。目录到文件的链路现已固定。官方链接匿名 HEAD 200，声明 Excel 媒体类型和附件名 `annualdeathregistrations2023.xlsx`，返回 `ETag: "babd87531cdbce5ac95af5a3a2089d488e7b84ba"`，无 `Last-Modified` 与 `Content-Length`。两页日期分别写入公报和目录登记。文件修订日期、固定版号及内容哈希留空，亦无证据支持当前附件与 2024 公报所涉数据逐内容相同。 [原 G2 评审](../../../02_taxonomy/science_review/g2_batch35/README.md) · [ONS 公报](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/bulletins/deathsregistrationsummarytables/2023) · [ONS 2023 版目录](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/deathsregisteredinenglandandwalesseriesdrreferencetables/2023) · [附件入口](https://www.ons.gov.uk/file?uri=/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/deathsregisteredinenglandandwalesseriesdrreferencetables/2023/annualdeathregistrations2023.xlsx)

ONS 版目录页脚采用 OGL v3.0 并保留另有说明的例外，官方条款对站内大多数内容给出同一许可框架。本轮保留该范围，未独立确认附件内的具体例外或训练情形。题录支持继续登记为按死亡注册年份组织的人群统计，不能据此确认个体医疗服务暴露或归因。 [ONS 2023 版目录](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/deaths/datasets/deathsregisteredinenglandandwalesseriesdrreferencetables/2023) · [ONS 条款](https://www.ons.gov.uk/help/terms-conditions)

## 执行与复验

执行 `collect.py` 对七个精确入口作五次 GET 技术文档或题录、两次 HEAD；六个返回 200，一个返回 503。官方 PDF 在内存用 `pdftotext` 提取限定段落锚点；未存完整 PDF、点位、栅格或工作簿，未使用账户或提交表单。JSON 的 `source_document_sha256` 针对本轮读取的技术文档或网页表示，HEAD 的 ETag 保持服务响应原值。 [实际回执](source_receipts.json)

从仓库根目录复核已登记回执和负例，使用 Python 3.12，离线不依赖 PDF 工具或网络。在线复取仅用于更新时间点证据；复取可能得到新的目录展示或响应头，应保留不同时间点的回执。 [采集脚本](collect.py) · [校验脚本](verify.py) · [离线结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch32/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch32/verification.json
```
