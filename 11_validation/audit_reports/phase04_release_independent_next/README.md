# Phase 04.13 · FLUXCOM 观测、跨来源基准与固定制品再比较

固定基线 6860dccbf508e705a2187e552bc996d23d164296。以 Jung 等 FLUXCOM 2020 研究为主例，复核站点训练依据、跨来源参照和后续研究的固定产品。两项研究分别记录，Phase 04.13 建议维持部分完成。 [Biogeosciences 正式论文](https://bg.copernicus.org/articles/17/1343/2020/) · [2020 出版登记](https://api.crossref.org/works/10.5194/bg-17-1343-2020)

| 证据角色 | 已核范围和结论 |
| --- | --- |
| 样本角色与模型输入 | FLUXNET 涡度相关塔的估计代表局地测量支持范围，模型建立资料使用站点尺度的这些通量估计，卫星信息与气象信息按模型配置充当输入。2016 年训练论文报告站点交叉验证中跨站差异与平均季节循环拟合普遍较好（R² > 0.7），偏离平均季节周期的 8 日异常表现较弱（R² < 0.5）。训练样本及覆盖不足的地区，逐成员纳入关系仍未核定。 [2016 站点交叉验证研究](https://bg.copernicus.org/articles/13/4291/2016/) · [2020 输入与方法](https://bg.copernicus.org/articles/17/1343/2020/#Ch1.S2.SS1) |
| 季节参照 | GOME-2 检索的日光诱导叶绿素荧光（SIF）是季节尺度的 GPP 代理。2020 论文图 5 报告 2008–2010、共同 1° 网格、月尺度的平均季节循环，全球逐像元平均 R² 约 0.75（FLUXCOM）和 0.6（动态全球植被模型比较组）。原文称卫星轨道及传感器退化问题限制 SIF 对年际波动的可比性。此处对照指标是季节共变，不是 GPP 绝对量实测精度。 [2020 比较方法](https://bg.copernicus.org/articles/17/1343/2020/#Ch1.S2.SS4) |
| 年际参照 | 作者报告 FLUXCOM-RS + METEO 的 2001–2010 全球积分年度陆地碳交换异常与大气反演共变 R² = 0.87，同时记录年际波动幅度偏低。与生态系统净交换（NEE）相比，大气反演推算的陆气净交换包含其他通量项，二者各自的物理边界需要保留。 [2020 比较区分](https://bg.copernicus.org/articles/17/1343/2020/#Ch1.S2.SS4.SSS3) · [年际结果](https://bg.copernicus.org/articles/17/1343/2020/#Ch1.S3.SS2.SSS3) |
| 后续定版比较 | Metz 等的 2025 论文明确使用 FLUXCOM NEE v1 与 RS_V006 配置，加入 GFED 火排放通量派生 NBP 估计，与 2009–2018 的反演季节循环比较。图 3 对比支持峰值时间接近，同时派生制品的振幅较小且排放回落较早。这是一项不同的比较；共同署名者 Martin Jung 同时参与两篇论文，完全独立团队或同版本逐样本复现尚未证实。 [2025 输入与匹配](https://bg.copernicus.org/articles/22/555/2025/#Ch1.S2.SS3.SSS2) · [图 3 结果](https://bg.copernicus.org/articles/22/555/2025/#Ch1.S3.SS2) · [2025 出版登记](https://api.crossref.org/works/10.5194/bg-22-555-2025) |
| 可获取性与版本 | 2020 论文的数据可用性声明给出 MPI 档案 FileID 260、注册后取得的条件以及月尺度产品 CC BY 4.0。实际请求 MPI 档案入口和项目主页均返回 HTTP 503，上游连接超时。后续论文可补证 v1 RS_V006 的身份和比较范围，月产品清单、训练成员、实际文件校验和及现行下载入口仍待证。 [论文数据可用性](https://bg.copernicus.org/articles/17/1343/2020/) · [MPI 档案入口](https://www.bgc-jena.mpg.de/geodb/projects/Home.php) |

## 复跑

evidence.json 保存 5 项成功公开文档及 2 项原始失败回执。fixtures.json 保存 15 项范围和身份断言。verification.json 为离线结构结果，source_snapshot_replay.json 保存实际对 7 个快照哈希及 27 项文档断言做的回放。依赖 Python 3 及包含基线的 Git 工作树。

    python 11_validation/audit_reports/phase04_release_independent_next/verify.py

添加 --source-cache /tmp 可核对与证据哈希相同的本地快照。本轮只取论文、公开登记和门户响应，没有获取原始资料、模型、代码、地理位置或载荷，也未重跑模型。
