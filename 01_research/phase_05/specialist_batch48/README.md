# Phase 05 第 48 批 · 农业田块与天然微体化石观察

固定记录基线 `8e37f8ee93440ccdec97706537a35ecc721b1c5b`。两条原 DREQ 获得限定范围补证，历史裁决与正式分类原样保留。仅审公开原文、记录属性和固定发布元数据。正式准入为零，G2 保持开放。

- **DREQ-0409** 对第 16、46 批待证重新取证。PLOS ONE 的商业菜豆田研究把普通剩余杂草密度、覆盖及已报告田级产量用于同一调查季的田块级分析。原文区别实际响应、模型预测以及缺失后可进入分析的田块。期刊附档固定为 PLOS Figshare 30191052 v1，文件名、字节数及发布者 MD5 可回查。裁决限于原文支持的同田共观与附档身份。原始称量出处、每地块行键和准确收获窗尚未独立核验，相对于无杂草参照的作物损失归因为推断。法国油菜研究的出版摘要作为边界比较，未取得其付费全文及逐地块联结。 [美国原著](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332925) · [固定附档元数据](https://api.figshare.com/v2/articles/30191052/versions/1) · [法国出版摘要](https://doi.org/10.1051/agro:2008026)
- **DREQ-0606** 保留原 A12 与候选类型。PeerJ 原著明确天然沉积物来源、校准图像尺度用于直接量取微体化石壳体大小，以及专家原始参考标签。后续标签校订与模型识别结果需保持独立血缘，不能直接当作盲测真值。论文所引 Zenodo 归档固定为 Version 02。范围限于天然有孔虫微体化石及已报告的定标角色，无逐图定标或标签数据级复核。独立侏罗纪模式标本论文用于区分类群描述尺寸与实际图像尺度。 [PeerJ 原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC13312969/) · [固定归档](https://zenodo.org/api/records/18310748) · [侏罗纪分类原著](https://doi.org/10.1186/s13358-020-00214-8)

## 产出与复跑

- `adjudications.psv` 保存原需求编号、观察和评价单位、科学上下文、收录和排除条件、AI 应用及证据局限。
- `evidence_receipts.json` 保存七份已读公开响应的 URL、版本、获取时间和响应 SHA-256，以及九个锚点、两份固定发布身份。响应哈希和发布者所列原件哈希独立保存。本批未下载科学载荷。
- `retrieval_notes.json` 保存 36 次未采用查询和备选访问的实际结果，包含出版方拦截、限流、超时、只获取书目及与自然观察要求不符的来源。
- `verify.py` 与 `verification.json` 保存离线逐表检查和确定性回执，可另以 `--source-cache` 核取证缓存字节。`scope_reconciliation.json` 保存第 47 批前置与第 48 批累计对账。候选范围补证从 233/449 变为 235/449，余 214 项。

从仓库根目录执行。

```sh
python -B 01_research/phase_05/specialist_batch48/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 48
```
