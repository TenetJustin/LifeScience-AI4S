# G2 独立科学复核 · E05.02 与 E05.03 的观测单位

固定基线 `ba93acc0241adab029fa39d63a191a3f1f374402`。本批为两个开放二级节点取得自然解剖层级和资料治理的原证。证据支持区分细胞、组织整体和资料间的包含关系。两条工程范围的正向科学证据仍待核，节点、映射和 G2 保持原候选状态。 [开放二级追踪](../level_two_open_boundary_third_pass_next/README.md)

## 结构复核

Phase 03 V1.0 将原 E05.03.01.01 放在 E05.03.01 下。M1 的历史记录保留旧路径，并将候选重挂为 E05.02.03。现树 E05.03 已移除该旧节点。当前第 197 条的 E 端是 E05.02.03，第 198 条为 E05.03.01.02，第 199 条为 E05.03.02。重挂可以从固定旧树、迁移索引和当前树复跑。实际资料是否具备对应的独立科学结果仍需核验。 [历史路径](../../m1/node_history.json)

E05.03.01 当前只有一个直接子节点 E05.03.01.02。父子语义是否需要继续细分，以及材料与界面范围的完整边界，仍缺独立原证。

## 边界证据

| 公开原证 | 可核判断 |
| --- | --- |
| OpenStax《Anatomy and Physiology》第二版，第 1.2 节 | 自然细胞、组织和器官有可区分的组织层级。资料中出现细胞这一层，须再核主要测量或解释单位是细胞还是组织。 [人体教材定义](https://openstax.org/books/anatomy-and-physiology-2e/pages/1-2-structural-organization-of-the-human-body) |
| OpenStax《Biology》第二版，第 30.1 节 | 自然植物中细胞、组织和器官也具有不同组织单位。沿用第 51 批标本叶形作为自然器官结果对照。整叶外形证据只支持该形态对象。 [植物教材定义](https://openstax.org/books/biology-2e/pages/30-1-the-plant-body) · [标本叶形复核](../g2_batch51/README.md) |
| DataCite Metadata Schema 4.6 的 RelatedIdentifier 与 RelationType | IsPartOf 和 HasPart 描述可标识资源之间的关系。相关资源与主要研究结果各自记录。生物学观察单位或独立发布中的测量结果需另证。 [正式属性](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/relatedidentifier/) · [规范附录](https://datacite-metadata-schema.readthedocs.io/en/4.6/appendices/appendix-1/relationType/) |

E05.02 本批只支持核查细胞层级结果是否可以单独定位及解释。若细胞只是组织资料的组成或标签，仍需检查实际交付。E05.03 则只取得区分组织整体和细胞内容项的证据。两者均无本批独立正向工程发行证据，也没有一级或二级范围的科学验收。

## 执行与复跑

共保存四份原证响应、一个既有安全对照、八个合成用例和一条历史重挂的结构回放。本批只读取自然层级定义与元数据规范，并从固定仓库读取候选代码及历史索引。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 四处官方原文的版次、章节、响应和哈希 |
| `review.json` | 节点级判定、迁移证据、待核范围和合成用例 |
| `verify.py` | 固定 Git 提交的离线验证 |
| `verification.json` | 实际验证回执 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch52/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch52/verification.json
```

验证时另用 `--response-dir` 核对保存的四份响应的原始字节和 SHA-256。未获取科学数据和实际应用材料，G2 保持开放。
