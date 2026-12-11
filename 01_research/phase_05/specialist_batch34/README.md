# Phase 05 第34批 · 自然水文误差与饮食队列

以 `800850c73f32204cad938a9bfcb590c94337f0f1` 为固定基线。两条既有待证候选获得新的公开原证，既往批次、原 DREQ 和类型处置建议均保留。

| 候选 | 新增范围证据 |
| --- | --- |
| **DREQ-0538，A10 跨尺度误差传播及验证** | 同一自然水文研究公布了降雨输入误差与出口流量模拟误差的成对分布，另外记录实测出口流量，并分别报告校准和验证结果。证据限于该研究的自然水文链条和验证范围。原始逐事件记录、未知误差分量及泛化性能未核。 [HESS 原论文 §2、§3.2、表3、图4](https://hess.copernicus.org/articles/17/1445/2013/hess-17-1445-2013.pdf) |
| **DREQ-0677，A14 普通饮食估计暴露与登记结局** | JPHC 原研究通过实际食品消费问卷及独立食品测量参考资料构建暴露估计，前瞻随访并关联医院及人群登记结局。实报消费、由模型估计的污染暴露和疾病登记分别保存。没有个体污染实测证据，公开研究范围不能扩为因果判断或安全阈值。 [Cancer Science 原论文 §2.2–2.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5834785/) |

DREQ-0556 已发布档案的对象和文件级出处仍可回查。具体历史运行的选择次序与逐条反馈对应未获新证，本批沿用待证。 [第32批记录](../specialist_batch32/README.md)

## 执行与复验

- [逐项表](adjudications.psv) 保存观察单位、评价单位、采样和跟踪范围、纳排与剩余限制。[证据回执](evidence_receipts.json) 有 2 份实读原论文、8 处定位、实际 URL、访问时间及响应 SHA-256。
- [访问日志](retrieval_notes.json) 保存 16 次替代或未采用的访问。OpenAlex 请求返回 429。部分出版方路径返回 403，另一个 PubMed 请求返回 203。采用确实读到的 HESS 正式 PDF 与 PMC 上的 JPHC 期刊正文。题录命中、同文 HTML 和不同研究未重复计作原证。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch34/verify.py`，可复跑 [独立验证结果](verification.json)。原始响应按 `SOURCE_ID.fetch` 存为本地文件后，可加 `--source-cache 原文件目录` 核对哈希。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 34` 复算 [跨批结果](scope_reconciliation.json)，累计补证 210 项，尚缺 239 项。
- 本批只保留公开原证的元数据、短句和范围判断。未获取科学资产载荷、个体病例、可操作暴露数值或水文模型配置。正式准入为零，G2 待审。
