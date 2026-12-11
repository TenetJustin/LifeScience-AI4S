# G2 复判 · One Health 与公共卫生主路径

本批固定 `18d7c1ceb93e31a44b2c7bc23c816aadff00f2f7`，复查 Phase 03 的 One Health 覆盖缺口、M1-R02 和 SCI-02 第 153 条。WHO 等机构的联合声明提供跨部门科学依据，逐资产标签和主路径规则在本项目候选层表达。 [覆盖缺口](../../phase_03/review/coverage.json) · [既有规则](../../m1/cross_domain_rules.json) · [原始联合声明](https://www.who.int/news/item/01-12-2021-tripartite-and-unep-support-ohhlep-s-definition-of-one-health)

| 实证对象 | 复判 |
| --- | --- |
| 欧洲城市绿化的健康影响 | 作者接受稿将城市树冠覆盖变化与热相关人群死亡放入明确的情景分析。候选主路径为 A07.09.03 / E03.05.02.01，支持 One Health 条件标签。树冠覆盖和气温的输入联系另存，估算的健康效应标为模型情景结果。 [作者接受稿及摘要](https://researchonline.lshtm.ac.uk/id/eprint/4668939/) · [出版 DOI](https://doi.org/10.1016/S0140-6736(22)02585-5) |
| 欧洲 2022 年夏季热相关死亡 | 地区温度与人群死亡关系支持具有人群健康结果的暴露类路径。所核报告的气象层作为暴露输入，未证实另有动物、植物或生态系统的健康或管理问题。 [原始结果](https://www.nature.com/articles/s41591-023-02419-z) |
| 纽约市 2015 年街道树木清查 | 官方单项记录及字段确认位置、物种和树木状况。按此范围可候选挂 A06.03.03 / E02.02.01.03，不凭树木的 `health` 字段和志愿者参与加人群健康或 One Health 标签。 [官方资产元数据](https://data.cityofnewyork.us/api/views/uvpi-gqnh.json) |

同名的 Zenodo `8318810` 与 `8318901` 是共用概念 DOI `10.5281/zenodo.8318809` 下两个分别装载 DOCX 和 PDF 的接受稿记录。DataCite 标为 PeerReview 且版本字段留空。Zenodo 的 CC BY 4.0 和 LSHTM 作者存本页面的 CC BY-NC-ND 4.0 各随本记录保存。底层科学资产的发布、版本和许可须各自核验。未下载 DOCX、PDF 或数据载荷。 [Zenodo 两条记录](https://zenodo.org/api/records/8318810) · [第二条记录](https://zenodo.org/api/records/8318901) · [DataCite 类型](https://api.datacite.org/dois/10.5281/zenodo.8318810) · [第二条类型](https://api.datacite.org/dois/10.5281/zenodo.8318901)

建议保留 M1-R02。标签要求可识别的跨部门问题与可追溯的科学联系；同门户、相同地理码或孤立暴露控制项各自不足。科学关系可成立而主要交付对象未决，此时保留候选标签和空主归。第 153 条保持条件同范围映射。需要补齐独立发行的绿化与人群健康结果资产，以及主交付不可分拆的真实多部门例。 [逐条裁决](review.json)

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch6/verify.py | cmp - 02_taxonomy/science_review/g2_batch6/verification.json`。复验检查候选版本、三项原证对照、三项合成边界、归属和论文存档身份。保留所有采用证据、定位点与有关失败尝试。G2 开放。 [来源回执](source_receipts.json) · [实际复验](verification.json)
