# Phase 05 第 90 批物理构象动态与食品时序证据复核

固定基线 `8a125893bb43afdc23e9fa00577d64372306365a`。与第 2–89 批排重后，本批新增两项限定证据，累计 301/449 项，余 148 项。正式类型准入 0，G2 开放。

- `DREQ-0074`。AIP 出版登记中的原作者摘要对同一非生物液态正丁烷模型报告 `trans`、`gauche` 的相对平衡构象分布差，以及以时间相关和弛豫估计的具名状态转移。本例给出相对占比和转移各自的证据角色。未核完整各态占比、底层轨迹或实验速率。第 82 批葡萄糖个案的原缺口继续保留。[出版登记及作者摘要](https://api.crossref.org/works/10.1063/1.457904)
- `DREQ-0681`。ASABE 原作者文档确认在真实装载的花生加工批中连续测量荚果与果仁的水分。另一山楂档案 Zenodo 1.0 发布由实际图像取得的色度特征，验证批有采集次序字段 `frame_index`。该档案未提供绝对时戳、验证批内同段键或完整实测含水系列，稿件的评审状态未证。两个实例分别编录。[ASABE 原始资料](https://doi.org/10.13031/aim.20141904846) · [Zenodo 编号版](https://doi.org/10.5281/zenodo.24704239) · [档案说明](https://zenodo.org/api/records/24704239/files/README.md/content)

`adjudications.psv` 保存观测单位、纳排及限制。`evidence_receipts.json` 保存原始来源、版本和哈希，`retrieval_notes.json` 保存受限与未采用的查询。`scope_reconciliation.json` 保存前后累计和排重复算，`verification.json` 保存工程核验回执。未获取科学载荷、精确地点、操作及模拟参数、原始影像或读数。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch90/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 90
```

验收额外运行 `--source-cache /tmp/ai4s-b90`，复验 8 份公开文档或元数据响应的 SHA-256、字节数和关键字段。可将与回执相符的历史公开文档命名为 `SOURCE_ID.fetch` 复验缓存。
