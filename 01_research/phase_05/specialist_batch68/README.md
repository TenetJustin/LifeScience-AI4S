# Phase 05 第 68 批 · 果树自然变异来源与母本档案

固定基线 `ba6d353547d67dd23fc73e53667c8ff580265b0b`。与第 2–67 批排重后，两条原 DREQ 获得限定范围补证。两项共用加拿大食品检验局的登记来源体系，但使用不同的具体申请档案和关系类型。只核公开登记文字、申请与证书证据，未获取科学载荷、遗传资料、位置或操作信息。正式准入为零，G2 保持开放。

- **DREQ-0387** Galaxy 的官方登记明确其为 Tenroy 的自然变异来源，申请号 95-469、证书号 2652。另一个独立案 Red Jonaprince 的登记将 Jonagold 列作其变异来源，申请号 97-1137、证书号 5017。两条记录支持保存有方向、有出处的历史品种来源关系。Red Jonaprince 的具体变异机制未核，不把两条来源视作种子双亲或亲权测定。 [Galaxy 官方登记](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/app/app00000487e.shtml) · [Red Jonaprince 官方登记](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/app/app00001524e.shtml)
- **DREQ-0396** Rosinette（12-7624，证书 4863）在官方登记中明确开放授粉母本为 NJ75，Perpetua（13-7980，证书 5880）的开放授粉母本为 CVAC 45。二者父本均明示未知。本批只核档案里的母本关系，母本的跨库实物身份和遗传位点未核。Early Gold 页只支持历史登记及撤回状态，缺少来源描述，不能填作另一条母本。 [Rosinette 官方登记](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/app/app00008824e.shtml) · [Perpetua 官方登记](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/bl/app00009220e.shtml) · [Early Gold 状态档案](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/par/app00000488e.shtml)

## 文件与复跑

- `adjudications.psv` 逐项记录关系单位、评价单位、背景、纳排和上下文限制。
- `evidence_receipts.json` 保存五份实际读取的正式网页、八个证据锚点与四条档案关系。历史授予日期、网页修改日期、当前响应的获取时间与 SHA-256 分别保存。
- `retrieval_notes.json` 保存十四次未采用访问及范围筛查，包括期刊入口的 HTTP 403、只含行政状态的登记与不属于本批范围的对象。
- `verify.py`、`verification.json` 与 `scope_reconciliation.json` 保存证书与来源关系检查、跨批排重和补证对账。候选范围补证由 261/449 增至 263/449，余 186 项。

在仓库根目录执行。可通过 `--source-cache` 提供本次公开响应缓存用于重新核字节和哈希。

```sh
python -B 01_research/phase_05/specialist_batch68/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 68
```
