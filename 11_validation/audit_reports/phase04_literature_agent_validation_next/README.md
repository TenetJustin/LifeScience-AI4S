# Phase 04.09 文献检索与论文内问答的验证边界

固定基线 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`。本轮补核 LitSearch 和 QASPER 两套出版案例，只读正式或作者公开摘要及 DOI 题录。逐项保留文献证据、任务定义、作者公开指标、任务分布、第三方复验状态及适用范围。建议 04.09 部分完成。 [结构化证据](evidence.json)

| 已确认出版 | 任务和证据单位 | 作者评分及适用边界 |
| --- | --- | --- |
| **LitSearch，EMNLP 2024。** 出版 DOI `10.18653/v1/2024.emnlp-main.840`。另核作者 arXiv v2，保留独立记录。 | 597 个近期 ML 和 NLP 文献查找问题。问题部分从已有行内引用生成，部分由论文作者手写，专家审读或编辑。输出是相关文献排序，记录按问题和候选论文分别计数。 | BM25 与先进稠密检索器的 absolute Recall@5 差异由作者表述为 24.8%。在作者评测中，商业工具也是由同一研究团队评测。公开摘要未证明完整引证证据覆盖或第三方复跑。 [出版摘要](https://aclanthology.org/2024.emnlp-main.840/) · [固定作者摘要](https://arxiv.org/abs/2407.18940v2) |
| **QASPER，NAACL 2021。** 出版 DOI `10.18653/v1/2021.naacl-main.365`。 | 1,585 篇 NLP 论文、5,049 个问题。出题组只读标题和摘要，另组依据指定论文全文回答和提供支持证据。答案和引证片段属于不同计量单位。 | 作者报告整篇论文问答中受评模型比人类低至少 27 个 F1 点。原始问答分母、证据定位的单项评分和第三方同版实测需另有证据。指定论文内的表现不能直接解释开放检索能力。 [出版摘要](https://aclanthology.org/2021.naacl-main.365/) |

后续独立研究需预先确定目标查询类型、领域分布、来源范围与时点、模型与比较基线、评分口径和失败分母。引证核审关联固定论文版本、具体片段、科学主张和适用范围。未知、未命中和证据不足分别留痕。两个案例均只支持所述的 ML／NLP 任务结论，未取得生命科学目标任务的独立确认样本。

第三方复验要求同任务、同来源、可比比较组和单列运行记录。作者测评第三方工具、人工标注分工以及公开分数各有据，第三方独立实跑仍未核。未调用真实科研 Agent、下载评测载荷或进行人工逐项科学复判。自动化实验设施不在本次研究范围。

## 复跑

五份正式公开摘要或 DOI 登记及两份辅助定位记录均 HTTP 200，七份实际响应与 SHA-256、二十处摘要或身份字段及三处历史定位通过。十六条合成用例覆盖检索分数的任务分布与分母、引用与主张的范围匹配、第三方复验来源、错版及目标领域泛化。公开响应快照存于临时缓存。 [复验回执](verification.json) · [文档复跑回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_literature_agent_validation_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```
