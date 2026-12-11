# Phase 05 第98批专业证据复核

固定基线为 `fc99630987634cde8421dadf2c292d9a768bb81d`。两项均找到新原证，仍缺原定义要求的具体对应关系。累计范围补证 308/449，余 141。正式数据类型准入为零，G2 开放。

- **DREQ-0078**　1969 年原作者摘要记载在同一自然湖季节研究中观测水体溶解相并直接确认悬浮方解石。已证范围从第96批的编目并列推进至同一研究的天然直接观察。单一观察事件中同时间、同层位的前体与产物对应仍未核实；另一个湖的收支估计不能填补此缺口。 [出版者提交的摘要](https://api.crossref.org/works/10.4319/lo.1969.14.6.0830) · [收支估计原著](https://doi.org/10.1127/archiv-hydrobiol/73/1974/14)
- **DREQ-0690**　FAO 与 IIASA 的 GAEZ v4 产品支持农业潜力与产量差评估。出版物将实际产量、潜在产量和差值分别记录，指南允许分别选择图层。尚缺各轨独立的第二个一级科学层，以及保留关联键分拆后有科学用途损失的实证。指南目录出版年为 2021，推荐引用年为 2020，两字段照录。 [模型文档](https://openknowledge.fao.org/handle/20.500.14283/cb4744en) · [门户指南](https://openknowledge.fao.org/handle/20.500.14283/cb5167en) · [官方门户](https://gaez.fao.org/pages/gaezv4)

`adjudications.psv` 保存原始 DREQ ID、科学证据对应和观测限制。 `evidence_receipts.json` 保存响应版本、锚点和哈希。 `retrieval_notes.json` 保存取证失败或证据不足的渠道。 `verification.json` 和 `scope_reconciliation.json` 保存离线复验及跨批排重结果。工程未获取数据载荷。

从仓库根目录执行以下命令。具备本次缓存时可向第一个命令追加 `--source-cache /tmp/ai4s-b98` 核验响应字节。动态网页再次获取的哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch98/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 98
```
