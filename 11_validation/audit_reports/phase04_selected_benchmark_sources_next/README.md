# Phase 04.12 Aurora 气象模型卡与训练、评测来源

固定基线 `8c36807a0e40f68a2c81b5d6d4cbb816a151fbec`。新增 Microsoft Aurora 0.1° 高分辨率天气预报案例，核对发布方模型卡、正式论文、补充资料中的年份及不同评测参照。建议 04.12 维持部分完成。 [结构化证据](evidence.json)

| 已核材料 | 证据范围 |
| --- | --- |
| 发布方模型卡与 Nature 论文 | `microsoft/aurora` 的固定卡提交为 `a96afd7ee6d65e3bd2d476f3be798a25a56f2296`，卡明确链接论文 DOI `10.1038/s41586-025-09005-y`。Nature 在线发表日期为 2025-05-21。卡覆盖多个模型变体，题录更新时间与论文出版日分列。卡中 MIT 声明保留在发布记录，训练资料与研究证明的使用条件分别核查。 [固定卡](https://huggingface.co/microsoft/aurora/blob/a96afd7ee6d65e3bd2d476f3be798a25a56f2296/README.md) · [正式论文](https://doi.org/10.1038/s41586-025-09005-y) |
| 训练、开发验证与测试 | 预训练数据包括预报、分析、再分析和气候模拟。补充表 C3 的一个已披露来源是 ERA5 0.25°，1979–2020。预训练时的开发验证另用 2020 年 IFS HRES 0.25°。0.1° 天气变体微调采用 2016–2022 年 IFS HRES 分析，补充表 C5 的 0.1° 测试年为 2023。不同分辨率、数据源和用途逐项保留。 [补充说明第 14–17 页](https://www.nature.com/articles/s41586-025-09005-y#MOESM1) |
| 分析场评测 | 作者正文报告，92% 的变量、气压层与提前期目标组合中 Aurora 的 RMSE 低于 IFS HRES。Aurora 参照为 IFS HRES 分析，IFS HRES 则使用自身的 HRES T0。最短提前期仍有多个目标由 HRES 表现更好。评分卡气压层和目标的可用范围依据图 5。组合百分比仅作这项评价的作者结果。 [正式论文高分辨率评测](https://www.nature.com/articles/s41586-025-09005-y#Sec6) · [图 5](https://www.nature.com/articles/s41586-025-09005-y#Fig5) |
| 地面站观测评测 | 作者以 WeatherReal-ISD 测量对照，10 米风速结果覆盖 2023-01-02 至 2023-12-19 的所列预报，至 10 天的各提前期。补充说明明确 Aurora 用业务分析初始化，HRES 用 HRES T0，前者有额外同化步骤。地面站资料的出处明确，具体站点成员、与同化的重叠及逐项真实分母未核。 [图 5b](https://www.nature.com/articles/s41586-025-09005-y#Fig5) · [补充说明第 57 页](https://www.nature.com/articles/s41586-025-09005-y#MOESM1) · [WeatherReal 固定作者稿](https://arxiv.org/abs/2409.09371v1) |

WeatherReal 作者稿和 Aurora Nature 论文的署名中共同有 Jonathan Weyn、Haiyu Dong、Kit Thambiratnam。WeatherReal 提供地面观测基准的来源，论文图 5 仍属 Aurora 作者评测。未绑定实际得分所用模型制品或摘要、精确训练成员、授权或站点与同化记录重叠，也未取得第三方同设置复现。本次不存在新的来源访问失败。 [Aurora 作者登记](https://api.crossref.org/works/10.1038/s41586-025-09005-y) · [WeatherReal 固定版本作者](https://arxiv.org/abs/2409.09371v1)

## 复跑

七份公开模型卡、出版物、补充说明及书目响应的 SHA-256、三十处定位和三项署名重合均通过。另有十五项纯合成条件通过，覆盖家族卡与同一模型制品、不同训练阶段、参照和指标分母、初始化条件、同化重叠及第三方复现。没有读取代码、权重、个体或科学数据载荷。 [离线回执](verification.json) · [文档复核回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_selected_benchmark_sources_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

第二条复跑需要 `pdftotext` 和当时的公开文档快照。快照保留在临时缓存，来源、版本、哈希及取得时点见证据文件。
