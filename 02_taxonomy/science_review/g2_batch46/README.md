# G2 独立科学复核 · 第 178 条农业管理与韧性

固定基线 `db01baf63706ad4f15d064243b1edd306586d7ed`。建议保留 A08.04.03 相对 E04.05.02 的 **较宽候选**。A 的「生产系统、精准农业与可持续性」可涵盖精准管理采用及生产风险评价。E 的「农业生产系统优化」先核管理对象、生产目标和实际结果。共同候选范围按已定位的直接交付确认。

## 实际证据

| 固定出版或发行 | 主要结果 | 候选判据 |
| --- | --- | --- |
| USDA ERS ERR-217，2016 年 10 月 18 日 | 报告以 2010 年美国玉米生产资料考察精准农业采用与农场盈利之间的关联 | 支持实际管理选择及生产系统经济结果交叉的有限范围。该关联不能证实策略的因果效果或普遍最优。 [USDA 官方发行卡](https://www.ers.usda.gov/publications/80325) |
| USDA ERS EIB-248，2023 年 2 月 22 日 | 报告根据农业资源管理调查描述精准农业技术的采用趋势 | A 侧管理现状候选。采用趋势与生产、环境或收益成效分别登记，E 的优化结果未证。 [USDA 官方发行卡](https://www.ers.usda.gov/publications/105893) |
| 气候波动与作物产量异常研究，2026 年 12 月 5 日 | 期刊原摘要报告对农业产量响应及脆弱性的分析 | 支持 A 侧生产风险或韧性相关评价。该研究交付气候响应，无已核的优化策略比较或实施结果。 [原文](https://www.nature.com/articles/s41467-026-79786-x) · [出版 DOI 登记](https://api.crossref.org/works/10.1038/s41467-026-79786-x) |
| 英国 2024 农业年鉴第 7 章，2025 年 7 月 10 日 | 交付常规作物生产、价值、供应或用途统计 | 各指标保留其生产统计用途。整章未因列出产量或农艺背景即进入第 178 条两轨子类。 [Defra 原发布](https://www.gov.uk/government/statistics/agriculture-in-the-united-kingdom-2024/chapter-7-crops) |
| Defra Farming Resilience Fund 发布页，2022 年 2 月 14 日首发 | 公开经营咨询计划说明 | 政策参见。计划名称和目标尚不能赋予产量、系统韧性或优化成效的数据身份。 [Defra 成功访问的官方页](https://www.gov.uk/government/publications/get-free-business-advice-for-your-farm) |

常规监测可以提供生产情景或模型输入。独立方法评分继续按方法对象审查。既有 ANZSRC 300207 可以参见农业系统分析与建模主题，实际资料仍需分别判定科学交付。 [方法反例](../g2_batch43/README.md) · [既有农业建模边界](../../../11_validation/audit_reports/traditional_emerging_scope_extension_next/README.md)

本批仅提出第 178 条条件字段的候选写法，保留原关系及相邻条目。E 轨非优化采用监测和生产风险结果的正式末端入口尚未确认，不能用 E 父级替代。具体数据文件的版本、研究推断的复现和实际优化记录均待核。G2 保持开放。

## 核验与复现

记录 6 份原发布方或注册响应和 1 项实际失效的 Defra 页面 404，并由同项目的正式指导页补证。复跑覆盖 5 个正式出版或发布组件和 9 个合成边界。原始统计附件、采集对象及地点记录均未下载。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 来源、固定版本、实际访问与恢复回执 |
| `review.json` | 实际科学结果、固定父子范围、合成对照 |
| `proposed_edits.json` | 第 178 条候选前后值及未决 E 路径 |
| `verify.py` | 固定 Git 基线与来源索引复跑 |
| `verification.json` | 实际结果 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch46/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch46/verification.json
```

正式核验另使用 `--response-dir` 验证六份来源响应的字节数与哈希。
