# Phase 05 第 52 批 · 化石形态推断与发育时钟

固定基线 `1810b2fb54ee49c1b11b1025b86486a59a20442c`。与第 2–51 批排重后复核两条原 DREQ。两条均保留原科学域和类型裁决，限定范围补证一条，另一条仍待证。仅取得公开正文和作者摘要，未获取科学载荷、图像、样本行、敏感位置或操作信息。正式准入为零，G2 保持开放。

- **DREQ-0125** 原出版正文图版图注可回查两件天然化石的局部暗线，正文将分隔后的形态格局解释为局部倍增。该证据只支持把有出处的局部分隔来源作为推断记录。图注中的实见结构和倍增解释各自登记，不能由两个标本拼接个体谱系。原著指明标本馆藏；未核图像、个体观测时间、母子细胞身份或最终命运。 [原出版正文及图注](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.2000735)
- **DREQ-0130** 两篇其他自然化石的作者摘要可核。它们用形态、相互关系及埋藏等证据解释跨标本发育次序，未证同一对象的实际采样时钟或可验证的母子细胞追踪。公开出版页面受限，仅使用同一 DOI 的两份独立作者摘要，保持待证。 [Caveasphaera 作者摘要](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=31786065&retmode=xml) · [Megaclonophycus 作者摘要](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI%3A10.1098%2Frsbl.2025.0592&format=json&resultType=core&pageSize=1)

## 文件与复跑

- `adjudications.psv` 保留原需求身份、观察及评价单位、收录和排除、用途与局限。
- `evidence_receipts.json` 保存三份实际使用的公开证据响应、五个锚点、获取日期和响应 SHA-256。注明完整原著与公开作者摘要的证据等级。
- `retrieval_notes.json` 保存 17 次未采用渠道的实况。包含正式出版入口 403、题录无结果或限流、备用检索超时等记录。
- `verification.json` 与 `scope_reconciliation.json` 保存复验结果。候选范围补证由 240/449 增为 241/449，余 208 项。

从仓库根目录执行。若保留本次原始响应副本，`--source-cache` 可额外核响应字节。

```sh
python -B 01_research/phase_05/specialist_batch52/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 52
```
