# Phase 05 第30批 · 食品品质观察与文献记录

固定基线为 `c54f261f260ddde1aff59cca0d66c5067929f810`。本批复核247项尚缺范围证据中的三条既有待证候选。按候选注册表实际领域，普通食品归 A14，文献评测元数据归 A10。排查中，A06 尚未取证的条目属于本批范围之外，A13 为药学。保留历史批次、DREQ 与原处置建议。

| 候选 | 新证据与验收结果 |
| --- | --- |
| **DREQ-0688 食品品质变化时序** | **取得限定范围证据。** 同次采收来源的普通苹果有采收基线和两个后续观察窗，公开原文表1分别报告分组理化属性。中间窗口是代表性子样，感官仅对应末窗。证明了分组质量观察的时间结构，单果轨迹、独立评分及正式保质判定仍未取得。 [Foods 原论文 §2.1.1、§2.4 及表1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10178324/) |
| **DREQ-0689 包装、实际储藏及品质配对** | **待证。** 同一项市场调查实拍并记录普通早餐谷物产品包装，可区分包装营养声明与派生评分。源未提供能与该包装身份对齐的同批真实储藏和质量测量。 [Nutrients 原论文 §2、§2.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11357527/) |
| **DREQ-0556 文献选择与反馈历史** | **待证。** 前瞻研究记录了实际人审，论文声明数据须向作者合理请求。另一个回顾模拟项目实有公开输出文件索引。索引无法确认一个历史人审运行中的选择、反馈和序号，仍缺事件级证据。 [前瞻性研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC11230876/) · [回顾性研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC12657655/) · [公开目录元数据](https://api.github.com/repos/isa-sp/SR_semi-automated_screening/contents/output/simulations_original_datasets) |

## 执行和复验

- [逐项表](adjudications.psv) 记录单位、抽样覆盖、上下文、纳排及剩余条件。[证据回执](evidence_receipts.json) 有 5 份实读来源、10 处定位、版次、UTC 获取时间、实际 URL、响应字节数和 SHA-256。
- [访问日志](retrieval_notes.json) 保存其余 25 次替代或未采信请求。检索有超时、403 及不切题结果。出版方与 PMC 上的苹果论文为同一作品，仅计一份原证。GitHub 仅读取作者声明目录的元数据。
- 独立复验运行 `python -B 01_research/phase_05/specialist_batch30/verify.py`，输出见 [verification.json](verification.json)。如保有原始响应，可按来源 ID 存为 `SOURCE_ID.fetch`，加 `--source-cache 原文件目录` 复验哈希。跨批运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 30`，[复算](scope_reconciliation.json) 显示累计 203 项补证，剩余 246 项。
- 本批采用已发表分组结果和归档资料元数据。未采实际资产载荷、包装或储藏操作参数，未执行任何文献筛查运行。正式准入零项，G2 待审。
