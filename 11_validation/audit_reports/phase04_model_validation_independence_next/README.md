# Phase 04.14 普通水文模型的独立观察评价

固定基线 `522949b5f52a1d10c98dbf1425697962caf42350`。选取美国国家水模型（NWM）在爱荷华州的公开发表评价，核对模型版本、观测参照的独立性、评价分组及失败指标。原文提供独立未同化参照的有据案例，实际运行与参照成员未取得，建议 04.14 部分完成。 [结构化证据](evidence.json)

## 主案例

Rojas、Quintero 和 Krajewski 的爱荷华大学团队评价 NWM v1.0 的分析与同化配置。时期为 2016 年 5 月至 2017 年 4 月。出版社存入 Crossref 的摘要明确将 Iowa Flood Center Bridge Sensors（IFCBS）观测作为独立、未同化的参照。USGS 既是模型的同化数据来源之一，也是论文的另一比较组。2019-12-17 为注册在线发表日，2020-08 为卷期日期。 [论文 DOI](https://doi.org/10.1111/1752-1688.12820) · [出版社注册摘要](https://api.crossref.org/works/10.1111/1752-1688.12820)

| 论文标示的流域面积组 | IFCBS 参照的作者报告 KGE | USGS 比较组的作者报告 KGE |
| --- | ---: | ---: |
| 大于 10,000 km² | 0.1 | 0.8 |
| 小于 1,000 km² | −0.4 | −0.2 |

摘要表明所得技能随流域尺度与参照角色而异。小流域独立观察组的 −0.4 是有范围的作者评分。两组对象集合、实际分母和现场时间对齐尚未核对，不能用两个分数之差单独归因于同化。 [公开评分摘要](https://api.crossref.org/works/10.1111/1752-1688.12820)

## 同主题研究的参照与版本

Seo 等使用 NWM 1.2.2 的配置要素，原文所述当时业务版为 2.0。接受稿描述 2016–2018 年 140 个同化观测站及 70 个下游评价站。论文第 7 个 PDF 页面说明这些评价站也可为其下游河段提供同化观测，作者改用对应上游模拟结果作比较，并说明所依赖的假设。作者分别列同化、无同化和持续性对照，报告许多地点的持续性 KGE 优于无同化模型。该证据支持选择真实比较组和报告失败案例，两项研究在版本、观测范围及分母上各自保留。 [正式 DOI](https://doi.org/10.1111/1752-1688.12955) · [NOAA 收录的作者接受稿，第 4、7、9 页](https://repository.library.noaa.gov/view/noaa/57039/noaa_57039_DS1.pdf)

两项论文正式署名中，Quintero 与 Krajewski 重合。后作提供不同配置下的比较和参照边界，仍缺同设置复现证据。NOAA 的回顾模拟目录中另有其他发行代次；目录的版本或最新模型不能代入论文实际使用的配置。 [前作登记](https://api.crossref.org/works/10.1111/1752-1688.12820) · [后作登记](https://api.crossref.org/works/10.1111/1752-1688.12955) · [NOAA 回顾模拟目录](https://registry.opendata.aws/nwm-archive/)

科学问题到数据角色的记录应绑定预测所用的配置、观测来源、数据进入同化的阶段、独立评测需求、流域组和评价时段。公开论文中“独立未同化”的陈述属于发表证据。本批没有原始观测成员、完整模型校准历史、逐站对照或实际运行，未将这项发表证据升级成项目实测、资产准入或关卡结论。

## 复跑

七份核心公开文档或目录的字节摘要和三十三处定位通过。两个 Wiley 入口返回 403，改用出版社注册摘要与 NOAA 收录的作者接受稿。十四项合成检查复跑通过，覆盖同化点误算独立、版本错配、合适失败指标和复跑资料缺失。未读取模型、程序、资产载荷或敏感记录。 [实际回执](verification.json) · [来源字节复核](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_model_validation_independence_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

第二条复跑需要相同公开文档快照及 `pdftotext`；快照仅保存在临时目录，固定获取时间和摘要见证据索引。
