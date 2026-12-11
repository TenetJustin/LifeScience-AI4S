# Phase 05 第124批专业范围复核

本批在 `259425eca2ebca0a92549eccad01e071161d861f` 上复核 DREQ-0493「材料生物相容性及功能评价」。候选从未重点核验转为已审、待证。449 项待补候选中已有 316 项完成重点范围补证，余 133 项。正式准入 0 项，G2 开放。

FDA 的 2022 年补件 P030016/S035 在安全有效性摘要第 8 页将相容性评价指向 2005 年 P030016 的摘要。P030016 原件第 6 页的 Table S-3 确有逐评价项目的结果摘要。本次取得的是项目级结果与引用关系，表内没有关联材料批号、试件和单次观测的字段。原件另提及更早的 P990013，本批只核到引文。两次决定日期用于识别监管记录，不能标作试验形成日期。[2005 年摘要](https://www.accessdata.fda.gov/cdrh_docs/pdf3/P030016B.pdf#page=6) · [2022 年补件摘要](https://www.accessdata.fda.gov/cdrh_docs/pdf3/P030016S035B.pdf#page=8)

21 CFR §814.44(d)(1) 区分批准令、批准公众通知与支撑决定的公开摘要。归档时应能分别定位原始观察、结果摘要和监管状态，并保留文献引用。2023 年 FDA 指导只作相容性术语对照。[联邦法规](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-814/subpart-C/section-814.44) · [FDA 术语指导](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/use-international-standard-iso-10993-1-biological-evaluation-medical-devices-part-1-evaluation-and)

`adjudications.psv` 保存范围、纳排与原裁决。`evidence_receipts.json` 固定六份公开原件的散列、版本与定位。`retrieval_notes.json` 保存零 HTTP 失败和三项实际证据限制。两个验证 JSON 分别记录批内复验及跨批计数。原件正文、试验参数和发布范围以外的记录均未入库。

从仓库根目录运行。

```sh
python -B 01_research/phase_05/specialist_batch124/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 124
python -B 09_scripts/phase05/verify_scope_batches.py --through 125
```

可为批内命令加 `--source-cache <目录>`，以 Poppler 的 `pdftotext` 核摘要页锚点。缓存文件名为收据中的 `cache_key` 加 `.fetch`。
