# G2 两项临床候选的实际交付边界复核

本轮用固定的公开发布元数据复判 Phase 05 既有的 DREQ-0291 与 DREQ-0306。两条都已有逐项专业说明。本轮增加具体发布和底层关系证据，既有补证计数保持独立。实际取回的是注册和项目说明，数据载荷下载为零。 [证据回执](source_receipts.json) · [逐项裁决](review.json)

| 候选 | 原证可以支持 | 待证 |
| --- | --- | --- |
| DREQ-0291 心血管生理信号与疾病状态 | PhysioNet 与 DataCite 相互确认 PTB-XL 1.0.3 及版本 DOI。发布说明列出按 `ecg_id` 可连接的波形与 SCP-ECG 声明，区分诊断、形态及节律。复判支持窄义的心电信号与同记录声明复合候选。 | 划分诊断声明、机器初始报告、人工复核与外部确诊状态。字段缺失或未知与临床阴性各自存储。患者级推荐划分需要对实际输入重新检查。 [官方发布说明](https://physionet.org/content/ptb-xl/1.0.3/) · [DataCite 版本记录](https://api.datacite.org/dois/10.13026/kfzx-aw45) |
| DREQ-0306 关节功能和影像 | NIH 项目说明指出部分访视收集膝关节 MRI、检查与问卷。支持根据直接观察分别建模结构、功能和派生结局。 | 项目说明的收集组合无法确立具体发行包、文件、键、侧别和实际对时。NDA 门户返回应用外壳，未取得这些证据。保留来源访问和逐端授权的核验条件。 [NIAMS 研究说明](https://www.niams.nih.gov/grants-funding/funded-research/osteoarthritis-initiative) · [NDA 门户](https://nda.nih.gov/oai/) |

PhysioNet 1.0.3 来源页标为 CC BY 4.0。DataCite 的权限列表为空，发布页的权限表达独立保存。仅当记录来源与版本一致时才使用该许可证信息。OAI 的具体发行和使用权另行核验。 [PTB-XL 发行许可证](https://physionet.org/content/ptb-xl/view-license/1.0.3/)

运行 `python -B 11_validation/audit_reports/g2_type_intake_batch7/verify.py`，离线复核两个既有 DREQ、四个否定例、来源引用及正式准入状态。原元数据可从回执所列留存位置复查 SHA-256。已保留一次未确认身份的 NDA 研究编号请求，未用于裁决。G2 仍开放。 [实际复验](verification.json)
