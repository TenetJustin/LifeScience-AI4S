# Phase 01.12 权威分类体系综合复核

对照固定基线 `18d7c1ceb93e31a44b2c7bc23c816aadff00f2f7`、GPT Phase 01 第 7.1 节及其机构案例，核对 14 套体系和 1 组机构证据。本轮按分类对象和实际用途归为九组，便于对比划分依据、优点、局限及可借鉴设计。组名属于本次报告的分析框架。每个来源保留自身命名空间、分类单位、原有层级和版本。 [机器可读证据矩阵](comparison.json)

| 比较组 | 划分与优势 | 局限与可借鉴设计 |
| --- | --- | --- |
| 国家学科标准 | GB/T 13745—2009 基础版及两份修改单界定学科三级层级和交叉统一赋码、参见规则，适合可追溯的国内学科定位。 | 资产的观测单元和数据类型需另有定义。可借鉴单一正式主路径、参见路径和版本迁移三项机制。 [GB/T 官方预览](https://openstd.samr.gov.cn/bzgk/std/showGb?type=online&hcno=4C13F521FD6ECB6E5EC026FCD779986E&request_locale=zh_CN) · [两份修改单证据](../../../01_research/classification_standards/GB_AMENDMENTS.json) |
| 资助申请 | NSFC 2026 根据研究方向，在科学部体系中设申请代码；T 受理代码提供交叉领域入口。 | 基金申请、交叉受理和资产直接内容分别记录。申报方向可作为候选学科和检索线索。 [基金委官方入口](https://www.nsfc.gov.cn/p1/2931/3971/4002/gjzrkxjjsqdm2026.html) |
| 学位与科研机构 | 教育部按学位门类、一级学科及专业学位类别组织培养授权；研究机构和高校按院系、任务及合作主题组织。二者有助于检索专业、培养与科研布局。 | 国家学位授权、机构隶属、科研主题和平台服务分别表达；跨部门主题可链接多个机构。案例为有目的取样。[学位目录与原始机构案例](../institutional_classification_next/README.md) |
| 图书馆文献分类 | CLC 第五版的 Q、R、S 与 LCC 官方 Q、R、S、T 类表展示馆藏路由、编目和检索机制。 | 可采用稳定编目路径、类目导航和跨类参见。两套字母类标范围分别追查；CLC 正式详表缺失，深层对照继续开放。 [CLC 第五版简表](https://library.fudan.edu.cn/xszl/e8/ae/c42129a518318/page.htm) · [美国国会图书馆正式类表](https://www.loc.gov/aba/publications/FreeLCC/freelcc.html) |
| 国际研发统计 | OECD FORD 2015 按研发内容聚合知识来源、对象、方法和应用，分层支持国际比较。 | 粒度不足以定义末端研究主题与数据类型。将宏观统计导出用的参照边和数据资产主路径独立存储。 [Frascati Manual 2015，§§2.42–2.45、表 2.2](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf) |
| 多维研发统计 | ANZSRC 分 FoR、ToA、SEO 分别表达知识领域、活动类型、社会经济目标。FoR 发布原表支持查读定义和排除项。 | 可借鉴分轴设计、范围说明及版本映射。FoR/SEO 工作簿取 2025-10-24，ToA 和 FoR–FORD 官方对应表取 2020-06-30；对应表的发布依据随边记录。 [澳新统计机构发布页](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/latest-release) · [源表差异审计](../phase_01_abs_crosswalk.json) |
| 学术文献索引 | WoS Subject Categories 对来源出版物分类，Research Areas 支持跨库主题聚合。ASJC 对连续出版物题名赋类，OpenAlex 对作品预测主题。 | 适合来源导航、检索扩展和候选发现。ASJC 数字类、SUBJAREA 检索字段、OpenAlex 分类结构标签和自动分类器版本分别保留。出版物或预测类别无法单独证明资产科学归属。 [文献索引官方证据](../indexing_classification_next/README.md) |
| 生物医学知识组织 | MeSH 描述符与树位支持多路径检索；EDAM 独立表述主题、操作、数据和格式；GO 在功能、组分及过程轴上表达知识关系。 | 适合作术语和科学关系证据，或在数据字典中引用操作与格式。不同概念单位需各自有源 ID、版本和关系类型。 [MeSH、EDAM、GO 一手证据](../kos_acceptance/README.md) |
| 生物实体分类 | NCBI Taxonomy 使用 TaxId、名称和谱系表示生物分类实体，可支撑物种过滤、名称解析和生物实体证据。 | 生物谱系回答实体身份，研究学科回答科学归属。项目应记录两个独立表达层，并保留实际资产观测实体。 [NCBI Taxonomy 数据说明](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/taxonomy/) |

## 跨体系对照的实际含义

- **同名条目。** ANZSRC FoR 3103 Ecology 的 Table 4 说明其排除生态环境应用，另指向 4102 Ecological applications，且把若干特定方向路由到其他组。NSFC C03 内含污染生态学、恢复生态学等方向。已有对照可支持部分重叠候选，源节点、两侧范围证据与方向仍需进入跨体系科学复核。 [ANZSRC FoR 原工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [NSFC 2026 代码原图入口](https://www.nsfc.gov.cn/p1/2931/3971/4002/gjzrkxjjsqdm2026.html)
- **同字母类。** CLC 的 Q 是生物科学，LCC 的 Q 是 Science，后者官方分册包括 QH Natural history (General)。同字母不能证明等价。该例同时说明借鉴编目技术和采用源类目语义属于不同设计决定。 [CLC 简表](https://library.fudan.edu.cn/xszl/e8/ae/c42129a518318/page.htm) · [LCC Q 正式分册](https://classweb.org/lcc/Q.pdf)
- **跨单位关系。** 学位代码 0713 生态学、馆藏分类或期刊索引主题、院系的合作主题与科学数据资产可以相关。判断等价需同一语义单位和双向覆盖证据，包含需明确方向，部分重叠需识别共享及排除范围。来源证据只说明关键词或机构关系时，采用参见或相关。 [既有候选映射](../../../02_taxonomy/classification_mapping.csv)

这些设计对应项目的四类用途：用学科路径与文献别名扩展专业检索；用资产定义和数据／操作词表支持 AI 适用性筛选；用版本与迁移记录支撑基础设施；用术语、实体、关系和证据层支撑知识库及科学 Agent。四类用途属于项目设计综合，未赋予外部体系官方评分。采用原则和实际关卡由其各自任务处理。

## 验收、缺口与复跑

本轮在只读的项目原证上核验 39 件登记原件的长度及 SHA-256。读取受控 GPT 文本留存中的 14 行历史比较，通过 LCC Q/R/S/T 原 PDF 核对词项，并分别读验 ANZSRC 四份官方工作簿的封面发行日期。2026 年 12 月 11 日 00:24（北京时间）最终执行 9 项一致性检查全部通过；当时任务表 01.01–01.08 均已登记完成，01.01/01.08 的复核附件均可读。建议主线在归并前置验收记录后登记 **01.12 研究比较完成**。九组矩阵未批准穿透原单位的映射、正式分类代码或 G2。 [运行回执](verification.json) · [01.01 研究边界](../discipline_scope_next/README.md)

CLC 第五版正式详表继续缺失，ASJC 已有官方在线数字表而生产版号及生效日仍待证，GB/T、NSFC 深层代码的全量归一和需目视条目保持原状态。ANZSRC 两条版本差异和一条 N/A 继续留在对应表审计；机构案例与截断的 GPT 历史导出保留证据范围限制。 [Phase 01 原件与结构完整性报告](../../../01_research/classification_standards/PHASE_01_COMPLETENESS.md)

已授权环境从仓库根目录运行下列命令，需要 Python 3.11+、openpyxl、pdftotext 及证据存储清单所登记的留存目录。复跑只核对原件及内容锚点，不重新请求网络。

```bash
python -B 11_validation/audit_reports/classification_comparison_next/verify.py
```
