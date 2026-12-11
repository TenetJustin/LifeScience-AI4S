# Phase 04.14 · SMAP L4 的评测版本、参照单位与有效分母

固定基线 50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7。Reichle 等，Journal of Hydrometeorology 18:2621–2645，2017-09-28，DOI 10.1175/JHM-D-17-0063.1。核查原论文采用的地面参照、实际评估制品及跨版本外推限制。Phase 04.14 建议维持部分完成。 [期刊正式登记](https://api.crossref.org/works/10.1175/JHM-D-17-0063.1) · [机构公开的出版论文](https://researchmgt.monash.edu/ws/files/256355783/253446627_oa.pdf)

| 评测问题 | 已核范围 |
| --- | --- |
| 实测和同化输入 | 模型把 SMAP L 波段亮温作为同化输入，论文以独立原位土壤水分对照。核心参照是地面测量空间聚合后的参考像元，稀疏网络保留点尺度参照。表层定义为 0–5 cm，根区为 0–100 cm。论文没有提供整流域或年份的训练留出证据，独立参照与按组外推能力需分别保留。 [论文摘要及 §3](https://researchmgt.monash.edu/ws/files/256355783/253446627_oa.pdf) |
| 时间与组件 | 论文 §2 明确使用 2015 年 4 月至 2016 年 11 月的 V2、Science Version ID Vv2030，实际评估的是 3 小时间隔的瞬时 Analysis Update。V2 的 Geophysical Data 是独立的 3 小时平均产品，两个 V2 对象分别有 DOI。NSIDC 对 V8 仍区分瞬时 Analysis Update (02LGW4DGJYRX) 与平均 Geophysical Data (T5RUATAQREF8)。论文指标不能自动沿用到 V8 或时间平均制品。 [V2 Analysis Update](https://api.datacite.org/dois/10.5067/JJY2V0GJNFRZ) · [V2 Geophysical](https://api.datacite.org/dois/10.5067/YK70EPDHNF0L) · [NSIDC V8 组件说明](https://nsidc.org/data/spl4smgp/versions/8) |
| 真实样本分母 | 摘要总体列核心表层和根区分别 43、17 个参考像元，17、7 个不同流域；稀疏点位分别为 406、311。表 2 按尺度拆分，表层 9 km 为 26 像元、17 核心站，36 km 为 17 像元、17 核心站；根区分别是 9 像元、6 核心站和 7 像元、7 核心站。表 2 根区两尺度计 16 个像元，摘要及 §3 的总体为 17 个，本轮无法由公开材料解释。保留原两处限定，摘要总数也不能代替任一尺度分母。 [论文摘要、§3 与表 2](https://researchmgt.monash.edu/ws/files/256355783/253446627_oa.pdf) |
| 真实指标与限制 | 论文报告核心参照 9 km 表层 ubRMSE 为 0.038、根区 0.030，36 km 表层 0.035、根区 0.026，单位均为 m³/m³。模型单独运行在 9 km 的对应比较值为 0.042、0.032。显著改进（5% 水平）在摘要限定为表层。ubRMSE 衡量去均值后的误差离散程度，不能作为偏差值、任意新地点预测精度或任意日期的观测吻合。 [论文摘要与评测结果](https://researchmgt.monash.edu/ws/files/256355783/253446627_oa.pdf) |

原刊直连入口返回 HTTP 403，另一刊方路径以及一个 NASA 旧档案端点均为 HTTP 404，采用 Monash 机构仓储的已出版论文副本和官方 NSIDC/DataCite 登记补证。未读取原位点记录、参考样本位置或任何科学数据载荷。

## 复跑

evidence.json 保存七项成功文档和三项实际访问阻塞。fixtures.json 保存 22 项范围测试，source_snapshot_replay.json 保存 10 项回执哈希和 27 项文证断言的实际重放。普通模式使用 Python 3 与基线 Git 对象，原文模式另需 pdftotext。

    python 11_validation/audit_reports/phase04_validation_claims_next/verify.py

附加 --source-cache /tmp 可对匹配证据哈希的文档缓存复验。没有重算原研究数据或验证模型。
