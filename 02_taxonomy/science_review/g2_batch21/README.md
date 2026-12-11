# 第 98 条景观与空间生态学边界复核

固定基线 `800850c73f32204cad938a9bfcb590c94337f0f1`。本批复核 S17 的安全邻项，补证 A06.04.04 与 E02.03.01.04 的局部条件。第 7 批把 GEDI 生物量密度图与这对节点列为参见，主归未定。第 8 至 20 批未逐项复核第 98 条。本批保留原科学问题、其他映射及候选状态，G2 维持开放。 [第 7 批参见](../g2_batch7/review.json)

**候选纳排。** 直接发布森林景观配置、破碎化、连通性或空间生态过程的结果，支持两轨对应节点的局部条件。区分结构指数、模型和实测过程。以物理遥感量、逐物种范围或适生环境为主体的独立资产按其主要交付另审。保护用途为参见，只有主要报告特定保护目标的成效或优先级时才转审保护节点。

| 可定位交付 | 科学边界 |
| --- | --- |
| Global forest fragmentation change from 2000 to 2020，版本 1 | Figshare 发布元数据证实 DOI、版本 1、2023-06-12 发布日期及两个时期的森林破碎化指标栅格。它直接交付生态景观空间结构指数。无证据将其解释为实测物种迁移或生态过程观测。 [指定版本元数据](https://api.figshare.com/v2/articles/22951232/versions/1) |
| Forest Landscape Integrity Index | 论文支持森林完整性和连通性读出。论文表格更正和独立地图服务都可定位，仍未核定对应作者原始栅格的发行版。作者下载页面需先填写表单，本批没有提交。 [期刊论文](https://doi.org/10.1038/s41467-020-19493-3) · [作者更正](https://doi.org/10.1038/s41467-021-20999-7) · [作者数据入口](https://www.forestlandscapeintegrity.com/download-data) |
| Landsat 8–9 Collection 2 Level-2 | 独立交付为地表反射率、温度等遥感结果，可用作空间生态输入。检核了整个产品族，未锁定单景。 [USGS 产品说明](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products) · [数据 DOI](https://doi.org/10.5066/P9OGBGM6) |
| GAP Species Habitat Maps CONUS_2001 | 2018 年交付的逐物种适生环境预测，与景观连通性结果不同。 [USGS 发布记录](https://www.usgs.gov/data/us-geological-survey-gap-analysis-project-species-habitat-maps-conus2001) · [数据 DOI](https://doi.org/10.5066/F7V122T2) |
| GAP Species Range Maps CONUS_2001 | 2018 年交付的逐物种粗范围，与适生环境预测分开注册。范围覆盖无法证明每点都实测在场。 [USGS 发布记录](https://www.usgs.gov/data/us-geological-survey-gap-analysis-project-species-range-maps-conus2001) · [数据 DOI](https://doi.org/10.5066/F7Q81B3R) |

第 98 条保留「局部条件相同」候选。真实阳性证明了交付角色与版本，数据值、空间覆盖和误差尚未直接验证。保护成效的对照来自合成用例，尚缺真实独立发布样本。没有下载资产载荷。

## 执行记录与复跑

1. 对照前批已完成件、原 S17 裁决及第 91、95、98、99 条映射。保留 98 的相邻规则，记录旧参见。
2. 获取 14 条公开元数据响应。核对版本 DOI、具体发行的元数据、论文更正及版本字段空缺。保留实取日期、响应状态、哈希和取证位置。
3. 回放两个候选叶和一条映射的 7 个前后值。对 5 个真实案例及 5 个合成用例复跑，现场观测与模型输出分别记录。

[review.json](review.json) 保存裁定与未决项。[proposed_edits.json](proposed_edits.json) 保存前后值。[source_receipts.json](source_receipts.json) 保存官方证据响应。[verification.json](verification.json) 保存离线结果。

从包含固定基线的 Git 仓库根目录使用 Python 3 复跑。

```sh
python -B 02_taxonomy/science_review/g2_batch21/verify.py | cmp - 02_taxonomy/science_review/g2_batch21/verification.json
```
