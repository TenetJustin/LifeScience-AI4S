# LifeScience-AI4S Phase 03 V1.0 — Codex Handoff

**来源：**依据 GPT 当前对话中 Phase 03 V1.0 报告重建，而非不可访问的原始程序输出的逐字导出。所有结构计数已实算吻合；科学语义及权威映射仍须独立复核。

## 最短接入路径

1. 阅读 `phase03_v1_report_reconstructed.md` 和 `validation.json`。
2. 将 `taxonomy_a_nodes.json` / `taxonomy_e_nodes.json` 作为当前研究基线导入项目（共642个节点，含两个根节点）。CSV 为同源平面表。
3. 将 `a_to_e_crosswalk.csv` / `e_to_a_crosswalk.csv` 导入 crosswalk；两份方向表表示同一组226条映射，不是452条独立关系。
4. 使用 `boundary_revisions.csv`、`stress_cases_29.csv` 和 `authority_reference_detail.csv` 进行独立复审。保留原表名称、后置边界修订及未核验事项。
5. 将 G1 双轨决策同步至项目记录；不要直接冻结本次研究编号或将预设映射作为科学认证。按实际验证结果更新，不强制节点数保持不变。

## 文件列表

- `taxonomy_a_nodes.csv` / `.json` — 310 节点，222 末端。
- `taxonomy_e_nodes.csv` / `.json` — 332 节点，221 末端。
- `a_to_e_crosswalk.csv` / `.json` — 226 条 A→E 末端关系。
- `e_to_a_crosswalk.csv` — 同一组映射的反向视图。
- `boundary_revisions.csv` — 10 项后置边界修订。
- `stress_cases_29.csv` — 29 组历史分类试判；有冲突和未确认资产版本的记录。
- `authority_reference_detail.csv` — 原报告重点学科参考代码。
- `validation.json` — 实际结构校验及限制。
- `phase03_v1_report_reconstructed.md` — 重建版完整目录和研究决策、规则、映射、压力测试及工程要求。
- `rebuild_phase03.py` — Python 3 标准库脚本，包含转录数据及展开逻辑。

## 重要限制

- 没有原来的226条内部映射文件，无法证明逐行、逐字与此前未保存的内部索引完全一致。本包依据可见报告确定性展开，统计与报告一致。
- 数据表中的补充/继承定义并非原报告逐节点权威定义；`definition_status`、`source`、`authority_mapping_status` 标明来源和复核要求。部分 E 节点的继承边界仍包含 A 编号，需进一步转换为 E 引用并进行专业检查。
- 只完成结构/计数/端点检查，未进行新增外部检索或权威标准全量核验；未验证每个节点科学互斥、学科全覆盖、原始数据授权或质量。
- 不将版本未确认的四腔心脏资源和 LAB-Bench 的历史试判视为已验收结果。
