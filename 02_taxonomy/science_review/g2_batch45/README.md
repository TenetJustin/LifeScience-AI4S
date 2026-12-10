# G2 独立科学复核 · S07 科研评测与证据交付

固定基线 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`。沿用 S07 首审，继续以评测对象和主要交付确定范围。LAB-Bench 保留第 218 条科研推理候选，GeoLifeCLEF 的预测竞赛保留第 216 条模型评测候选。工具调用与真实运行是另需证据的对象。 [S07 原裁决](../../m1/conflict_review.json) · [首审](../g2_batch1/adjudications.json)

## 可定位的外部实证

| 出版或发布对象 | 核实的身份 | 对 S07 的支持 |
| --- | --- | --- |
| PaperBench，作者 arXiv v1，2025 年 4 月 2 日 | 作者论文和发布页说明评测对象是科研成果复现，并把任务与判分条件组织为独立评测 | 可用于核对科研工作任务的语义。论文版本不能据此转成独立评测包版本，也不能核实某次实际运行。 [作者发布](https://openai.com/index/paperbench/) · [固定 v1](https://arxiv.org/abs/2504.01848v1) |
| PhysBench，作者 arXiv v2，2025 年 1 月 29 日 | 主要测试一般物理世界理解与推理 | 作为外域物理能力对照。公开物理题材未提供生命科研任务或特定科研工作交付的证据。 [固定 v2](https://arxiv.org/abs/2501.16411v2) |
| NASA ADS 服务与历史说明文献 | 官方帮助说明可搜文献。固定作者论文描述其书目信息服务 | 保留证据索引身份。历史论文有固定版本，当前目录快照未核，索引功能不能代替原文、数据交付或评分。 [官方服务说明](https://ui.adsabs.harvard.edu/help/) · [固定作者文献](https://arxiv.org/abs/astro-ph/0002104v1) |
| ESA Gaia DR3，2022 年 6 月 13 日 | ESA 原发布页有明确的科学数据发行名、时间和档案入口 | 作为独立科学数据交付的对照。实际文件及数据内容未核。 [ESA 原发行](https://www.cosmos.esa.int/web/gaia/dr3) |
| Gaia DR3 说明论文，2023 年 6 月 16 日在线出版 | 正式出版 DOI 与数据发行分别具名 | 论文可作科学交付的来源证据，其发行身份单列。 [期刊注册](https://api.crossref.org/works/10.1051/0004-6361/202243940) |

本批四类外部角色均未分配 LifeScience-AI4S 正式路径。第 218 条建议补清生命科研工作任务、评测包版本与评分口径、证据来源、实际运行各自须核的条件。保留不依赖工具调用的科研文献理解和推理任务候选。第 216 条原值和两轨候选关系继续沿用。

## 未决和复跑

仍缺同一正式生命科学发行中可分别定位的科研文献评测与原始科学数据组件，也缺把评分条目与实际运行对应的独立记录。PaperBench 和 PhysBench 的预印本版本可复核，题目或任务包的确切版本没有由元数据证明。此次没有访问任何评分规则、运行日志、评测样本、源码或科学数据。

实际重放 5 个外部出版或发行、2 个首审案例及 10 个合成边界。保存 7 份成功响应。ADS 历史论文的 Crossref 查取实际返回 429，改用明确的作者固定版并保留访问回执。第 218 条只存候选条件一项。G2 保持开放。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 公开出处、访问状态、时间和 SHA-256 |
| `review.json` | 逐项身份、实证判定、首审对照与未决问题 |
| `proposed_edits.json` | 第 218 条的局部候选前后值 |
| `verify.py` | 固定提交和本批证据的离线复跑 |
| `verification.json` | 实际验证结果 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch45/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch45/verification.json
```

本次同时使用 `--response-dir` 核对七份来源响应的字节与 SHA-256。
