# Phase 05 第 78 批衍射原始信号、结构验证与构象证据复核

基线 `a7c91780fdef17815ab50d9ad371e945faea3957`。第 2–77 批排重后，本批新增三项限定专业补证，另有一项待证。累计 283/449 项有补证，166 项仍需补证。正式类型准入 0，G2 开放。

- `DREQ-0065`。STFC ISIS 蔗糖单晶中子衍射资料分别登记父研究和仪器原始分件。官方记录确认 SXD、`RAW/Nexus`、分件编号以及 2017 年实验与 2020 年公开发行的不同日期。未核原文件的采集帧或校准。GFZ 同类档案提供从衍射推导的晶格、应变或其他结果，可用作处理级别的边界反例。[父研究](https://doi.org/10.5286/ISIS.E.RB1710484) · [原始分件](https://doi.org/10.5286/ISIS.E.84802292) · [处理结果反例](https://doi.org/10.5880/FIDGEO.2019.023)
- `DREQ-0066`。IUCr 同篇硫酸镁论文分别发布坐标 CIF 组件标识和 checkCIF/PLATON 程序化验证输出。报告含 C、G 警示；未下载坐标或结构因子、未复算报告，无法据此签核结构科学正确性。[组件登记](https://api.crossref.org/works/10.1107/S1600536807036355/br2051sup1.cif) · [实际验证报告](https://journals.iucr.org/paper?BR2051&checkcif=yes)
- `DREQ-0073`。NASA/JPL 和科隆大学 CDMS 的官方文档确认普通乙醇的实测旋转谱可支持 trans/anti 和 gauche 构象归属，同时区分实验谱线、拟合和预测。两个目录各自保留版本。未经核对的逐谱线量值、时序转移与校准仍为空。[原实验论文](https://doi.org/10.1016/j.jms.2008.05.007) · [NASA/JPL 版次](https://spec.jpl.nasa.gov/ftp/pub/catalog/doc/d046004.pdf) · [CDMS 版次](https://cdms.astro.uni-koeln.de/cgi-bin/cdmsinfo?file=e046524.cat)
- `DREQ-0074` 保持待证。已读资料中的量子跃迁、分裂和配分函数可解释谱线及模型，但资料未证可回查的构象占比分母与时序转移关联。该拒计不增加累计数。[CDMS 原说明](https://cdms.astro.uni-koeln.de/cgi-bin/cdmsinfo?file=e046524.cat)

`adjudications.psv` 保存科学范围、纳排和不同观测单位。`evidence_receipts.json` 保存来源、版本、访问日期、响应 SHA-256 及原文位置。`retrieval_notes.json` 保存限流、受限和未用响应。`scope_reconciliation.json` 保存前后排重复算。`verification.json` 保存独立核验输出。本批只保存题录、文档及证据索引，未取载荷、坐标、校准值、测量设置或流程。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch78/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 78
```

验收时附加 `--source-cache /tmp/ai4s-b78` 验证已获取的官方文档、题录和报告字节数、SHA-256 与关键字段。旧响应可以以 `SOURCE_ID.fetch` 命名回放。若来源更新，保留新的获取日期及回执。
