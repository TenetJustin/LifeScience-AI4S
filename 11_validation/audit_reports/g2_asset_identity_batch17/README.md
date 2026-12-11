# M1-SCI-03 · HRS-HCAP 原论文早期输入与后发版本

基于 `9de23389bf0c53b48435ee871ceb0f36d71a2920`，针对前批未能绑定的 2022 年人群患病率论文输入版本复核。唯一重点是确定原研究实际用过哪一阶段的数据，以及它与 2024 产品的区别。 [前批版本记录](../g2_asset_identity_batch16/README.md) · [结构化处置](review.json)

## 可建立的历史关系

密歇根大学正式《HRS-HCAP Summary Cognitive and Functional Measures Data Documentation Report》PDF 第 3 页的 Correction note 点名原论文和出版日期，**确认该论文使用 2016 调查波次的早期数据版**。说明明确 2024 公开发行与原分析输入存在编码、填补和抽样权重等差异，并记载某些个体的诊断分类发生变化。文档作者称全国加权患病率等主要结论保持不变。本次只记录作者判断，未复算。 [发放方正式勘误，PDF 第 3 页](https://hrsdata.isr.umich.edu/sites/default/files/documentation/data-descriptions/1684418934/HRS-HCAP-Summary-Cognitive-Functional-Measures-Data-Documentation%20Report.pdf) · [原始论文公开存档](https://pmc.ncbi.nlm.nih.gov/articles/PMC9593315/)

发布方《Respondent and Informant Data Final Version 2.0》PDF 第 9–10 页补证，V2.0 修订旧诊断变量并更新受访者文件，知情人文件保持不变。前批已固定的两个 2024 发行继续各自登记。原文参考文献第 26 条引的是 2016 HCAP 协议摘要入口。该网址现以公开迁移页指向 2016 产品路径，目标路径 HEAD 301 指向当前 Respondent and Informant 产品。该迁移验证了源项目沿革，未提供早期文件精确标识。 [发布方 V2.0 变更说明，PDF 第 9–10 页](https://hrsdata.isr.umich.edu/sites/default/files/documentation/data-descriptions/1789588776/hc16_dd_finalv2_RM.pdf) · [论文所引旧网址](https://hrsonline.isr.umich.edu/index.php?p=shoavail&iyear=ZU)

## 分发与权限

| 已验证对象 | 版本与角色 |
| --- | --- |
| HRS-HCAP 公共汇总和访谈文件说明 | 两份 PDF 同时取得 HTTP 200 的公开文档 HEAD，长度分别为 554,290 和 357,441 字节，与说明文档响应大小一致。未访问任何对应研究数据文件。 [来源收据](source_receipts.json) |
| HCAP22 | 官方勘误文档列为原论文相关分析代码入口。公开物件 `refs/heads/main` 当前指向 `2c1ee1d74517e87c590ddbd4887040915aeed97c`，题录为 MIT。 [HCAP22 仓库登记](https://api.github.com/repos/rnj0nes/HCAP22) · [分支引用](https://api.github.com/repos/rnj0nes/HCAP22/git/ref/heads/main) |
| HCAP23 | 官方文档列为使用更正 HCAP 数据的分析代码入口。公开物件 `refs/heads/main` 当前指向 `16dea795a735ebaf9b5b0492b5ce1a06ba69b09c`，题录为 MIT。 [HCAP23 仓库登记](https://api.github.com/repos/rnj0nes/HCAP23) · [分支引用](https://api.github.com/repos/rnj0nes/HCAP23/git/ref/heads/main) |

两个 Git 引用定位代码库公开状态，未核作者实际执行的提交，MIT 不传递到受控研究数据。早期分析输入的准确发行名、DOI、特定文件、校验值和授权仍待作者或发放方明确。G2 案例继续使用原论文的患病率研究范围，数据引证可登记 2016 波次早期版与后发 2024 年发行有区别。 [前批正式数据发行](../g2_asset_identity_batch16/README.md)

## 实际复验

2026-12-11 02:16（北京时间）共 11 条正式取证请求，10 次 HTTP 200，旧项目迁移入口 HEAD 1 次 HTTP 301。初步定位中，期刊出版网页返回 403，Europe PMC 请求出现 404 和超时，转用公共 PMC 正文题录与发放方正式勘误。离线 6 项通过。未请求科学载荷或论文补充表，未运行分析代码或提交账户请求，未进行正式准入，G2 保持开放。 [真实回执](source_receipts.json) · [离线结果](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch17/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch17/verify.py
```

在线收据需要 pdftotext 定位两份公开说明的指定页。程序不跟随重定向，离线运行只重放已保存的公开证据。
