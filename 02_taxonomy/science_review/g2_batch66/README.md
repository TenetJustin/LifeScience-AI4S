# INBO v1.7 的事件执行、共同调查框和计数

固定基线 `259425eca2ebca0a92549eccad01e071161d861f`。按 DREQ-0234 第 65 批的独立判断，继续查 INBO 蝶类监测 `10.15468/wwrgcd` v1.7 在 2025 年 10 月 8 日发布的确切文证。仅核版本元数据、目录和出版说明。 [第 65 批科学复判](../g2_batch65/README.md)

| 逐项核验 | 出版物实际给出的证据 |
| --- | --- |
| 发行和发生计数 | 冻结 EML 有带 `/v1.7` 的包标识。发行摘要列采样事件的 `eventID`，发生扩展列 `occurrenceID`、记录个体数和 present/absent 状态。可支持事件关联发生计数的出版范围。这个状态属于发生，不是事件执行状态或全部分类单元的总体状态。 [原始冻结 EML](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.7) |
| 已执行事件 | 事件标识能定位对应的发布实体，所查说明没有分列已执行、取消或未调查的事件值域。事件 ID 存在不足以证明调查已实施。 [固定发布页](https://ipt.inbo.be/resource?r=bms-occurrences&v=1.7) |
| 同一事件的共同调查框 | EML 的 51 种是全版文字覆盖，结构化分类覆盖止于目，目的段也说明监测强度不一。文证没有把整个名录或统一观察分母绑定至每个事件。 [冻结 EML](https://ipt.inbo.be/eml.do?r=bms-occurrences&v=1.7) |
| 缺报语义与字段字典 | GBIF 公开元数据列表只返回 EML。公开文档的包标识没有 `/v1.7` 后缀。两份实取 EML 均未列出属性字典，已查文证未解释无发生行、缺计数或空事件。通用 GBIF 术语不能替代版本专用规则。 [公开文档列表](https://api.gbif.org/v1/dataset/81b909c7-5612-4148-8e70-99fea2cdb572/metadata) · [登记 EML](https://api.gbif.org/v1/dataset/81b909c7-5612-4148-8e70-99fea2cdb572/document) |

该项目的 v1.7 公开发布标签接口返回 404，项目标签列表为空。GBIF 渲染页返回 403，官方 API 仍可定位版本。EML 所引早期监测报告仅用于确认引用身份，不充作 v1.7 字段手册。已查路径均未提供能同时验证已执行事件、共同调查范围与计数或缺报的发布词典，也没有足够证据断定其他材料不存在。 [来源与访问状态](source_receipts.json)

保留事件内发生计数的局部候选。第 90 条仍需能确认群落是主交付且有共同调查范围，正式准入保持原状态。七项官方回应、八个合成案例及冻结 EML 与前序哈希的核对通过复跑。未访问数据档案、地点或科学记录，G2 保持开放。 [逐项判断](review.json) · [验证结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch66/verify.py | cmp - 02_taxonomy/science_review/g2_batch66/verification.json
```
