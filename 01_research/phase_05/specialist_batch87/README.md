# Phase 05 第 87 批天然复合物与结构验证元数据复核

基线为 `522949b5f52a1d10c98dbf1425697962caf42350`。北京时间 2026 年 12 月 11 日读取公开归档元数据和原始摘要。两项获得限定范围的重点补证，原编号和语义处置保留。正式准入 0，G2 开放。

| DREQ | 已证范围及限制 |
| --- | --- |
| DREQ-0070 | 核实人体天然血红蛋白 2HHB 的当前模型修订、候选四体组装、全局计量和作者及软件注释来源。独立原始摘要确认人体血红蛋白完整复合物的实测研究对象。两份证据的样本和观测条件保持独立，不能据此判断体内稳定性、布居或组装动力学。 [结构记录](https://data.rcsb.org/rest/v1/core/entry/2hhb) · [组装元数据](https://data.rcsb.org/rest/v1/core/assembly/2hhb/1) · [原始摘要 DOI](https://doi.org/10.1255/ejms.1340) |
| DREQ-0071 | 核实同号天然蛋清复合物 1AVD 的结构修订、组装注释、实验资料发布状态和独立验证接口的几何与数据质量角色。报告生成日期晚于档案所列修订；独立汇总没有单独版号。验证角色的证据不延伸到生物组装稳定性或评分重算。 [结构记录](https://data.rcsb.org/rest/v1/core/entry/1avd) · [独立验证元数据](https://www.ebi.ac.uk/pdbe/api/validation/summary_quality_scores/entry/1avd) |

`adjudications.psv` 保存科学单位、证据角色、纳排、用途及仍未证实的条件。`evidence_receipts.json` 保存取得元数据的 HTTP 回执、哈希、来源、版本及字段定位。`retrieval_notes.json` 保存候选政策路径返回 404，另以归档明示的信息核验。仅保存元数据和原始摘要的证据语义。未获取坐标、序列、完整验证报告、文件载荷、构建及操作条件或人群记录。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch87/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 87
```
