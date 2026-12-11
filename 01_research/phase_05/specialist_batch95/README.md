# Phase 05 第 95 批 · 自然听觉观察与地理健康指数

按 `a2e57102682b81c0a940c65307bc0b5bb85c890a` 复核 DREQ-0160、DREQ-0690 两项已登记缺口。各有原始来源补充，两项仍待证，均保留原处置。

- **DREQ-0160 其他器官功能与负荷响应。** 原始队列研究记录了自选参加普通活动、受观察者的实际声负荷、基线以及随后听觉端点复测。较已有眼部配对和皮肤局部失水实例，新增独立的听觉功能端点。该证据支持按器官、端点和配对单位描述。双轨专科归属及剩余类通用定义仍待审查。[原始论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8062885/)
- **DREQ-0690 跨一级领域综合科学图谱。** CDC/ATSDR 的 2024 年 Heat and Health Index 在有编号的地理单元聚合热环境指标与源于急救观测的健康指标，并给出模块和合并排序。较第 92 批的两个实例，观察到真实第二领域来源与联合发布产品。技术文档明确急救源资料受共享限制，对公开百分位及受控的原始数据分别登记。保持关联键的拆分对照及 A/E 两轨归属未验证，仍无法认定为独立数据类型。[正式产品说明](https://www.atsdr.cdc.gov/place-health/php/hhi/index.html) · [2024 技术文档](https://www.atsdr.cdc.gov/place-health/media/pdfs/2024/07/HHI-2024-Release-Technical-Documentation-508.pdf)

`adjudications.psv` 保存逐项观测单位、纳排、统计与 AI 评价边界。三项实际来源的哈希、访问日期和九处原始定位保存在 `evidence_receipts.json`。`retrieval_notes.json` 保存两个返回 HTTP 404 的候选入口及实际发现的正式替代来源。没有获取个体和数据载荷。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch95/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 95
```

`verification.json` 保留实际运行摘要。累计总体口径由跨批脚本计算。本批新增重点范围补齐 0，正式准入 0，G2 开放。
