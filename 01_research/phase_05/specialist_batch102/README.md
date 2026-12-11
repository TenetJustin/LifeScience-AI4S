# Phase 05 第102批专业证据复核

固定基线为 `189c36aead0c1144cc37990d8d80852997cb765a`。两项此前均未进入专项复核，本批核到宏观观察和历史模型的原始研究。原定义涉及的分子或遗传证据继续待证。限定范围补证仍为 308/449 项，余 141 项。正式数据类型准入为零，G2 开放。

- **DREQ-0224**　发表原文明确区分可见花部形态、假设祖先节点的状态估计，以及按特征和节点分别报告的置信度。原始形态资料来源可按正式文章的附件说明定位。这些资料确认宏观形态的单位和证据层，分支演化速率仍未核实。 [原著及图4](https://www.nature.com/articles/ncomms16047#Fig4)
- **DREQ-0227**　《Paleobiology》原著以化石观察支持各地质时段相对种群密度的估计。早期前印本单独保留标识。另有期刊原著将直接化石花粉与模型给出的潜在森林分布分开记录。这些原件明确了历史观察、模型输出及其时间单位，遗传历史仍未核实。 [化石密度原著](https://doi.org/10.1017/pab.2022.17) · [前印本 v1](https://doi.org/10.22541/au.163254515.50135373/v1) · [古代分布原著](https://doi.org/10.5194/cp-16-2039-2020)

`adjudications.psv` 保存逐项观测单位、纳排、评价和待证条件。 `evidence_receipts.json` 记录固定待证队列、实际响应版本、字节与定位。 `retrieval_notes.json` 保存查证失败及实际替代途径。 `verification.json` 和 `scope_reconciliation.json` 保存独立复验和跨批排重。研究未获取数据附件或载荷。

从仓库根目录执行以下命令。本次缓存可用时，向第一条追加 `--source-cache /tmp/ai4s-b102` 可复验响应字节和原文字段。重新获取动态网页后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch102/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 102
```
