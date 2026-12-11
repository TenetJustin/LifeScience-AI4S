# Phase 05 补证引用链与剩余审查队列

固定输入 `26f466fca40191530dc3278aa56ec75e5f17c841`。此前的跨批程序可凭裁决状态统计限定补证。本轮用合成输入实际复现了源锚点缺失、响应失败等情况下的误计入，并在常用入口加入引用校验。符合限定补证的行须引用本批可定位的原证回执并能回查来源标识、实际成功状态、非空响应、SHA-256 和原始 URL。待证记录可如实登记失败或尚无正面来源。已有第 99 批汇总逐字复跑一致。 [回执](verification.json) · [跨批校验入口](../../../09_scripts/phase05/verify_scope_batches.py)

队列由全部 698 个原始 DREQ 和专项记录复算。每行保存需求编号、专业域、实际状态及本需求的历次复核与证据指针。已复核待证与尚缺重点补证分别统计。有效证据引用链可以支持复查，定义、正面范围和正式科学准入仍须独立审查。 [当前队列](unresolved_queue.jsonl) · [原始注册表](../../../01_research/phase_05/specialist/registry.jsonl)

12 个固定合成情况比较原入口与修订版的实际退出码和计数，包含可计入、旧版误计入及待证保留。运行两项入口复验本轮数据。

```sh
set -o pipefail
review=11_validation/audit_reports/g2_scope_receipt_integrity_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
python -B "$review/verify.py" --queue | cmp - "$review/unresolved_queue.jsonl"
```
