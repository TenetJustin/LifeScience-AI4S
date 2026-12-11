# Phase 05 第 127 批 · 作物状态报告与区域指标

按基线 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7` 首次复核 DREQ-0404。USDA NASS 的正式说明将季内作物状态报告与州、全国汇总估计分别定义。FAO GIEWS 的 ASIS 产品说明提供另一个独立证据，确认区域级胁迫指示的遥感派生角色和行政区空间单位。[USDA 调查说明](https://www.nass.usda.gov/Surveys/Guide_to_NASS_Surveys/Crop_Progress_and_Condition/) · [USDA 发布说明](https://www.nass.usda.gov/Charts_and_Maps/Crop_Progress_&_Condition/) · [FAO ASIS 产品说明](https://www.fao.org/giews/earthobservation/asis/index_1.jsp?lang=en)

证据支持区分报告、汇总和派生产品三层。原需求仍缺具体植株或器官的直接观察、影像和独立确认标签。未获取实际作物记录、图片、区位明细或任何数据文件，DREQ-0404 继续待证。

`adjudications.psv` 保存原 ID、纳排、观察与评估单位及未决条件。`evidence_receipts.json` 保存三个正式来源的版本、访问时间、哈希及五处定位。`retrieval_notes.json` 保存一个实际返回 404 的备用地址与已核实的替代路径。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch127/verify.py
python 09_scripts/phase05/verify_scope_batches.py
```

`verification.json` 保存批内结果。运行时全量聚合通过，另核当时 125 批 438 行的列数均与各自表头一致。本批新增重点范围补齐 0，正式准入 0，G2 开放。
