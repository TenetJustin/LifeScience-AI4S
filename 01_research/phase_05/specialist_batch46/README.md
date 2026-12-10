# Phase 05 第 46 批 · 普通植物图像与非生物参考记录

固定工作基线 `528cf064b0522b27aa2b0218fec2d728a93b795c`。与 Phase 05 第 2–45 批排重后复核三条原 DREQ。两条获得限定范围补证，一条继续待证。分类树、原 DREQ 和第 16 批原裁决均原样保留，正式准入为零，G2 保持开放。

| 原需求 | 本批范围与直接证据 | 仍未证实 |
| --- | --- | --- |
| DREQ-0408 | DeepWeeds 作者原文描述野外实拍图像与人工专家图级标签，作者仓库固定提交列出确切标签文件 `labels/labels.csv`。普通杂草图级标签子范围获得补证。 | 害虫端、图内定位、每图比例尺、标签行与图像逐项配对、该提交与论文发版时归档等同。 |
| DREQ-0409 | 普通杂草群落实测来源与公开有小区实收的对照研究各自可查。小区产量实收、研究内比较所得损失和更大范围估算分层标记。 | 对照来源包含人为处理，群落来源未定位同地块同窗实收记录。缺少自然条件下在一个研究内可回查的两侧逐地块配对，维持待证。 |
| DREQ-0096 | PubChem 对应物质的明确登记标识可回查，原著报告海水光学酸碱指示用途及已测可见光吸收的物性类别。限定为来源、身份、测量类别三者的登记记录。 | 实物同批、靶标结合、生物活性、其他探针等价及技术方法。 |

- DREQ-0408 的原著与固定标签成员，可分别核对原始图像生产、专家类别赋予和标签文件身份。[DeepWeeds 作者原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC6375952/) · [作者仓库固定目录响应](https://api.github.com/repos/AlexOlsen/DeepWeeds/contents/labels?ref=da084f62bcd1a2b0afeb8b81f1a27be3186391a1)
- DREQ-0409 的群落实测与配对对照实收分属不同研究，跨研究拼接会破坏地点、时间及观察单位约束。[杂草群落实测原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC10070512/) · [出版方提交的配对样地研究作者摘要](https://api.crossref.org/works/10.4141/cjps60-060)
- DREQ-0096 的正式登记与原著分别支持身份和限域物性。只固定类别及其原文位置。[PubChem 登记](https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/73030/JSON?heading=CAS) · [海水光学指示物原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC3103190/)

## 文件与复跑

- `adjudications.psv` 保存原需求号、观察和评价单位、上下文、收录与排除、AI 应用、证据及下一步。
- `evidence_receipts.json` 保存七份实际读取的公开响应摘要和八个原证锚点。证据响应 SHA-256 和 GitHub 自报的远端标签文件 blob 标识分别保存。仓库目录 API 的 JSON 与标签文件本体是不同对象。
- `retrieval_notes.json` 保存十四次未采用查询或访问记录，包括 403、404、429、初始 PMCID 对应错误，以及只返回书目的入口。
- `verification.json` 保存固定输入、证据引用、跨批排重及限定状态检查。`scope_reconciliation.json` 保存本批前后口径对账，229/449 增至 231/449，剩 218 项。本批累计口径仅涉及候选范围证据。
- `verify.py` 可离线检查结构、前序待证历史、标签成员版本、证据引用和排重。使用 `--source-cache` 可另从本地缓存核对本次公开响应的原始字节及哈希。公开页面的包装层可能随时间更新，重新获取应登记新响应。

在仓库根目录执行。

```sh
python -B 01_research/phase_05/specialist_batch46/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 46
```
