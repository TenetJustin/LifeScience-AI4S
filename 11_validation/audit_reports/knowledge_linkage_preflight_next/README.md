# 14.19 科学知识关联可用性预检

固定 Git 基线 `96996f798fe87b2084173d50d47d2631647c6aa2`。用既有公开资料核对有向关系的端点、固定发行、出处和适用范围，并在本地运行合成目录模块。建议 14.19 部分完成，G3 和 G4 保持开放。[场景清单](queries.json) · [执行回执](verification.json) · [P14-KG 原验收设计](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md)

## 真实题录与公开文档复核

实际核到 7 条正式发布登记中的有向关系和 2 条独立文档声明。每条关系保留两端对象类别、关系方向、原回复记录 ID、确切 JSON Pointer 和历史回复 SHA-256。以下为可在固定证据范围内支持的陈述。

| 真实案例 | 支持的关联及适用边界 |
| --- | --- |
| PANGAEA 古花粉 | 计数和定年分别 `IsPartOf` 固定合集，合集对论文为 `IsSupplementTo`。从共同合集可回查出版背景。异类记录是否按同一样本配对、计数发行是否还对论文有其他独立关系，均需各自证据。这一最小关系索引不通过成员身份自动推导父记录的其他谓词。 [计数登记](https://api.datacite.org/dois/10.1594/pangaea.898389) · [合集登记](https://api.datacite.org/dois/10.1594/pangaea.898616) · [既有发行复核](../g2_asset_identity_batch26/README.md) |
| DoPI 和 BioTIME | DoPI 1.0 和 2.0 以各自发行 DOI 记录 `IsMetadataFor`，对象是同一文章。反查论文可定位两次独立发行，历史记录继续绑定 1.0。BioTIME 作者归档另有关于采样事件内按物种登记丰度估计的说明。编录的单元和共现材料未被转成实际物种互作、有效传粉或因果边。 [DoPI 1.0 登记](https://api.datacite.org/dois/10.5281/zenodo.15224385) · [BioTIME 固定发行](https://zenodo.org/records/15222193) · [既有发行复核](../g2_asset_identity_batch22/README.md) |
| Salish Sea | 作者的数据可用性声明指向精确的 Zenodo v1，DataCite 从该发行指向两份 DNR 来源文件的 `IsDerivedFrom`。此处保留来源分发定位。作者的温度输入说明指向 CoralTemp；OISST 输入关系没有证实。两个代码名称指向相同仓库 ID，代码许可、实际运行提交及其与论文行级结果的绑定仍缺证。 [作者数据可用性声明](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0336574) · [固定发行登记](https://api.datacite.org/dois/10.5281/zenodo.14537845) · [既有发行复核](../g2_asset_identity_batch23/README.md) |
| WorldCover | 对固定分片保留模型分类结果的角色。验证报告可以解释方法，但缺同瓦片独立参照的具体发行、访问和权利资料。图层不会因带有地表分类而登记为独立现场观测，参照也未获使用权核验。 [事实与推断抽查](../fact_inference_review_next/README.md) · [独立参照复核](../../asset_pilot_precheck_next/README.md) |

六个缺证或反例问题分别保留两项关系待证、两项用途或权限待证、一次拒绝角色替换及一次拒绝发行替换。本轮在本地读取已保存的证据回执。[逐项证据与结果](verification.json)

## 实际工程运行

- 在选择的公开题录边上运行 7 次精确查询。命中只回传登记方向及对应的发行 ID。反向查询、从合集推导直接出版关系、从共享年代或研究题目推导观测或输入关系均未产生新边。[执行回执](verification.json)
- 使用 Node 实际加载合成目录及查询模块。A、E、全部题录均保留 `DEMO-WETLAND-2024 → supersedes → DEMO-WETLAND-2023` 的两端发行。分开读取其合成派生边及另一独立题录的 `describes` 边。旧版号回查到 `/records/1/release` 的 `2023-demo.1`。合成负例中的缺失目标及证据指针均保留未解析状态，真实 DOI 在合成目录查询为空。节点主键和关系目标仍为夹具 ID。[目录原型](../../../10_prototype/dataset_catalog/README.md) · [本地模块用例](catalog_check.mjs)
- 7 份既有回执复跑逐字节一致，覆盖发行登记、事实和推断、科学实体关系，以及 M1 关系矛盾和运行绑定。该批次只核量有限且有据可查的边和合成测试。真实发布断言、授权变更、用户会话、网络请求和科学载荷获取均为 0。[实体与知识关系模型](../scientific_entity_relationship_next/README.md) · [M1 关系校验修订](../metadata_entity_relations_next/REVISION.md) · [本轮回执](verification.json)

正式 P14-KG 要求获准且冻结的真实关系索引、至少 30 个独立任务及证据和权限的独立审查。关系完成率、事实证据支持率和受限操作处置率仍待实测。本预检不登记真实知识库验收或权限批准。[原评价方案](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md)

## 复跑

从仓库根目录运行。需 Python 3、Node.js、既有 Phase 07-A 验证器依赖和固定提交对象。所有复跑均只读取本地 Git、已存回执及合成目录文件。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/knowledge_linkage_preflight_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

[离线脚本](verify.py) · [实际运行回执](verification.json)
