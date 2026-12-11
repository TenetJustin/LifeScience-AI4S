# Phase 05 第 103 批 · 注释出处与独立验证

按固定基线 `189c36aead0c1144cc37990d8d80852997cb765a` 的待证队列复核三项原 DREQ ID。两项达到限定元数据或知识关系范围，一项仍待证。

- **DREQ-0027 功能注释及证据关系。** GO GAF 2.2 正式格式分别登记对象、术语、关系方向、引文和证据代码，可另外声明所用词表版本。证据指南定义计算来源与作者陈述等类型。核验适用于注释出处和数据语义，实际功能结论仍需适当的独立证据。[GO GAF 2.2](https://geneontology.org/docs/go-annotation-file-gaf-format-2.2/) · [GO 证据代码指南](https://geneontology.org/docs/guide-go-evidence-codes/)
- **DREQ-0053 蛋白质功能及结构域注释。** UniProt 正式说明分别定义功能说明、有位置特征、证据出处及条目和参考版本。限定为元数据或参考实体，无对象、域名、具体位置或生物学结果的实例。[功能说明](https://rest.uniprot.org/help/function) · [结构域说明](https://rest.uniprot.org/help/domain) · [位置特征说明](https://rest.uniprot.org/help/sequence_annotation) · [版本记录说明](https://rest.uniprot.org/help/entry_history)
- **DREQ-0147 多组学系统调控模型及验证。** TRIPOD+AI 明确训练与评价材料要可区分。该指南可支持来源独立性核验规则，当前仍缺该专业领域已发布的模型版本及独立验证记录。[TRIPOD+AI 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11019967/)

保存七个原始来源的版次、哈希、访问状态和九个文本定位。UniProt 两个网页只返回应用外壳，一条旧路径返回 404。实际证据来自发布者有文档标识和修订日期的 Help API。未收集研究载荷、对象实例或实现内容。

| 文件 | 用途 |
| --- | --- |
| `adjudications.psv` | 逐项保留原 ID、证据状态、纳入排除条件及观测评估单位 |
| `evidence_receipts.json` | 原始发布信息、获取回执和逐条定位 |
| `retrieval_notes.json` | 页面限制和已验证的替代入口 |
| `verification.json` | 工程结构及跨批排重的运行摘要 |

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch103/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 103
```

本批正式准入 0，G2 开放。
