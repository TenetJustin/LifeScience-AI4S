# M1-SCI-03 · 海洋资源评估与植物性状发布

基于 `a94b822d59341980d6df68a0920a4e8435254f30`，为此前继承候选的 P03-26、P03-27 补齐原发布说明、访问与权利边界和直接科学对象。 [既有压力案例](../../../02_taxonomy/m1/stress_review.json) · [本轮裁定](review.json)

## P03-26 RAM Legacy v4.66

维护者将 2024-11-06 发布物称为 **4.66-assessment-only**。Zenodo 发行记录和 DataCite 都给出 `v4.66`、版本 DOI `10.5281/zenodo.14043031`、概念 DOI `10.5281/zenodo.14043030` 和 CC BY 4.0。Zenodo 的 `revision=4` 随记录保存。发行清单只列一个 `RAMLDB v4.66.zip`。对该清单中的确切 URL 发匿名 HEAD，返回 200 及 111,883,889 字节，长度与目录一致。记录公布的 MD5 未通过文件实际计算，未解压档案或审验内部字段。 [维护者发布说明](https://www.ramlegacy.org/) · [Zenodo 发行](https://zenodo.org/api/records/14043031) · [DataCite 对照](https://api.datacite.org/dois/10.5281/zenodo.14043031)

维护者说明其直接对象是受商业开发海洋种群的资源评估记录。术语表分别列有产卵种群生物量 SSB、瞬时捕捞死亡率 F、调查估计生物量 survB、允许捕捞量 TAC；同一指标的来源可能是模型评估、调查或管理参考值。保留 A08.07.03 / E04.03.02.02 候选，天然海洋种群可参见，水产养殖及实际数据表覆盖需各自依据。 [原始术语表](https://www.ramlegacy.org/stock-summary-description/)

## P03-27 TRY 植物性状数据库 v7

TRY 发布方明确 2026-09-04 发布 Version 7，本次公告页报告 22,860,407 条性状、306,701 个植物分类单元，以及与 GBIF 对齐的分类口径。其独立 Database 技术说明仍以 v6 为当前版本，描述 WFO、单位标准化及部分可换算性状的计算记录。保留 v6 技术证据与 v7 发行说明的差异，v7 逐条导出的字段和换算路径待验证。 [官方 v7 公告](https://www.try-db.org/TryWeb/Home.php) · [数据库技术说明](https://www.try-db.org/TryWeb/Database.php)

数据库直接汇集植物性状记录，官方申请说明可按性状、物种或来源集选择。保留 A06.01.03 / E02.01.01.03 候选。性状记录自身不能确定生理机制或因果效应；观察单位、采样条件、测量方法、计算值及数据来源需保留。探索界面只供准备申请，File Archive 是互补存储渠道。本轮未定位 v7 特定导出对象或独立版本 DOI。 [官方数据入口](https://www.try-db.org/TryWeb/dp.php) · [申请规则](https://www.try-db.org/TryWeb/Prop0.php) · [互补文件档案](https://www.try-db.org/TryWeb/Data.php)

公开记录默认 CC BY 4.0，临时受限和禁运记录仍由各数据保管者按 IPG 管理。申请流程需完成注册，受限记录可能另需保管者许可。已核的是公开条款与入口，未核项目条目级许可或发放范围，未提交申请。 [TRY 知识产权指南第 1–2 节](https://www.try-db.org/TryWeb/TRY_Intellectual_Property_Guidelines.pdf)

## 实际运行

2026-12-11 01:04（北京时间）执行 11 次公开目录或说明 GET 与 1 次确切归档 HEAD，全部 HTTP 200；7 项离线检查通过。未下载研究数据载荷，未完成实际使用核验、正式准入或 G2 批准。 [来源回执](source_receipts.json) · [实际验证](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch10/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch10/verify.py
```

在线取证使用 `pdftotext` 定位公开知识产权指南，不跟随跳转。离线验证使用已保存收据。
