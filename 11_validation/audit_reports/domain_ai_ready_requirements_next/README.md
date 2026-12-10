# 12.01 不同研究领域的 AI-ready 数据要求

研究基线为 `9de23389bf0c53b48435ee871ceb0f36d71a2920`。本轮完成医学影像、非病原生态观测、食品营养与公开调查汇总、科研证据四个代表领域的最低要求定义。建议按 12.01 的研究设计范围验收。四个领域用于检验要求能否随科学对象和任务变化，完整 A/E 覆盖、真实资产授权、质量实测及正式准入另有验收依据。G2 和 G3 保持开放。 [Phase 12 研究基线](../../../01_research/gpt_independent_08a_11_12_14/phase-12.md)

## 按领域区分观测单位与证据

| 代表领域 | 进入科学任务的最小单位及证据 | 质量与独立性要求 |
|---|---|---|
| 医学公开目录与影像标签 | 固定研究级、影像级、序列级或帧级对象和标签来源。报告派生标签保留派生方法、原始作用域与不确定状态。将研究级标签用于单张影像须有单张影像的归因和标识。涉及影像空间测量时，按适用格式核对像素间距等物理几何证据。 | 已定义作用域的应标注对象作为分母，单列未知、未提及、不确定及不可归因比例。分区按已授权的病例或受试者及同源序列族，在跨机构推广任务中按临床机构追加审计。固定版 MIMIC-CXR-JPG 的公开目录说明报告派生标签与访问条件。 [PhysioNet v2.1.0](https://physionet.org/content/mimic-cxr-jpg/2.1.0/) · [DICOM C.7.6.2](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.2.html) |
| 生态遥感与公开观测时序 | 地图记录固定版本、空间支持域、观测窗口、类别或测量单位。台站记录固定站点、变量与日期，保留原单位、质量标记和缺失码。地图预测、实地观测和独立参考分别登记。 | 用申报区域、时窗或站点序列的应观测单位记录覆盖、缺失和质量标记，按空间块、来源或时序切分，视任务核对图例和时间对齐。ESA V2.0 报告记录使用了 CGLS-LC 参考数据，也说明这份参考数据不公开。公开报告中的汇总精度无法提供每个评价单元的参考值。 [ESA 报告第 13 页](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf#page=13) · [NOAA GHCNd 格式](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) |
| 食品营养与公开调查汇总 | 成分量固定食品变体、营养指标、数据来源类型、单位与可食质量基准。每份量应保存有克重证据的份量定义。人群统计固定调查轮次、目标人群、估计量、聚合层级及适用抽样权重证据。 | 分开记录未测、量化、低于定量限及公布受限状态。原始 USDA 编码可出现成分量为 `0` 且定量限字段另存的情形，保留原始值和定量限，归一值保持删失语义。食品按同源品项和批次或研究分组，调查按版本与人群族分组。汇总值只支持其定义的人群粒度。 [USDA 数据类型](https://fdc.nal.usda.gov/data-documentation/) · [USDA 名义份量与定量限](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) · [CDC NHANES 权重](https://wwwn.cdc.gov/nchs/nhanes/tutorials/weighting.aspx) |
| 科研证据 | 固定主张或证据片段、原始来源标识、版本、章节或表格位置和核对时点。来源陈述、直接观测、模型推断分别登记，记录派生与编辑更新关系。 | 以应用范围内待复核证据为分母，记录版本、定位与编辑状态核对覆盖。保留撤稿记录的溯源和状态，排除其作为正向证据；关联数据是否受影响另行核对。按同源作品、版本、改写与派生族作独立分区，索引需检查答案可见性。 [Crossref 更新](https://www.crossref.org/documentation/register-maintain-records/maintaining-your-metadata/registering-updates/) · [W3C PROV-O](https://www.w3.org/TR/prov-o/) |

## 按研究任务确定准入条件

- **元数据检索**依赖固定身份、公开来源定位和已确认可发布的字段范围。缺少观测级标注可保留为目录候选。对受控对象只核对公开题录，具体操作的权限按资产版本、实例、目的、执行者、环境和接收者另行验证。 [11.13 权利与许可](../compliance_checklist_next/README.md)
- **监督学习训练**需要明确观测单位、标签或测量定义、预先申明的弱监督范围和任务质量协议。质量、授权和分区账本要与固定发行、任务与观测集合对应。统计缺失或类型不明时保存待证状态。已确认泄漏、越权操作或歪曲标签角色时阻断。 [11.02 指标](../specialty_quality_metrics_next/README.md) · [12.03 标签质量](../supervised_label_quality_next/README.md) · [12.10 分区](../split_design_next/README.md)
- **独立评测**另需独立参考、实际操作授权、冻结的留出记录以及对模型可能接触留出来源的审计。诊断报告自动标签、地图模型输出和公开汇总质量指标的适用范围由其证据界定。多模态任务还需按实际观测时空与对象关系核对对齐。 [12.05 对齐](../multimodal_alignment_next/README.md) · [12.09 泄漏](../ai_leakage_research_next/README.md)
- **科研证据索引**按预定用途授权索引或嵌入相应字段。记录来源、版本、证据关系和索引快照，核对留出答案是否进入上下文。共享目录即可见的字段范围和实际索引字段范围分别审核。 [12.11 加工流程](../ai_ready_workflow_next/README.md) · [12.13 加工溯源](../processing_lineage_next/README.md)

数值阈值、分母剔除规则、纳入人群或空间外推范围须由具体申报任务预先确定。`pending` 表示该目的尚缺证据，`blocked` 表示发现适用于该目的的矛盾或明确禁止。通过合成契约的结果只进入相应研究候选状态。

## 产出与执行记录

- [`requirements.json`](requirements.json) 保存四个代表领域与四种用途的要求、食物组成和调查汇总两个记录形态、分区轴、来源和前置任务。运行时无需网络。
- [`source_receipts.json`](source_receipts.json) 记录九份官方文档的请求 URL、最终 URL、UTC 时间、取得状态、正文大小与 SHA-256、原文定位和适用范围。九份均获得 HTTP 200，正文锚点与下载摘要已对照。发布版未注明的动态页面记录快照，正文未作为研究载荷入库。
- [`verify.py`](verify.py) 与 [`verification.json`](verification.json) 保存独立合成回放。46 项全部通过，其中 19 项应保持待证、8 项应阻断、19 项应进入各自的候选状态。例证覆盖跨发行借用质量、错误套用临床研究级标签、样本泄漏、定量限误解、人群汇总错当个体、撤稿作为正向证据和留出答案进入索引。

从仓库根目录复跑。无需认证、附件或第三方 Python 依赖。

```bash
set -o pipefail
report_dir=11_validation/audit_reports/domain_ai_ready_requirements_next
python -B "$report_dir/verify.py" | cmp "$report_dir/verification.json" -
```

实际核验范围为官方公开说明与合成记录。读取的科学资产原始载荷、执行的数据加工与模型运行均为 0。任何固定发布批次的科学质量、参考可用性、合法用途与分区独立性仍应结合正式试点逐项核对。
