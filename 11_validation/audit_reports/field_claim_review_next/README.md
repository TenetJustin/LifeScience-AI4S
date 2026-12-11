# 14.14 字段证据对结论的支持范围

从既有原证中选择 7 条真实题录和科学角色主张，对照固定发行、具体组件、原始出处和观察范围。3 条在限定范围内有据，1 条是超出瓦片范围的推断，2 条仍待核，1 条有相互不一致的来源声明。14.14 保持部分完成，正式全库科学复核另验。 [逐项结论](cases.json)

- **WorldCover。** N00E006 的 Map 响应头支持当时的匿名分发入口。质量层在这个具体地址返回 404；S51W066 的成功响应仅能支持 S51 的分发情况。其他渠道的 N00 质量层仍待核。 [分发原证](../dataset_identity_review_next/source_receipts.json)
- **NEON 与 AnimalTraits。** 同一 NEON 精确发行的两处许可声明分别保留，并核对适用对象和用途。AnimalTraits 论文确切引用 v1.0.7，较早档案的许可仍待独立证据。 [标识复核](../dataset_identity_review_next/review.json)
- **BBS 及 NEON 野外调查。** BBS 原调查与派生趋势各有正式发布身份。NEON 题录及原出版说明能界定调查角色；字段实际出现、未检出和样本覆盖仍需数据内容核验。 [自然观测证据](../../../02_taxonomy/science_review/g2_batch23/review.json)

样本针对曾发现的跨版本、跨瓦片或角色混用问题。运行 `python -B 11_validation/audit_reports/field_claim_review_next/verify.py` 可逐项回放固定原证摘要、字段位置及值。科学上的支持范围和剩余条件由逐项审查给出。参照分母和正式类型状态未变。 [复跑结果](verification.json)
