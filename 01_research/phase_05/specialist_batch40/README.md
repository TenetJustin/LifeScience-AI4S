# Phase 05 第40批 · 天然水体计量与同叶光照观测

固定基线为 `c72b4a9adca94504c29cc4ef2cc481d89ecc9165`。以此前累计 220 条范围证据和 229 项剩余记录排重，新增两项限定范围证据。既有 DREQ、类型处置建议和历史状态保留。

| 候选 | 实际原证与范围 |
| --- | --- |
| **DREQ-0086，A02 天然稳定同位素示踪测量** | 原研究明确采集降水与径流水样，记录实际稳定同位素测量、VSMOW 参照、精密度和资料归档。另一独立水文论文同样公开实测及资料版本。观测比值与之后推断的水源和停留时间分列。此证据补的是物理计量类型，整项水文研究的分类未在本批判决。 [HESS 原文 §3](https://hess.copernicus.org/articles/23/4367/2019/hess-23-4367-2019.pdf) · [EnviDat 1.0 登记](https://api.datacite.org/dois/10.16904/envidat.82) · [ESSD 原文](https://essd.copernicus.org/articles/15/1543/2023/) · [IGB-FRED 版本 3 登记](https://api.datacite.org/dois/10.18728/igb-fred-826.3) |
| **DREQ-0188，A05 野外同叶光照与直接生理量** | 历史论文方法明确每次叶片扩散阻力读数时，在同一对应叶片表面观测入射光。论文图6报告的是配对后的汇总平均点。由此核实同对象、同读数事件的关系，单叶连续载荷仍未取得。第37批当时没有同对象原证的记录继续保留。 [BHL 原始扫描，PDF 第2页和第9页](https://www.biodiversitylibrary.org/partpdf/398712) · [固定出版 DOI](https://doi.org/10.5962/p.398712) · [第37批待证历史](../specialist_batch37/README.md) |

DREQ-0556 和 DREQ-0690 未取得新的逐事件或跨一级不可拆证据，本批不重复计数。 [文献档案复核](../specialist_batch32/README.md) · [图谱边界复核](../specialist_batch36/README.md)

## 取证与复验

- [逐项表](adjudications.psv) 保存观察单位、来源角色、覆盖和纳排限制。[证据回执](evidence_receipts.json) 保存 6 份实读来源、10 处定位、响应 SHA-256，以及两个归档的公开版本。归档文件未读取。
- [访问日志](retrieval_notes.json) 保存 11 次替代或未采信访问。一次受限书目查询返回 429，候选 IAEA 标准路径返回 404。题录、同一作品的镜像以及不能证成同叶配对的冠层论文按实际作用分别记录。
- 在仓库根运行 `python -B 01_research/phase_05/specialist_batch40/verify.py` 复跑 [独立验证结果](verification.json)。若保有原响应，以 `SOURCE_ID.fetch` 存放后可加 `--source-cache 原文件目录` 核对哈希。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 40` 复算 [跨批结果](scope_reconciliation.json)，累计补证 222 项，剩余 227 项。
- 本批未下载自然观测载荷、图表数据附件或测量序列，未记录实验控制条件。正式准入为零，G2 待审。
