# Phase 05 第 94 批公开登记版本与植物凭证核验

固定基线 `a2e57102682b81c0a940c65307bc0b5bb85c890a`。与第 2–93 批排重后，一项取得限定元数据证据，一项保持待证。累计 307/449 项，余 142 项。正式数据类型准入 0，G2 开放。

- `DREQ-0052`。UniProtKB 受限字段索引核实常规鸡卵白蛋白 `P01012` 的物种、审阅状态和条目版本。UniSave 官方历史表显示条目版本 210、211 的参考记录版号均为 2，数据库发行头另为 `2026_04`。本次仅核公开记录索引和版次，未请求或保存具体蛋白序列、位置、功能或研究载荷。[UniSave 元数据表](https://rest.uniprot.org/unisave/P01012?format=tsv)
- `DREQ-0212`。IPNI 将 `LINN 144.1` 指认为大车前（*Plantago major* L.）的命名选模式。Kew 和 GBIF 的接受名资料分别可回查。命名凭证和分类索引不能证明同标本另有分子鉴定依据与置信信息，保持待证。馆藏入口返回 503，其他入口返回挑战页面，均记录实际结果。[IPNI 选模式](https://www.ipni.org/n/321286-2) · [Kew 接受名](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:321286-2)

`adjudications.psv` 保存范围、观测单位和纳排。`evidence_receipts.json` 保存 8 份公开响应的版次、哈希、证据定位与白名单发行头。`retrieval_notes.json` 保存已失败和未采用的查询。`scope_reconciliation.json` 保存前后排重，`verification.json` 保存独立工程验证。未读取标本文件、实际分子结果或行级发生记录。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch94/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 94
```

验收另用 `--source-cache /tmp/ai4s-b94` 验证源响应历史哈希和关键字段。旧响应可按 `SOURCE_ID.fetch` 命名供复验。
