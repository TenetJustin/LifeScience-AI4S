# Phase 05 第 117 批 · 行政统计的过程评价与产出质量

按基线 `cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e` 首次复核 DREQ-0483。联合国 2019 年正式统计质量框架分别定义了过程质量和产出质量的评价层。[联合国 UN NQAF 正式手册](https://unstats.un.org/unsd/methodology/dataquality/references/1902216-UNNQAFManual-WEB.pdf)

美国人口普查局的 2020 年实际档案进一步说明这一区分。过程评价有正式报告目录，产出覆盖质量另有 2022 年正式发布及独立性说明。归档时保留各自评价对象、比较范围、发布版和出处。该证据限行政汇总统计，原需求的实际运行期指标与独立产品质量判定仍待证。[过程评价目录](https://www.census.gov/programs-surveys/decennial-census/decade/2020/planning-management/evaluate/eae.html) · [覆盖质量发布](https://www.census.gov/newsroom/press-releases/2022/2020-census-estimates-of-undercount-and-overcount.html) · [质量与独立性口径](https://www.census.gov/programs-surveys/decennial-census/about/coverage-measurement/similarities-differences-da-pes.html)

`adjudications.psv` 保留原 ID、证据判定和纳入排除条件。`evidence_receipts.json` 保存四个正式来源的版次、访问时间、哈希和四个原始定位。三个返回 HTTP 404 的备用入口及实际替代路径见 `retrieval_notes.json`。本批只读取公开出版物及报告档案说明。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch117/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 117
```

`verification.json` 保存实际验收结果。本批重点范围补齐 0，正式准入 0，G2 开放。
