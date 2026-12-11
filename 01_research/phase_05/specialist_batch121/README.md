# Phase 05 第 121 批 · 欧洲环境健康图谱与独立报告

按基线 `f9b63038907b83980ac9e41fffe893c5195e274a` 复核 DREQ-0690。欧洲环境署 2023 年正式公告确认环境健康图谱以多张地图呈现环境和健康信息。公告提供发布证据，未确认这些地图在同一固定版本中形成了某项联合分析。[图谱正式发布](https://www.eea.europa.eu/en/newsroom/news/european-environment-and-health-atlas)

欧洲环境署两份 2024 年简报分别证实了成员机构的环境监测上报和基于环境、人口资料发布的健康负担估计。两份简报是不同出版物，2022 年监测与暴露窗口的重叠不足以证明它们作为联合产物属于上述图谱的同一版本。两轨的正式范围及按主题拆分后保留关联键的复现均未核验。DREQ-0690 继续待证。[环境监测简报](https://www.eea.europa.eu/en/analysis/publications/europes-air-quality-status-2024) · [健康负担简报](https://www.eea.europa.eu/en/analysis/publications/harm-to-human-health-from-air-pollution-2024)

`adjudications.psv` 保存原 ID、观测及评估单位、适用范围和未决条件。`evidence_receipts.json` 保存三个原始发布版本及六处定位。三个备用入口实际返回 404，替代原文已列在 `retrieval_notes.json`。未下载地图、统计数据或个人记录。

从仓库根目录复验：

```bash
python 01_research/phase_05/specialist_batch121/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 121
```

`verification.json` 保存批次一致性结果。本批新增重点范围补齐 0，正式准入 0，G2 开放。
