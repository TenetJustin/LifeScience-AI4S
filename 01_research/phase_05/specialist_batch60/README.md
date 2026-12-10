# Phase 05 第 60 批 · 海洋阶段形态与群落光生理

固定基线 `9a815858aaa8d81b9b147bb6d9b4c5402e891561`。与第 2–59 批排重后复核两条原需求。阶段形态观察子范围获得补证，具体真核类群的光生理归属仍待证。未获取科学文件、数据行、精确位置或操作资料。正式准入为零，G2 保持开放。

- **DREQ-0608** 海洋原著记录普通球石藻的不同阶段形态。作者链接的 PANGAEA 正式附档包含真实采样时间字段及 `Calcidiscus leptoporus` 的 `HOL` 形态丰度，以每升为分母。采样时点和形态是观察层，生活阶段是原作者的解释层。只补按实地采样时间区分的形态观察，独立生理功能、单个个体的阶段转换与实测倍性仍未核验。保留阶段和功能分列的原裁决。 [作者原著](https://bg.copernicus.org/articles/18/1161/2021/) · [PANGAEA 正式附档元数据](https://doi.pangaea.de/10.1594/PANGAEA.922933?format=metadata_jsonld) · [注册发布关系](https://api.datacite.org/dois/10.1594/pangaea.922933)
- **DREQ-0607** ETH 的机构记录可读现场航线研究的作者摘要。Edmond 正式档案 `10.17617/3.HY4EZM` 版本 1.0 分别列出群落光生理及类群计数成员。归档说明保留邻近环境变量对应，仍缺可把某个直接生理读数归属于已识别微型真核类群的证据。出版方全文入口返回 403，保持待证。 [机构作者摘要](https://hdl.handle.net/20.500.11850/692916) · [Edmond 发布元数据](https://edmond.mpg.de/api/datasets/:persistentId/?persistentId=doi%3A10.17617%2F3.HY4EZM)

## 文件和复跑

- `adjudications.psv` 保存原 DREQ、观察和评价单位、纳排范围、用途、证据和未证条件。
- `evidence_receipts.json` 保存六份实际采用的公开响应、七个原证锚点及两份确切公开发布身份。响应哈希仅用于校验元数据和公开文字。
- `retrieval_notes.json` 保存 11 次未采用请求的实况。`verify.py` 和 `verification.json` 保存离线版本、证据引用、排重及限定状态检查。
- `scope_reconciliation.json` 保存本批前后对账。候选范围补证由 249/449 增至 250/449，余 199 项。

从仓库根目录运行。若保留本次公开文献和元数据的临时缓存，可用 `--source-cache` 检查响应字节。

```sh
python -B 01_research/phase_05/specialist_batch60/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 60
```
