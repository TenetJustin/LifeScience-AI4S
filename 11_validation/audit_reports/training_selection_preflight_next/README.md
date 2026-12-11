# 14.18 AI 训练数据筛选先决验证

固定 Git 基线 `cfc24599b84f6bec5853e3972e0f240607a267dd`。核对五个公开题录场景，实际运行现有合成目录的检索模块，继承 Phase 11 的用途核验与 Phase 12 的划分检查。建议 14.18 部分完成，G3 和 G4 保持开放。[场景清单](scenarios.json) · [执行回执](verification.json) · [P14-AI 原验收设计](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md)

## 公开题录的筛选判断

| 请求及精确发行 | 筛选预检结果 |
| --- | --- |
| 将 ESA WorldCover 2021 v200 `10.5281/zenodo.7254221` 的 N00E006 Map 当作独立实测标签 | **阻塞。** 产品分发及许可已定位，Map 是分类模型输出。相应产品许可不可转给独立参照。v100 的 DOI 独立登记，不能替用。 [ESA 产品](https://esa-worldcover.org/en/data-access) · [资产标识核验](../dataset_identity_review_next/README.md) |
| 以同一 Map 作明确标注的弱标签候选，并另找独立测试标签 | **待证。** 该用途在科学角色上可进一步审查。固定分片 Map 的历史 HEAD 为 200，所核同分片 InputQuality 地址为 404。该分片独立参照的可获取性、许可、时空适配和与训练分区隔离均待核。 [独立参照复核](../../asset_pilot_precheck_next/README.md) |
| 对 NEON DP1.10058.001 RELEASE-2026 `10.48443/9g4s-hq52` 的当前副本使用旧登记 CC0 | **指定用法阻塞。** DataCite 仍有 CC0 声明，现行发布者页面为 CC BY 4.0，当前没有能证明实际副本在适用过渡日前取得的证据。可继续保留题录及版次，按具体副本和用途核对后续资格。 [机构发布及权利核验](../rights_scope_independent_next/README.md) |
| 把 Figshare 森林破碎化数据集 `10.6084/m9.figshare.22951232.v1` 的权利声明套给配套脚本 | **待证。** 批次核查的数据集 DOI 声明和配套 R 文件有不同对象范围，尚缺适用于该代码组件的明确凭证。 [精确发行清单](https://api.figshare.com/v2/articles/22951232/versions/1) · [组件与权利核验](../rights_scope_independent_next/README.md) |
| 用 BioTIME 2.0 的 Zenodo v4 `10.5281/zenodo.15222193` 作为群落时序训练候选 | **待证。** 产品版与仓储公开版签可定位，结构化版本留空。题录支持按采样事件编录的物种丰度估计。底层研究权利、重复样点的可比性及同源隔离仍待核。 [精确发行](https://doi.org/10.5281/zenodo.15222193) · [既有发行研究](../g2_asset_identity_batch22/README.md) |

## 实际工程复跑

- 使用 Node 直接调用现有目录的 `validateCatalog` 与 `queryCatalog`。A 轨、E 轨和全部题录均从同一合成快照返回 `DEMO-WETLAND` 的明确指定发行 `2023-demo.1` 或 `2024-demo.2`。未登记的发行及真实 WorldCover DOI 均返回空集。这说明版本过滤与合成快照范围按预期，未测真实目录精度。[目录原型说明](../../../10_prototype/dataset_catalog/README.md) · [模块测试](catalog_check.mjs)
- 从选中的合成 2024 发行绑定用途、执行方、组件和环境，并复用 11.13 检查证据。训练和测试的分组、源摘要、拟合分区和上游曝光复用 12.09。14 个合成用例有 7 个阻塞、6 个待证、1 个仅可进入合成工程复核。指定版本与标签发行不一致、预测冒作独立观测、同源组或相同观测跨分区、用保留集拟合均被阻塞。用途或组件不符、权限证据缺失、标签角色未知、上游曝光未知及缺保留分区均待证。[11.13 用途证据核验](../compliance_checklist_next/README.md) · [12.09 数据泄漏复核](../ai_leakage_research_next/README.md)
- 6 份既有回执重新执行并逐字节比对，包括用途和权利核验、WorldCover 文档正负例、泄漏检查和 AI-ready 工作流。单个合成正例的用途和划分证明只覆盖夹具，继承检查没有宣称实际权限或完全独立。[AI-ready 工作流](../ai_ready_workflow_next/README.md) · [本轮机器回执](verification.json)

本轮真实数据获取、权限发放、训练运行和用户会话均为 0。正式 P14-AI 所需的获准冻结真实目录、科研或模型研发使用者、符合科学要求的标签或配对、真实划分、至少 30 个独立角色×用途×资产版本场景及独立复核尚待执行，其中按原设计至少 12 个需覆盖受限、冲突、未知或撤回。实际正确入选率和误放行结果尚未测量，不以小批量合成结果外推。[验收设计](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md)

## 复跑

从仓库根目录运行。需 Python 3、Node.js、项目已有验证器依赖和固定提交对象。只在本地读取已保存题录、合成数据及既有回执。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/training_selection_preflight_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

[独立脚本](verify.py) · [固定场景](scenarios.json) · [执行回执](verification.json)
