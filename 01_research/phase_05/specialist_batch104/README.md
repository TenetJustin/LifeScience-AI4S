# Phase 05 第104批专业证据复核

固定基线为 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef`。根据第103批待证队列复核两项，均获得可以对应原定义的新证据，关键条件仍待核实。限定范围补证维持 310/449 项，余 139 项。正式数据类型准入为零，G2 开放。

- **DREQ-0078**　正式论文表 II 明确记录同一次天然海冰考察事件的盐水化学和对应冰芯矿物。较第98批，实证从同研究和同季节推进到表内的采样事件相关性。相关盐水及冰芯仍是不同介质，总碱度作为环境量，未核实配对的特定前体。另一份原文的不同冰芯分组已核。 [出版页](https://doi.org/10.1017/S0954102012001150) · [机构存档](https://epic.awi.de/id/eprint/32838/) · [分组反例](https://doi.org/10.5194/tc-7-707-2013)
- **DREQ-0690**　Nature 原著图2和图3的文字明确报告单目标比较和联合生物多样性—渔业优先序。Dryad 版本5的正式文件目录可查对应联合输出和独立目标输出，较第100批新增实际联合科学结果。原著未报告保留关联键的主题分档对照，仍不能核实拆分会损失共同用途。R01 跨域辅助归属继续待证。 [单目标与共同收益对照](https://www.nature.com/articles/s41586-021-03371-z/figures/2) · [联合目标结果](https://www.nature.com/articles/s41586-021-03371-z/figures/3) · [固定版本文件目录](https://datadryad.org/api/v2/versions/120376/files)

`adjudications.psv` 保存原始 DREQ ID、观测单位、纳排和未决。 `evidence_receipts.json` 保存固定待证清单、原件定位和响应记录。 `retrieval_notes.json` 保存获取限制和可读替代。 `verification.json` 和 `scope_reconciliation.json` 保存复验与跨批排重。本批只读取文章文本、图注与文件目录，未获取单独的地图资产或数据载荷。

从仓库根目录运行以下命令。本次缓存可用时，向第一条追加 `--source-cache /tmp/ai4s-b104` 并使用 `pdftotext` 复验来源字节和文本锚点。动态出版页重新获取后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch104/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 104
```
