# N00E006 公开参照候选与实际阻塞

2021 年 ESA WorldCover v200 的 `N00E006` 名义范围为东经 6°–9°、北纬 0°–3°。根据 WorldCover 手册 §3.1，以文件名中的西南角和 3° 网格计算该范围。实际有效像元边界仍需获准读取 TIFF 后确认。上一批已核的 CGLS-LC 2021 参照样本由发布方明确保留为非公开。 [WorldCover 手册](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf) · [CGLS 取证](../asset_pilot_precheck_next/README.md)

## 可用影像来源与水体对照

| 候选 | 已核证据 | 适用范围与缺口 |
| --- | --- | --- |
| EC JRC 年度水体，v1.4 | GEE 发布记录 `JRC/GSW1_4/YearlyHistory`，`year=2021`，30 m `waterClass`。STAC 集合范围覆盖目标名义范围。公开使用条款要求引用数据和论文，地图中注明 `Source: EC JRC/Google`。官方下载页标记 v1.4 为停用历史版本，同时列出 2021 的 GEE 入口。 | Landsat 派生产品，可用于水体对照。确切 2021 条目元数据接口匿名请求实测 HTTP 401，目标内的有效观测和像元覆盖未知。JRC 还说明 2015 年后的拓展未接受原始论文版本的同等验证，影像配准可能有误差。 [GEE 官方题录](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory) · [JRC 发布页](https://global-surface-water.appspot.com/download) |
| USGS Landsat 8 两景 | USGS STAC 返回 2021-02-02、2021-08-13 的 Tier 1 地表反射率（Collection 2 Level-2）。两景公开目录的几何都包含 `[6.45, 0, 6.85, 0.45]` 小窗四角，整景云量分别为 8.41% 和 15.02%。该集合原始使用政策明确允许使用与再分发，公开影像需注明 `USGS/NASA Landsat Program`。 | 可用于获准后的独立影像盲标。USGS 公开题录只证明整景日期、足迹和云量，局部 QA、有效月份和实际标注待核。两景无法覆盖整瓦片或证明年内长期水体。与同样使用 Landsat 的 JRC 水体产品比较时，需要保留共享影像来源。 [2 月条目](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr/items/LC08_L2SP_188060_20210202_20210303_02_T1_SR) · [8 月条目](https://landsatlook.usgs.gov/stac-server/collections/landsat-c2l2-sr/items/LC08_L2SP_188060_20210813_20210819_02_T1_SR) · [集合链接的 USGS 政策 §IV](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/atoms/files/Landsat_Data_Policy.pdf) |

WorldCover 的类别 80 为湖泊、水库、河流等水体，同年水面需持续超过 9 个月。JRC 代码 3 对应观测期持续被水覆盖，缺失月份时以有效观测期判定；代码 2 为季节性水体。两类与 WorldCover 80 按条件部分重叠。JRC 代码 0 缺少有效观测，代码 1 无法分解为 WorldCover 的非水体类别。湿地 90、红树林 95 和开阔海域须按各自定义处理。JRC 的 STAC 字段 `proprietary` 链到明确的公开使用条款，本包保留原字段与条款并不推断 SPDX 标识。 [WorldCover 手册表 3](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf) · [JRC 2021 用户手册 “Seasonality” 和 “Yearly History”](https://storage.googleapis.com/global-surface-water/downloads_ancillary/DataUsersGuidev2021.pdf) · [GEE 使用条款](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory#terms-of-use)

## 最小补证条件

1. 获准后锁定具体 Landsat 条目和数据用途，只在上述小窗核实际坐标与 QA 掩膜。记录清晰像元、影像日期、覆盖范围、照片或原始观察出处。两景仅供小窗日期级解译；采集支持同年类别 80 阈值的足够有效月份，或把评测明确限于图像日期级水体存在性。
2. 将 WorldCover 的 10 m 像元与 Landsat 30 m 原始单元配准。在足迹、NoData 与边界漂移检查之后，对纯水面、非水面、混合/不确定三种观测状态作盲判并保留审订记录。把海岸、岛内水体、潮间带和湿地区别登记。两名审阅者独立标注，记录一致性与歧义。比较前核对年份、规模、相同训练样本或影像来源、标签与置信度。无法支持长期水体的单元继续留空。
3. 需要 JRC 辅助时，先在合法运行环境确认 2021 年度条目与区域有效观测，再单列水体对照结果。保持 JRC 派生标签、独立标注和目标模型预测三个角色。数据/算法独立性、获得方式、用途许可与正式试点继续分别审核。

## 实际运行

北京时间 2026-12-11 00:11:23–28，8 个文档/题录请求返回 200，1 个精确 JRC Earth Engine 元数据请求返回 401。对 USGS 政策原址曾尝试的常见问答和 Level-2 说明页返回 403，改用集合明示的政策 PDF，返回 200 并通过 OCR 核读 §IV.A、C–E。其他定位尝试中，JRC `downloads_ancillary` 目录页返回 404，USGS 带 CQL2 过滤的请求返回 403；最终核验只使用正式题录和有界空间时间查询，收据记录实际 URL 和响应摘要。

```bash
python -B 11_validation/asset_reference_fallback/collect.py
python -B 11_validation/asset_reference_fallback/verify.py
```

离线 7 项记录一致性断言通过。本次未请求栅格或影像载荷。参照准入及 G3 保持未通过。 [原始证据收据](receipts.json) · [结构化裁定](review.json) · [实际检查](verification.json)
