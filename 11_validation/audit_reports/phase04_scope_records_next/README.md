# Phase 04.13 SoilGrids 2.0 数据角色与空间评估

固定基线 `ba93acc0241adab029fa39d63a191a3f1f374402`。本轮新增 SoilGrids 2.0 全球土壤制图实例，核对正式论文、ISRIC 产品说明与 WoSIS 参考发布。明确公开预测、拟合输入、交叉验证、经验覆盖率及原论文解释之间的关系。建议 04.13 保持部分完成。 [原证和结构化记录](evidence.json)

| 项目 | 核验结论及范围 |
| --- | --- |
| 科学任务与发布 | 使用可追查的土壤剖面观察和环境协变量估计网格属性，输出按属性及深度分列的预测与区间。论文描述 2020 年运行，正式出版于 2021-06-14。ISRIC 说明产品滚动发布，未绑定今天的分发文件与论文运行的实际字节。试探性的发布 DOI 未解析，完整运行或产品标识继续待核。 [正式论文](https://doi.org/10.5194/soil-7-217-2021) · [ISRIC 发布说明](https://www.isric.org/explore/soilgrids) · [滚动发布说明](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs_01.html) |
| 来源与成员 | 作者报告约 24 万个土壤剖面、超过 92 万个土层。WoSIS 2019 快照可独立定位，2018 的程序手册另有 DOI。论文同时记载部分输入只授权特定 SoilGrids 应用或可视化；公共快照与实际入模成员的逐项对应尚未证。 [WoSIS 论文](https://doi.org/10.5194/essd-12-299-2020) · [WoSIS 2019 快照](https://doi.org/10.17027/isric-wdcsoils.20190901) · [程序手册](https://doi.org/10.17027/isric-wdcsoils.20180001) |
| 分折与数值评价 | 作者用 10 折空间均衡交叉验证选择模型，同一剖面观测保持在同一折。作者表 4 报告 MEC 从粗颗粒 0.31 至容重 0.74。空间均衡的各折仍可代表近似同一采样总体。原文明确不保证这组交叉验证对全局总体无偏。该范围保留作者折内设计与报告结果，实际成员及独立外域验证待证。 [模型选择 §2.4.1](https://soil.copernicus.org/articles/7/217/2021/#Ch1.S2.SS4.SSS1) · [数值评价 §3.3](https://soil.copernicus.org/articles/7/217/2021/#Ch1.S3.SS3) |
| 区间与原文冲突 | Q0.05—Q0.95 是名义 90% 的预测区间。表 6 的正文说明多数 PICP 为 0.88–0.92，粗颗粒约 0.95，砂约 0.78–0.80。方法 §2.5.2 将高于名义覆盖表述为不确定性低估，结果 §3.3 又将粗颗粒约 0.95 表述为高估。保留两个位置的原文、经验覆盖值及高低方向，作者的统一解释留空。 [区间定义 §2.5.2](https://soil.copernicus.org/articles/7/217/2021/#Ch1.S2.SS5.SSS2) · [表 6 及结果 §3.3](https://soil.copernicus.org/articles/7/217/2021/#Ch1.S3.SS3) |

预测结果的 CC BY 4.0 来自论文的代码与数据可用性说明。WoSIS 快照的注册权利字段未单列授权，作者同时明确部分训练数据使用范围受限。拟复用实际组件时，应以所用发行和相应来源的许可核对。没有读取训练成员、栅格、位置或模型制品，未重算相关指标。 [论文可用性说明](https://soil.copernicus.org/articles/7/217/2021/) · [WoSIS DataCite](https://api.datacite.org/dois/10.17027/isric-wdcsoils.20190901)

## 复跑

八份公开文档及 DOI 回执均 HTTP 200，实际字节哈希和三十处定位通过。十三项合成范围检查及三项合成覆盖方向判断通过。没有确证匹配训练清单、独立外域评价或实际用途授权。 [离线回执](verification.json) · [公开文档快照回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_scope_records_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

带缓存的复跑需要同一组公开文档快照。快照留在临时目录，来源、取得时点和哈希可从证据回执重新定位。
