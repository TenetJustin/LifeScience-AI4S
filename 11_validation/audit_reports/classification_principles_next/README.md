# Phase 01.13 分类设计原则复核

以 `18d7c1ceb93e31a44b2c7bc23c816aadff00f2f7` 固定历史候选关系和反例。01.12 比较报告已由主线验收，复跑其 39 件原证与 9 项检查均通过。借鉴的范围覆盖学科与研发分类、文献索引、教育和机构体系、跨体系语义关系及资产版本。原体系保留自己的对象、用途、代码和版本。 [01.12 比较](../classification_comparison_next/README.md) · [01.01 范围](../discipline_scope_next/README.md) · [01.08 机构研究](../institutional_classification_next/README.md)

| 原则 | 项目采用方式与可反证边界 |
| --- | --- |
| 每轨一个正式主分类 | GB/T 13745—2009 §5.8 支持借鉴统一赋码和交叉参见。每轨不同代码不能同时作同一资产的正式主分类，证据足够时 A、E 可各有一个。候选、历史与参见保留独立字段，已有反例会拒绝重复主类。 [官方预览](https://openstd.samr.gov.cn/bzgk/std/showGb?type=online&hcno=4C13F521FD6ECB6E5EC026FCD779986E&request_locale=zh_CN) · [分类用例](../g2_batch1/phase07_recheck.json) |
| 用祖先范围检查等价和包含 | FORD §2.43 的内容、对象、方法与应用有助于定义各端范围。依据 SKOS 分别记录方向、相关和等价所需证据。遗传与细胞资料可分别跨 A01/A03、在 E 仍为 E01 内部，综合辅助类不能自动互换。 [FORD 官方原文](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf) · [W3C SKOS §10](https://www.w3.org/TR/skos-reference/#mapping) · [案例 G2-B1-08](../../../02_taxonomy/science_review/g2_batch1/adjudications.json) |
| 按直接交付内容判定资产 | WoS Categories 与 Scopus ASJC 的来源分类适用于来源导航。GeoLifeCLEF 竞赛包主要评价预测任务，独立的物种出现记录须核验自己的发布。LAB-Bench 的题录支持科研任务能力评测，具体工具调用待运行证据。两项沿用既有候选处置。 [官方体系对照](../indexing_classification_next/README.md) · [案例 P03-18、P03-20](../../../02_taxonomy/phase_03/review/stress_cases.json) |
| 学位、组织和主题保留各自语义 | 教育部目录服务学位授权及培养，剑桥跨院系主题服务研究协作。机构关系可用作科学检索入口，但应独立于科学父子关系。相同原则用于 S09：因一个组成单元处在整体组织成果之内而自动生成独立资产的做法，已被固定反例挡住。 [学位目录与国际机构案例](../institutional_classification_next/README.md) · [案例 S09](../../../02_taxonomy/science_review/g2_batch4/README.md) |
| 观测、推断和干预分别保留证据 | FORD 研究对象与方法规则结合 NIST 设计术语支持细化证据语境。E-MTAB-6967 是不同阶段的全胚样本，单细胞测量分辨率无法证明同细胞复测，HEST-1k 空间配对也无法单独证明动态。仍需有效范围与独立正反例才能确认关系。 [NIST §5.3.3.3.2](https://www.itl.nist.gov/div898/handbook/pri/section3/pri3332.htm) · [S16 及动态映射 227](../../../02_taxonomy/science_review/g2_batch5/README.md) |
| 版本化管理身份与迁移 | DCAT 3 的资产、分发和系列关系为建模依据。四腔心脏 DOI 可定位登记，两处显式版本字段均为空，原称 v2 保留待证。研究路径迁移记录旧树和新树版本、依据与理由，正式迁移依发布注册表复核。 [W3C DCAT 3](https://www.w3.org/TR/vocab-dcat-3/) · [四腔心脏登记裁决](../../../02_taxonomy/science_review/g2_batch1/adjudications.json) · [候选路径迁移](../../../02_taxonomy/m1/node_history.json) |

六条原则可分别用于专业检索、AI 数据筛选、基础设施的版本更新和知识图谱。推荐验收 01.13 的设计原则研究。G1 已确认 A/E 双轨，G2 仍开放，正式编目、类型准入和分类号依既定验收执行。

## 复验

从仓库根目录执行 `python -B 11_validation/audit_reports/classification_principles_next/verify.py`。脚本核对 01.12 当前的验收状态、6 件留存原证 SHA-256、3 条既有权威来源回执及 12 项固定案例与候选条件，结果均通过。M1 原版 35 项、迁移 35 项、分类 17 项用例全部通过，G2 第 4、5 批运行输出均与留存结果一致。原证需从授权留存目录访问，复跑不重新获取在线文件。 [机器可读原则](principles.json) · [核验结果](verification.json) · [实际执行记录](execution_log.json)
