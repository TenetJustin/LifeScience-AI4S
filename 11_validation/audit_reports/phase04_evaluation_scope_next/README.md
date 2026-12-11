# Phase 04.14 · IMERG 日降水评测的版本、参照与纳入条件

固定基线 0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52。Wang 与 Yong 在 Water 12(1), 243（2020-01-15）比较两套卫星日降水估计。实际研究问题是两套特定估计在可匹配地面格点上的比较。Phase 04.14 建议维持部分完成。 [正式论文](https://www.mdpi.com/2073-4441/12/1/243) · [期刊 DOI 登记](https://api.crossref.org/works/10.3390/w12010243)

| 科学问题与资料要求 | 正式证据支持范围 |
| --- | --- |
| 同批比较的版本 | 作者使用 IMERG Late V05 的未订正 precipitationUncal 字段，对照 GSMaP_MVK v7。GSMaP_Gauge 为另一制品，使用 NOAA CPC 地面雨量分析作订正。NASA 说明 V05、V06 的 Late 未应用该月雨量计调整，V07 的 Late 含基于 Final 的气候态雨量计信息，Final 含 GPCC 月尺度调整。新版或另一运行的相关性不能借前版的同名制品推定。 [论文 §2.1](https://www.mdpi.com/2073-4441/12/1/243#sec2dot1-water-12-00243) · [NASA 产品说明](https://gpm.nasa.gov/data/imerg) |
| 验证参照与纳入范围 | 该论文用 NOAA CPC 的地面雨量格点分析作参照。它将雨量计资料整理到格点，有别于直接以独立逐站原始雨量为标签。比较对齐到 0.5° 和日尺度，2015-01-01 至 2018-08-31，只纳入至少一个雨量计的格点。作者也指出重采样会减弱强事件强度，该限制影响无站点及短时事件的解释。 [论文 §2.1–2.2](https://www.mdpi.com/2073-4441/12/1/243#sec2dot2-water-12-00243) · [NOAA 存档目录](https://psl.noaa.gov/thredds/catalog/Datasets/cpc_global_precip/catalog.html) |
| 结果与重复使用 | 论文图 2 所述历史 IMERG 比较给出 CC=0.67、RMSE=6.38 毫米/日、ME=0.21 毫米/日。这组指标适用于上述有站格点与时段，未评价无站格点、小时尺度、V07、Final 或 GSMaP_Gauge。若将来用基于雨量计订正的制品与另一套雨量计分析比较，CPC 与 GPCC 的逐站重合、校正输入与验证成员是否独立仍需证据。 [论文 §3.1](https://www.mdpi.com/2073-4441/12/1/243#sec3dot1-water-12-00243) · [NASA 雨量计订正说明](https://gpm.nasa.gov/data/imerg) |

## 获取与复现边界

旧 NOAA 说明路径返回 HTTP 404。NOAA 官方存档目录可访问，这里只核目录身份。JAXA 项目入口回 HTTP 200，但返回停运公告，无法以该页证明当前历史 GSMaP 发行可取得。版本事实回查正式论文，尚未获得评测所用的逐文件校验和，也未核定 CPC 与 GPCC 的逐站交集。 [JAXA 项目入口](https://sharaku.eorc.jaxa.jp/GSMaP/index.htm)

evidence.json 保存六份文档回执（包括两项获取限制）。fixtures.json 保存 15 个范围案例。verification.json 和 source_snapshot_replay.json 分别保存结构验证和实际来源回放，后者验证 6 份哈希和 21 项文档断言。只取论文、目录等元数据和服务公告，没有访问科学数据、模型、代码及位置记录。

    python 11_validation/audit_reports/phase04_evaluation_scope_next/verify.py

添加 --source-cache /tmp 可重验与 evidence.json 哈希匹配的文档缓存。未重新运行科学比较。
