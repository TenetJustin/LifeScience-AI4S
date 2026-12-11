# Phase 05 第 70 批 · 果实测量、畜牧档案与海洋光学表型

固定基线 `694aa11a86a319f550584f50fcf20ff43b0c8589`。与第 2–69 批排重后复核三个候选范围。既有正式发布可继续用于不同观察单位或关系；本批在同一来源重复使用时保留历史原证及哈希，未重新计入此前范围。正式准入为零，G2 保持开放。

- **DREQ-0397** 加拿大食品检验局 Rosinette 登记（12-7624，证书 4863）记录果高、果径实测，单位为厘米，按申请品种及对照品种汇总。先前第 68 批核的是该登记中的母本关系，本轮证据为同一材料身份与实测尺寸表的配对。未核逐果记录，也未由种源关系推断性状改良。当前重发同址请求返回 503，采用原留存字节并重新核哈希。 [官方原档](https://active.inspection.gc.ca/english/plaveg/pbrpov/cropreport/app/app00008824e.shtml)
- **DREQ-0423** 葡萄牙 Mertolenga 畜牧档案原著明确同一登记动物标识、父母身份字段及未确认的父本状态。独立 Azawak 公开发布同时列历史谱系和模型估计或模拟结果，证据角色分别记录。本轮只补历史登记的亲本关系范围，未合并两群资料，也未取得个体、模型或原始研究文件。 [畜牧档案研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC7692864/) · [独立正式历史归档](https://zenodo.org/api/records/24610430)
- **DREQ-0595** SeaFlow v1.0 作者变量表明确自然海水观测窗、普通海洋光合光学类群 `synecho` 与 `pe_med`（无量纲相对色素荧光中位数）。与第 66 批的微型真核类群 `picoeuk`、`chl_med` 使用同一设施档案而有不同类群和读数。只补该群体窗口级信号，具体物种、绝对色素、个体原始读数和作用机制未核验。 [原著变量表](https://pmc.ncbi.nlm.nih.gov/articles/PMC6874581/) · [SeaFlow v1.0 元数据](https://zenodo.org/api/records/2678022)

## 文件与复跑

- `adjudications.psv` 保存原需求编号、观察及评价单位、符合范围、限制与用途。
- `evidence_receipts.json` 保存五份采用的公开原证及十一个锚点。其中三份复用第 66、68 批有原始字节的记录，并保留实际原获取时点。
- `retrieval_notes.json` 保存本轮六次未采用响应，包括官方登记 503、书目定位和未能满足自然观察边界的结果。
- `verify.py`、`verification.json`、`scope_reconciliation.json` 保存旧回执一致性、证据范围、跨批去重与候选计数复验。候选补证由 265/449 增至 268/449，余 181 项。

在仓库根目录复跑。保存有本批授权的公开响应缓存时，可用 `--source-cache` 另核对应字节。

```sh
python -B 01_research/phase_05/specialist_batch70/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 70
```
