# Phase 05 · M1 候选需求迁移和专业研究

[原始 V0.2](../../phase_07a/upstream/phase05_v0.2/phase05_batch02/data_demand_registry_v0.2.csv) 固定于 PR #1 合并提交。逐行保留 698 个原始 DREQ 编号和原顺序，`upstream_record` 是 CSV 中从 1 开始的数据记录序号。原表、原阶段证据与处置文本仍在其版本目录。

| 文件 | 内容 |
| --- | --- |
| [候选注册表](demand_registry_m1.jsonl) | 每行一个 DREQ，含原 A/E 路径、版本化 M1 候选路径、观测单元、定义、收录及排除、AI 用途、证据范围和逐字段来源。 |
| [研究范围](domain_profiles.tsv) | 53 个领域边界和证据指引，覆盖临床、公共卫生、农业、工程、方法和基础专业领域。 |
| [观测形式](observation_forms.tsv) | 13 种以数据单元为基础的初稿规则。多个词同时命中时使用表中顺序，保留待逐行审查状态。 |
| [重点候选](candidate_review.tsv) | 31 个逐行编写的审查提案，明确观测单位、边界与证据支持范围。 |
| [语义处置](semantic_decisions.tsv) | 13 项拆分、共享内容、保留关联或区分的建议，保留两端 DREQ。 |
| [验证摘要](validation.json) | ID、路径、字段来源、领域和证据定位统计。 |

来自领域与观测形式规则的字段是术语消歧初稿。多数专业来源支持术语、元数据字段或科学语境。逐项外延、原始证据和准入仍需专业审查，尤其是由规则生成的定义及缺乏专项资料的候选。待资产复核的多路径状态继续保留，全部 DREQ 均处于候选阶段。

从仓库根目录运行 `python -B 09_scripts/m1/phase05.py`。先生成 [M1 分类树和迁移表](../../../02_taxonomy/m1/candidate_nodes.json)，并保留 [补充来源索引](../../../07_evidence/m1/source_observations.json)。合并时按 DREQ 关联版本，以研究字段来源及审查状态判断是否采纳。
