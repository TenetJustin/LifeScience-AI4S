# Phase 04.14 · IMERG、NOAA CPC 与 GPCC 的雨量参照复用边界

固定基线 8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4。本轮延续 Wang 与 Yong 的历史评测，追查实际产品关系和观测资料复用。公开文证确认共享观测交换渠道，并确认 NOAA CPC 为 GPCC Monitoring 的部分月量提供方。实际站点记录及该记录是否进入给定月份仍未知。 [上一轮评测审查](../phase04_evaluation_scope_next/README.md)

| 比较对象 | 本轮可证依据 | 不能由此证明 |
| --- | --- | --- |
| V05 Late 未订正字段与 CPC | 历史论文使用 V05 Late 的 precipitationUncal 字段，并以 NOAA CPC 日格点分析进行对照。NASA 产品文档说明 V05、V06 的 Late 未应用相应调整。 | 不足以核定历史 CPC 快照、卫星输入与评价逐成员独立或任何时段的站点交集。 [历史论文 §2.1](https://www.mdpi.com/2073-4441/12/1/243#sec2dot1-water-12-00243) · [NASA 产品说明](https://gpm.nasa.gov/data/imerg) |
| V07 Late | NASA 正式发布说明和 2026-08-13 技术文档表 3 说明 Late 与 Early 使用基于 Final 的气候态订正，V06 未实际应用所说明的调整。 | 气候态继承可确定，某站某日的原记录是否直接进入 Late 估计无法确定。 [NASA V07 发布说明第 2 页](https://gpm.nasa.gov/sites/default/files/2024-12/IMERG_V07_ReleaseNotes_241126.pdf) · [NASA V07 ATBD，表 3](https://gpm.nasa.gov/sites/default/files/2026-08/IMERG_V07_ATBD_final_260813.pdf) |
| V07 Final 的历史月量来源 | ATBD 表 2 将 1998-01 至 2020-12 的回溯期绑定 GPCC Full V2022，2021-01 之后绑定 Monitoring V2022。2015–2018 的假设 V07 Final 对照应检查 Full 分支，不能套用 Monitoring 供应关系。ATBD §2.5 文字将 Monitoring 写成 2020 至今，未解决具体 2020 边界差异。 | 这两支资料都有正式登记，1° DOI 示例仅用于发布身份对照，未由此确定 NASA 实际选用的档案格距、版次逐文件身份或转换。 [NASA V07 ATBD，表 2 与 §2.5](https://gpm.nasa.gov/sites/default/files/2026-08/IMERG_V07_ATBD_final_260813.pdf) · [DWD Full V2022](https://api.datacite.org/dois/10.5676/DWD_GPCC/FD_M_V2022_100) · [DWD Monitoring V2022](https://api.datacite.org/dois/10.5676/DWD_GPCC/MP_M_V2022_100) |
| 日格点、月汇总与站源 | NOAA 档案说明 CPC 为 0.5° 日分析，给出逐格点站数。CPC 原始研究确认日站报使用 WMO GTS。NASA §2.5 明列 Monitoring 可接收由 NOAA CPC 汇集的 SYNOP 月量。DWD Full 登记另指向 GTS 与历史来源，Monitoring 登记同时说明 SYNOP 和 CLIMAT。 | 共同的机构或 GTS 渠道不等价于同一格点制品，也不能证明同一站日进入两个制品。官方材料还指出单站有多个来源时只选择一个合适记录。逐站身份、月份对应、实际纳入、共用观测造成的相关程度分别待证。 [NOAA CPC 技术说明](https://ftp.cpc.ncep.noaa.gov/precip/CPC_UNI_PRCP/GAUGE_GLB/DOCU/PRCP_CU_GAUGE_V1.0GLB_0.50deg_README.txt) · [NOAA CPC 论文](https://ftp.cpc.ncep.noaa.gov/precip/CPC_UNI_PRCP/GAUGE_GLB/DOCU/Chen_et_al_2008_JGR_Gauge_Algo.pdf) · [NASA V07 ATBD §2.5](https://gpm.nasa.gov/sites/default/files/2026-08/IMERG_V07_ATBD_final_260813.pdf) |

本例支持在 AI 评测记录中分别保存估计制品版本及字段、直接订正或气候态继承、交换网络、原始报告提供方、站点与月份及最终纳入状态。格点分辨率相符只能支持地理尺度对齐，不能作为独立性证据。未读取实际站点记录、空间坐标、模型、代码或数据载荷。Phase 04.14 建议维持部分完成。

## 离线复跑

evidence.json 保留 6 份成功官方文档和一次 V05 专页 HTTP 404。fixtures.json 的 15 个测试可验证上述推断边界。verification.json 和 source_snapshot_replay.json 保存结构与原文回放结果，后者通过 7 份响应哈希及 22 项原文断言。

    python 11_validation/audit_reports/phase04_reference_overlap_next/verify.py

加 --source-cache /tmp 可复跑匹配证据哈希的本地文档缓存。需要 Python 3、Git，PDF 复跑另需 pdftotext。
