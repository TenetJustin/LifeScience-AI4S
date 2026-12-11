# Phase 04.13 Pangu-Weather 原评测与独立发表复评

固定基线 `db01baf63706ad4f15d064243b1edd306586d7ed`。本轮对照同一个公开天气模型的原论文、WeatherBench 2 和 ECMWF 近业务评测。训练来源、选择验证年、报告测试年、预报初始化条件、实际参照和公开指标各按出版物登记。建议 04.13 维持部分完成。[结构化证据与回执](evidence.json)

| 研究及执行方 | 可确认数据和指标 | 独立性范围 |
| --- | --- | --- |
| **Bi 等，Pangu-Weather 原研究。** | ERA5 训练为 1979–2017，开发验证为 2019，主报告测试为 2018，补图另报告 2020 和 2021。主结果按纬度加权 RMSE 和 ACC。正文报告在其设定中 RMSE 通常较 operational IFS 低 10%，较 FourCastNet 低 30%。 | 指标保留作者的测试年、参照与比较口径。开发验证年晚于主测试年，年份本身不能证明模型选择过程没有接触主测试。实际训练成员、逐次选型及精确运行制品待核。 [Nature 论文](https://www.nature.com/articles/s41586-023-06185-3) · [出版登记](https://doi.org/10.1038/s41586-023-06185-3) |
| **Rasp 等，WeatherBench 2。** | 对 Pangu 公开报告 2020 评价，图 1、2 分列 RMSE 和降水 SEEPS，颜色比较 IFS HRES。作者定版说明了 ERA5 初始化和近业务配置的区别。 | 原论文补图已覆盖 2020，故该年只能按外部作者的不同评测记录，未证为原团队从未查看的盲测期。评测参照包含再分析产品，其初始化时刻和资料源不能代表任意线上任务。 [固定作者稿 §§3.6、5.1、6.2](https://arxiv.org/html/2308.15560v2#S3.SS6) · [正式发表 DOI](https://doi.org/10.1029/2023MS004019) |
| **Ben Bouallègue 等，ECMWF 近业务评价。** | Pangu 与 IFS 使用同一份业务 IFS 分析初始化，作者说明没有微调。图 3 一年区间为 2022-03-01 至 2023-02-28。高空 Z500 和 T850 用业务 IFS 分析作参照，欧洲 2 米温度另与地面站 SYNOP 比较。 | 这一结果提供近业务条件下不同时间和参照的独立发表比较。项目未对原文 2018 成绩同设置实跑，也未取得模型和参照的逐项依赖及成员。地面站比较的证据范围限相应端点与地区。 [固定作者稿 §§2–4](https://arxiv.org/html/2307.10128v2#S2) · [正式发表 DOI](https://doi.org/10.1175/BAMS-D-23-0162.1) |

按三个 DOI 的 Crossref 作者表比较，Bi 等原论文作者与两项评测的署名均无同名项。WeatherBench 2 和 ECMWF 评价署名各包含 Matthew Chantry、Peter Dueben 和 Zied Ben Bouallègue。核对时归一化重音和连字符。这支持登记独立于原作者团队的发表结果，同时保留两项评测存在人员联系。未据署名判定实际运行不共享数据、模型或处理代码。[原论文作者表](https://api.crossref.org/works/10.1038/s41586-023-06185-3) · [WeatherBench 2 作者表](https://api.crossref.org/works/10.1029/2023MS004019) · [ECMWF 作者表](https://api.crossref.org/works/10.1175/BAMS-D-23-0162.1)

实际独立比较应绑定具体模型、组件、预测实时可用条件、时空窗口、端点、比较组和参照资料的来源关系。论文选型验证、发表测试、外部再评价与项目逐项复现分别登记。未运行任何模型或取得模型和科学数据载荷。

## 复跑

十份公开文档及书目响应的 SHA-256 和二十七处定位均通过，另作三组发表作者重合比对。两处出版页返回 403，使用 DOI 注册和作者固定 v2 正文补证。初查一次 Crossref 相关性结果错配，已排除该记录并以题名与作者的定点检索核到正式 DOI。十六项合成用例通过。[离线回执](verification.json) · [来源字节回放](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_independent_benchmark_validation_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

第二条命令需要本次公开文档快照，缓存仅供当前复验。链接、摘要及取得时点可从证据文件回查。
