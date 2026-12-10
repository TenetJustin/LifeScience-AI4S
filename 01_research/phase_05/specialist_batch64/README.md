# Phase 05 第 64 批 · 海洋形态、群落功能及动物摄食随访

固定基线 `96996f798fe87b2084173d50d47d2631647c6aa2`。与第 2–63 批排重后复核三条原 DREQ。海洋自然观察在两个不同尺度获得限定范围补证，常规养殖的动物摄食与后续结果仍待证。本批保存原文摘要、公开正文锚点和正式发布元数据，无科学数据文件、精确位置、操作、干预参数或分子内容。正式准入为零，G2 保持开放。

- **DREQ-0601** Nature 公开作者摘要描述天然现代海水中已观察到的球石藻矿化形态。PANGAEA 的确切附档有样本键与同一类群的直径和质量字段，两者分开建证；质量按作者估算的矿化量解读。只补现代天然样本的形态及生态语境。不同环境中的共变没有证明适应或因果，也没有将历史沉积序列合并为现代实测。 [出版方作者摘要](https://www.nature.com/articles/nature10295) · [正式附档元数据](https://doi.pangaea.de/10.1594/PANGAEA.767576?format=metadata_jsonld)
- **DREQ-0622** 南大洋原著在实际表层水体报告浮游群落尺度的荧光比值 Fv/Fm，作为无量纲光生理功能代理指标，并链接确定的 Zenodo 发布。该观察的粒度是混合群落层，单一类群归属、直接碳固定和呼吸量均无本批证据。此样本层与 DREQ-0601 的类群形态层分别登记。 [作者原著](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.912856/full) · [正式归档元数据](https://zenodo.org/api/records/6989253)
- **DREQ-0427** 续查已知待证。正式作者论文存档的摘要报告日常现场按日记录体重、日粮或摄食等，存档清单只列期刊论文。仍未证同一只动物的实际摄食量在固定观察窗内测得，且随后在有共同个体键的窗口测得生长或健康终点。保持待证，食物供应与实际摄入的区别继续保留。 [作者论文存档摘要](https://zenodo.org/api/records/18799698)

## 文件与复跑

- `adjudications.psv` 记录原需求号、观察及评价单位、必要上下文、纳排、用途与未决证据。
- `evidence_receipts.json` 保存六份实际采用的公开响应、八个原证锚点及三个确切归档对象。已分开标记两份资料发布身份和一份仅可见作者摘要的论文存档。
- `retrieval_notes.json` 保存 11 次未采用的实际请求及响应状态。`verify.py` 与 `verification.json` 保存独立排重、发布身份、证据范围和状态复验。
- `scope_reconciliation.json` 保存本批前后对账。候选范围补证从 253/449 增至 255/449，余 194 项。

在仓库根目录复跑。若保留本次原始响应的临时缓存，可加 `--source-cache` 核对响应字节及哈希。

```sh
python -B 01_research/phase_05/specialist_batch64/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 64
```
