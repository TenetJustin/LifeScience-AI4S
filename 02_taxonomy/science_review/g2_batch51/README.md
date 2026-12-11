# G2 独立科学复核 · 植物器官形态与整株物候

固定基线 `a2e57102682b81c0a940c65307bc0b5bb85c890a`。本批对开放二级 A03.03 和 E01.06 各提出一条有限排除条件。两项新证据说明，标本的记录单位和研究结论的单位可以不同。同一植株的不同器官、在不同期段收集到的标本，以及同一器官的纵向观察须分别登记。 [二级待审清单](../../../11_validation/audit_reports/phase03_level_two_acceptance_next/README.md)

## 新出版实证

| 出版对象 | 明确的结果和资料单位 | 候选意义 |
| --- | --- | --- |
| 《Intraspecific variation in leaf morphology of three widespread woody species along climatic gradients》，2024 年 9 月 22 日在线发表 | 作者用标本资料研究木本植物叶形，比较性状的个体内与个体间差异 | 直接的器官形态结果可以作为独立科学交付。相同植株的多个叶样仍是多个器官，现有记录未核出同叶跨阶段追踪。形态和气候关系的独立数据组件也待核。 [正式 DOI 及作者摘要](https://api.crossref.org/works/10.1093/jpe/rtae091) |
| 《Herbarium records are reliable sources of phenological change driven by climate and provide novel insights into species' phenological cueing mechanisms》，2015 年 10 月 8 日在线发表 | 作者以现场观察及标本资料估计并比较开花时间 | 以标本花部信息为来源的开花时间比较，可供整株或种群层的物候研究。证据身份保留为标本推断及现场来源。研究层面的比较没有证实同一植株的重复记录，也不提供孤立器官的发育时序。 [正式 DOI 及作者摘要](https://api.crossref.org/works/10.3732/ajb.1500237) |

既有 HF003 v37 的整株物候和器官发育题录继续作为邻接证据。整胚图谱里的器官注释仍保留在原图谱，独立组件需另核其发行。第 39 条、第 41 条和第 52 条的既有范围和方向维持原记录。 [整胚与器官复核](../g2_batch13/README.md) · [整株物候与器官题录](../g2_batch14/README.md)

## 限定的候选范围

A03.03 的有限候选区分发育阶段对照和具有独立身份关联的真实器官纵向过程。E01.06 的局部组织或器官形态可按具体结构结果复核，植物标本用来估计物候时保留该估计目的。归属须核主要科学问题、资料单位和可独立定位的发布。当前缺少可确认同一自然器官连续变化的独立发行版本，也缺少足以判定两轨全部二级范围的资料。保留 A05.01.02 与 E01.07.03.02 的物候候选。

## 执行与验证

实际复跑 2 项新正式出版、3 项既有对照和 8 项合成边界。两篇原出版入口均返回 403，使用正常公开的同 DOI 题录和作者原摘要取证。保留两份成功元数据的原文定位、字节和 SHA-256。没有下载标本或图像数据，也未提取任何地点、个体或操作信息。只提出两个二级排除字段的候选前后值，正式树和 G2 保持开放。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 实际取证、出版状态和原 DOI 合法替代 |
| `review.json` | 新案例、固定节点、既有路径、合成边界和待证项 |
| `proposed_edits.json` | 两项有限排除范围及前值 |
| `verify.py` | 固定 Git 快照及本批证据复跑 |
| `verification.json` | 实际核验输出 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch51/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch51/verification.json
```

本次也使用 `--response-dir` 核验两份发布元数据响应的字节与 SHA-256。
