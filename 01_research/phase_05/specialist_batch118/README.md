# Phase 05 第118批专业证据复核

固定基线为 `0bc80a715e31709b5e26daa6e50b83fb62ab3d00`，按第117批待证队列复核。本批新增一项限定范围补证，累计 315/449 项，余 134 项。正式数据类型准入仍为零，G2 开放。

**DREQ-0130**　Cornell Lab 的 2017 年正式时间线将同一个编号对象与两项独立日期和日内时段绑定。前一日晚观察到外部破壳，次日早晨观察到完全出壳。两阶段由原文分别指出，补足第116批缺乏同对象、双观察窗的缺口。另核同项目另一年份及两个公开项目的独立阶段语义。保留原拆分处置，已证范围限自然条件下整个生物体的外部状态观察。阶段实际转变的精确时刻、连续全过程及谱系仍未核实。 [决定性原始时间线](https://www.allaboutbirds.org/cams/barred-owl-cam-timeline/) · [日期表述的独立对照](https://www.allaboutbirds.org/cams/great-horned-owl-cam-timeline/) · [首次完整可见的时间口径](https://www.allaboutbirds.org/cams/red-tailed-hawk-cam-timeline/)

`adjudications.psv` 保存原始 ID、观察单位、纳排和剩余缺口。 `evidence_receipts.json` 保存固定队列、观察者原文定位、页面修订时间和响应哈希。 `retrieval_notes.json` 为空，已用公开原文均正常获取。 `verification.json` 和 `scope_reconciliation.json` 保存批内验证和跨批结果。本批只读观察者公开的时间线文字，未打开影像、获取坐标或导出底层观察记录。

在仓库根目录执行以下命令。有本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b118` 可核响应字节和文本锚点。动态网页再次读取的哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch118/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 118
```
