# 冲突与未解决事项

以下状态来自 Phase 07-A 已记录的证据和裁决。归档审查确认了证据定位及公开样例的实际字段。

| 事项 | 状态 | 归档时的证据范围及合并处理 |
| --- | --- | --- |
| OpenNeuro ds000001 1.0.0 资产许可 | 已证实存在表述冲突 | 同一标签的 dataset_description.json 写 CC0，README 写 PDDL v1.0。保留两份原响应。证据 ev-0059 排除该争议项进入正式样例，元数据 API 可读实测单独保留。 [描述来源入口](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/dataset_description.json) · [README 来源入口](https://raw.githubusercontent.com/OpenNeuroDatasets/ds000001/1.0.0/README) |
| HCA 发育阶段标签 | 上游提示冲突，本次无法复核 | 查询指定 dcp49 项目端点收到 404，证据 ev-0213。根据 BioStudies 独立发布实验的日龄 6.5–8.5；HCA 标签留待有权威项目材料时复核。 [HCA 查询入口](https://service.azul.data.humancellatlas.org/index/projects/1defdada-a365-44ad-9b29-443b06bd11d6?catalog=dcp49) · [BioStudies 来源入口](https://www.ebi.ac.uk/biostudies/api/v1/studies/E-MTAB-6967) |
| OpenNeuro 数据规模 | 缺失 | ev-0060。DataCite sizes 为空，未核查完整文件清单。 |
| OpenNeuro AI 用途 | 证据不足 | ev-0061。当前输入为 Phase 05 候选用途，缺少源验证。 |
| OpenNeuro 质量 | 待核验 | ev-0062。README 有 QA 更新说明，尚缺可复核的指标值。 |
| OpenNeuro 发育阶段 | 在本次样例范围内不适用 | ev-0063。该样例只描述任务 fMRI。 |
| 正式分类和类型目录 | 等待上游 | Phase 03 正式 A/E 版本及 Phase 05 定型结果尚未作为本阶段输入。 |
| 专业格式及权利审查 | 本阶段未核验 | 当前验证覆盖通用元数据、字段证据和关联。完整数据载荷、原生格式、训练等动作权利和平台持续访问按后续资源范围核验。 |

[机器可读清单](open_issues.json) · [字段证据索引](../evidence/field_evidence_index.json)
