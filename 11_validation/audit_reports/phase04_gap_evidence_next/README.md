# Phase 04.15 传统科学统计、生态目录与 AI 评测的覆盖缺口

固定基线 `694aa11a86a319f550584f50fcf20ff43b0c8589`。本批把五组既有公开案例纳入同一覆盖审查，沿用此前配对、谱系和参照研究。逐项确认传统科学分类或规范已能表达的信息、通用 Schema 与伴随记录可接受的信息，以及公开来源真正缺少的字段或证据。建议 04.15 部分完成。[此前覆盖核验](../phase04_coverage_gap_next/README.md) · [逐项原证](evidence.json)

| 公开案例 | 已有表达或证据 | 缺口和适用处置 |
| --- | --- | --- |
| ONS 可避免死亡 2023 | 公报与独立补充目录说明人群率、年龄标准化及死因分组。通用记录接受人群观测单位说明。 | 当前通用对象没有结构化的统计分母及标准人口字段。某条统计的实际分母、适用人群及发布中的参考时间应由专业剖面和源表支撑。服务暴露及个体结局另需实际证据。 [ONS 公报](https://www.ons.gov.uk/peoplepopulationandcommunity/healthandsocialcare/causesofdeath/bulletins/avoidablemortalityinenglandandwales/2023) · [补充数据目录](https://www.ons.gov.uk/peoplepopulationandcommunity/healthandsocialcare/causesofdeath/datasets/avoidablemortalityinenglandandwalessupplementarydatatables/2023) |
| USGS BBS 原观察与派生趋势 | 原调查和数理分析各有固定 DOI，派生登记明确指向原输入。GBIF 的调查规范可表示明确范围内的未检出。 | 还需实际发布中的调查事件、范围与编码证据。空行、未报告或派生丰度指数都不能确认为直接观测阴性。现有事件关系可表达这个边界，实际内容仍待核。 [原调查](https://doi.org/10.5066/P14SNUV4) · [派生分析](https://doi.org/10.5066/P13NU2PR) · [GBIF 调查资料指南](https://docs.gbif.org/guide-publishing-survey-data/en/) |
| FORMICA_VEG 目录 | 同一 DOI 对应的 GBIF 目录明示 1.6，DataCite 的版本字段为空。现行数据集 Schema 可保存发行者版标。 | 保留两个来源原值。DataCite 单条记录未填写的情况不能提升为标准缺口，也没有证据表明两处填写了冲突值。实际组件、文件摘要和运行采用的副本另核。 [GBIF 注册](https://api.gbif.org/v1/dataset/93fb6063-1eb7-463b-abbb-95d828147d19) · [DataCite 登记](https://api.datacite.org/dois/10.15468/be9pwc) |
| GeoLifeCLEF 2024 | 主办者把机会式出现训练资料与样方评测区分。分享目录可定位测试元数据的一件组件。项目 Schema 的 `asset_kind` 可区分基准资产。 | 竞赛文件 API 的历史匿名请求返回 401。测试标签、切分成员、指标分母、用途权利和实际模型运行均待证。机会式记录的科学角色仍按发生观测处理。 [原主办方说明](https://www.imageclef.org/node/317) · [官方所链分享目录](https://seafile.plantnet.org/d/bdb829337aa44a9489f6/) |
| CORE-Bench 科研计算复现 | 作者固定稿按源论文分配 45 篇训练、45 篇测试，指标按难度与实际计量单位声明。`ai_uses` 表达评测用途与证据等级。现有候选伴随 Schema 可另存运行及输入的版本、组件与摘要。 | 分区属于作者的基准设计。模型预训练暴露、实际运行、试次失败分母和项目独立复验都须具备自己的证据。通用 `ai_uses` 中增写运行标识会被拒绝，沿用伴随记录即可表达。 [作者固定稿](https://arxiv.org/html/2409.11363v2#S2.SS1) · [候选接入既有核验](../run_bindings_integration_next/README.md) |

通用科学类型仍适用原始数据内容。专业统计需要面向研究问题的分母与标准人口，相关来源字段是否实际取得也要单独记录。对生态目录，研究范围、被观测事件、推断结果和实际组件分别核验。AI 用途是发现与研究描述的一部分，真正的运行和评测需要可核同版模型、数据组件、角色、独立性证据及试次结果。此批没有发现应据这五例改写 A/E 分类树的依据。

## 复跑与验收范围

复跑确证十条固定源回执、二十四处字段定位及三个既有访问阻塞。使用 `jsonschema` 对固定 M1 `0.2.0-m1` 数据集、候选运行 `0.1.0-draft` Schema 执行七项结构断言，其中包括核心接受无专业分母的人群描述、拒绝未经建模的统计分母、接受用途陈述但拒绝其内的运行 ID，以及伴随模式要求实际输入摘要。结构检查使用纯合成数据。另有二十二条合成判据测试，覆盖来源字段空缺、版本不符、缺对象范围、基准设计误作实际运行、未知和已证重叠以及缺指标分母。无实际载荷、运行、申请授权或项目科学验收。[验证结果](verification.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
python -B 11_validation/audit_reports/phase04_gap_evidence_next/verify.py | cmp - 11_validation/audit_reports/phase04_gap_evidence_next/verification.json
```

按已有专业剖面工作继续核验真实分母及源字段，以候选运行接入核试点实际版本、输入与独立参照。传统体系更广覆盖、真实记录语义、实际运行与独立复算仍待验收。
