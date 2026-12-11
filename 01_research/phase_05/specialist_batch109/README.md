# Phase 05 第 109 批 · 归档产品角色和结果状态

按基线 `db7de5532c463cc47d5a8c5e5722845a694636cd` 选择两项尚未补齐的需求。DREQ-0040 已由第 106 批补证，本批排除。以下两项增加范围证据，保持待证。

- **DREQ-0041 核酸二级结构与碱基配对。** RNAcentral 两次正式发表说明了二级结构信息的发行角色及计算预测的存在。当前证据只用于识别归档产品和预测层，还缺原需求的直接配对观察、编号语境与置信证据。[2021 刊期原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7779037/) · [2026 刊期原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12807676/)
- **DREQ-0123 扰动实验阴性及失败结果。** HL7 正式规范分别表示阴性解释、未执行或错误导致缺值及误录后撤回。字段约束可帮助核查这几种状态的使用。原需求的独立阴性实证和对照仍待核。[阴性解释](https://terminology.hl7.org/5.5.0/CodeSystem-v3-ObservationInterpretation.html) · [无值原因](https://terminology.hl7.org/5.5.0/CodeSystem-data-absent-reason.html) · [记录状态](https://hl7.org/fhir/R5/codesystem-observation-status.html) · [字段约束](https://hl7.org/fhir/R5/observation-definitions.html)

`adjudications.psv` 保存逐项原 ID、观察与评估单位、纳排和剩余阻塞。`evidence_receipts.json` 保存 6 个正式来源的版次、哈希及 6 处定位。查找原文时遇到 403、404 和超时，`retrieval_notes.json` 留存实际状态和 NCBI PMC 中的合法替代原文。未收集生物实例、具体结构或坐标、方法、个人信息及数据载荷。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch109/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 109
```

`verification.json` 保存实际运行结果。本批重点范围补齐 0，正式准入 0，G2 开放。
