# Phase 07-A 元数据修订候选 0.2.0-m1

| 版本 | 含义 |
| --- | --- |
| `0.1.0` | Phase 07-A 原研究和 Schema。伴随的五类记录沿用此版本。 |
| `1.0.0` | 历史交付归档。保留归档溯源、内容和历史验证。 |
| `1.0.1-public` | 经 PR #1 保留在公开仓库的交付版。其数据集 Schema 版本为 `0.1.0`。 |
| `0.2.0-m1` | 本轮对数据集 Schema 的修订候选。 |

[历史修订记录](../history/revision_notes.md) · [版本键](metadata-version.json)

`classification` 以 A、E 为对象键，每轨至多一个正式主分类。值含 `registry_id`、`scheme_version` 和 `code`。读取 JSON 时拒绝重复键，Schema 拒绝数组形态及同轨多值。`validate.py` 再核对注册表发布状态、所属轨、版本和实际分类号。未正式分类的资产省略该字段。随仓库提交的正式注册表为空，对应 G2 尚未通过、Phase 06 正式编码未发布。

`classification_candidates`、`classification_history` 和 `classification_references` 分别存放候选路径、历史路径和参见关系。各路径保留自己的研究版本，换轨移植或版本与节点不匹配会被拒绝。修订版 Schema 接受已核对的历史正式发布引用，包括已退役版本。

先用 [节点迁移表](../../../02_taxonomy/m1/node_history.json) 确认证据支持的研究候选，再按各自性质写入这四个字段。旧数组同轨多值必须由编目复核，历史路径的多目标拆分必须按原资产证据裁决。历史发布资料原样留存。

从仓库根目录运行 `python -B 01_research/phase_07a/m1/test_classification.py`。验证业务实例使用 `python -B 01_research/phase_07a/m1/validate.py BUNDLE.json`，依赖 Python 3、`jsonschema` 及其 `referencing` 依赖。发布状态和分类号引用需要运行完整校验器。

## 候选数量审计

`validate.py --quantity-context` 支持有限研究范围的量纲、实际计数、精确转换与区间复核，默认调用行为沿用既有 Schema 和语义校验。待证状态及实际阻断分别返回。 [范围与复跑](../../../11_validation/audit_reports/quantity_repair_candidate_next/README.md)
