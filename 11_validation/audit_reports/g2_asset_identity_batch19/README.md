# 第 225 条映射的发行与访问证据

基线提交为 `c54f261f260ddde1aff59cca0d66c5067929f810`。本批核验 S2ORC 和 BioASQ 13b 的发行身份、物理分发边界及许可声明，为第 225 条 A00.01.02 ↔ E00.01.02 映射补证。第 225 条原有部分重叠判断保持开放。 [原判定](../../../02_taxonomy/science_review/g2_batch18/README.md)

## S2ORC

历史发行在维护方固定提交的 README 中标识为 `20200705v1`，发行日为 2020-07-05，内容覆盖截至 2020-04-14。发行含 `metadata` 与 `pdf_parses` 两个分发组件。维护方明确标注 CC BY-NC 2.0，并说明当时通过申请提供下载链接。当前 README 说明历史分发已停止支持，原下载文件已不可用。论文 DOI `10.18653/v1/2020.acl-main.447` 标识论文，发行标识来自维护方文档。 [历史发行说明](https://raw.githubusercontent.com/allenai/s2orc/0eed5ed9764463edc2112c9ea84fbac293d9527f/README.md) · [当前维护说明](https://github.com/allenai/s2orc#news-and-releases) · [论文](https://aclanthology.org/2020.acl-main.447/)

本次请求的 Semantic Scholar 公共发行清单与固定清单共同确认 `2026-12-01/s2orc`。该条目是重新实现的开放获取文献全文解析数据库，发行说明标注 ODC-BY 1.0，记录可包含各来源的 `oaInfo`。登记声明适用于该发行，原文许可需按来源核验。公开清单未提供内容覆盖截止日。精确分片清单地址的匿名 HEAD 返回 401，本批没有取得可核验的文件列表、摘要或分片 URL。历史日期套用当前 API 的路径也返回 401，只能据此确认匿名请求遭拒。 [固定公共发行清单](https://api.semanticscholar.org/datasets/v1/release/2026-12-01) · [当前发行说明](https://github.com/allenai/s2orc#news-and-releases)

## BioASQ 13b

组织者公开目录的精确发行行将 2025 `Training 13b` 标为 5,389 个问题，并列出同届 `13b golden enriched`。训练和 golden 的精确分发路由在匿名 HEAD 中均返回 302 至组织者的登录页。目录对 BioASQ 数据声明 CC BY 2.5，另指明 NLM 来源遵循 NLM 协议。本批查验了 NLM 公共条款，训练及 golden 归档内部的许可文本、DOI、内部修订号、文件字节数和摘要仍待证。可确认的科学对象为带问题和证据标注的问答评测资产。 [组织者数据目录](https://participants-area.bioasq.org/datasets/) · [NLM 条款](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html)

两项新证均未定位满足映射条件的独立生命科学文献交付件。仍需同一交付资产在 A/E 各覆盖至少两个一级研究领域，并提供共享科学目的和拆分损失的原始证据。第 225 条保留原状态，G2 保持开放。 [映射判据](../../../02_taxonomy/science_review/g2_batch18/README.md)

## 复跑

- `review.json` 保存发行、许可和访问边界及映射结论。
- `source_receipts.json` 保存 11 次实际固定端点请求的响应状态、可复查摘录及元数据正文哈希。7 次请求返回 200，两次返回 401，两次返回 302。本批未访问账号，未获取数据载荷。
- `python -B 11_validation/audit_reports/g2_asset_identity_batch19/verify.py` 离线核对快照与结论，可与 `verification.json` 比对。实际 6 项检查通过。
- `python -B 11_validation/audit_reports/g2_asset_identity_batch19/collect.py` 可复查相同固定元数据端点。`latest` 为动态别名，重放时可能指向较新的日期，固定发行和历史提交提供可重复比较的锚点。
