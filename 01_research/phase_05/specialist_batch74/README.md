# Phase 05 第 74 批自然霜冻表型与非生物参考模拟系统复核

研究基线为 `a691ee78eeceeec18eac2111050a41e596e02d50`，保留两个原始 DREQ ID。两项分别补齐一段可验证的专业范围。本批对照第 2–73 批，累计 275/449 项取得限定范围证据，174 项仍需补证。正式数据类型准入 0，G2 仍开放。

- `DREQ-0410`。正式论文报告九个甜樱桃品种在两个果园经历两次自然霜冻后损伤的资料。一次观察对应有品种、果园与小区来源的生殖器官，正文第 3、4 表分别发表花芽与花／幼果损伤百分比。品种在同果园、同事件下相互参照，未核未暴露的正式对照。作者说明原始记录未公开，一季两地的证据仅用于自然非生物损伤表型的限定范围。初查的论文将裂果结果称为 Christensen 指数，未建立到等粒度自然事件的证据联系，未与冻伤合并入证。[原著及资料可得性声明](https://doi.org/10.3390/agronomy16161604) · [出版社版本记录](https://www.mdpi.com/2073-4395/16/16/1604/notes)
- `DREQ-0530`。NIST 将 Lennard–Jones 流体列为参考模拟比较系统。液汽共存子项证明饱和压力、共存相密度等可作为对照量，并分别标记模拟结果和模拟资料拟合结果。项目 DOI 登记显示 `1.0.0`，对应另一 DOI 的 NIST 固定档案显示 `1.0.1` 且注明为元数据更新，项目页还独立报告内容更新时间。保留这三个事实及各自来源。双 DOI 等价和组件编号版次均未证。范围记录只包含非生物参考对象和数据角色。[NIST 项目](https://www.nist.gov/programs-projects/nist-standard-reference-simulation-website) · [非生物参考系统](https://www.nist.gov/mml/csd/chemical-informatics-group/lennard-jones-fluid-properties) · [NIST 固定档案](https://data.nist.gov/od/id/ark:/88434/mds002gn2f/pdr:v/1.0.1)

`adjudications.psv` 保存裁定、观测与评测单元及纳排规则。`evidence_receipts.json` 保存来源、版本、HTTP 结果、读取时间、响应哈希及原文定位。`retrieval_notes.json` 保存超时、限流、被排除旁证及替代途径。`scope_reconciliation.json` 保存固定前后批次的全量排重复算。`verification.json` 保存本批程序重放结果。未归档科学载荷，未重算任何原研究结果。

在仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch74/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 74
```

验收当天还对取得的 8 份公开文档响应复核了 SHA-256 和字节数，并复查论文与官方档案的关键字段。若持有同批响应，命名为 `<source_id>.fetch` 后可加 `--source-cache` 一并复验。在线网页未来更新时应另存响应的获取日期和版本。
