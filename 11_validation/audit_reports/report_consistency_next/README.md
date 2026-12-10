# 16.13 内部报告数字与引文一致性复核

按固定 Git 提交 `528cf064b0522b27aa2b0218fec2d728a93b795c`，独立复算当前报告大纲、设计决策索引与需求追溯表所引用的关键数据。脚本只读取本地已提交文件和既有测试回执。16.13 建议部分完成，G5 保持开放。[机器回执](verification.json) · [报告大纲](../../../13_deliverables/report/REPORT_OUTLINE.md) · [设计决策索引](../../../13_deliverables/report/design_decisions/README.md) · [需求追溯表](../../../13_deliverables/report/requirements_traceability/README.md)

## 已对账的数字与范围

| 事项 | 独立复算与引文对照 |
| --- | --- |
| Phase 02 归类版本 | GPT 原始、Codex 独立及证据修订版分别有 120、150、120 行。三版共有 24 × 5 组资产与方案，Codex 多出的 30 行来自 6 个补充资产。共有基线上，E 的竞争归属分别为 8、15、14 项，修订版另留 1 项归属未知。Codex 的 15 项竞争中有 8 项未被 GPT 标记，GPT 另有 1 项竞争仅在 GPT 原表中标记。逐行对账有 31 项分类或状态差异，另有 3 项仅标识身份待核。 [逐行对账](../../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md#L5) · [设计索引 R02](../../../13_deliverables/report/design_decisions/README.md#L8) |
| Phase 02 评分 | 以 GPT 附件的四组预设，分别应用两套原始 5 × 8 评分，按权重和归一并转百分制，共复算 40 个分数。默认、检索优先和等权的 A/E 子集均与 R01 一致。治理优先权重下，GPT 的 A/E 为 74/82，Codex 为 69/76，与对账表一致。两套评价各自保留原尺度。 [评分表](../../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md#L25) · [设计索引 R01](../../../13_deliverables/report/design_decisions/README.md#L7) |
| Phase 03 V1.0 与 M1 | V1.0 A/E 分别是 310/332 个节点、222/221 个末端和同一组 226 条双向预设配对。Codex 初审中 12 项建议改判，10 项待补同域论证，1 项暂缓。M1 候选 A/E 为 312/334 个节点、224/223 个末端，保留 642 个旧路径。227 个候选配对包括原 226 条及 1 条新提案，其中 1 个配对双方向的关系均留空。两份方向 CSV 和 JSON 的配对及关系一致。18 项分类冲突、23 项映射决策、29 组压力案例和 10 项旧边界记录亦与 M1 清单一致。统计只反映结构和研究状态，科学等价和正式迁移继续待审。 [交接统计](../../../07_evidence/phase_03/gpt_v1.0/phase03_v1_report_reconstructed.md#L705) · [M1 清单](../../../02_taxonomy/m1/README.md#L3) · [设计索引 R03](../../../13_deliverables/report/design_decisions/README.md#L9) |
| Phase 05 DREQ | 候选主表有 698 个唯一 DREQ ID。状态仍为候选，独立科学验收仍待。设计索引所引用的类型审查批次正式准入为 0；没有可据此计算覆盖率的正式类型分母。 [候选主表](../../../01_research/phase_05/specialist/registry.jsonl) · [设计索引 R07](../../../13_deliverables/report/design_decisions/README.md#L13) · [需求追溯 Q2](../../../13_deliverables/report/requirements_traceability/README.md#L8) |
| Phase 13 工程原型和 Phase 16 入口 | 从夹具重算 A 轨、E 轨和全部题录分别为 5、6 和 7 条合成发行，7 条发行对应 6 个合成资产标识。原型既有复验 11/11，通过的回执绑定 5 份原型文件，实际资产访问、授予权限和真实用户会话均为 0。16 阶段入口自己的回执另有 3 项浏览检查和 6 个依赖文件哈希，两个范围各自保留。此次重算夹具、计数与哈希，浏览实测引用既有回执。 [目录实测](../dataset_catalog_prototype_next/verification.json) · [交互入口实测](../../../13_deliverables/interactive/verification.json) · [设计索引 R11](../../../13_deliverables/report/design_decisions/README.md#L17) |
| 证据与三项需求 | 中心证据 238 条，外置清单 220 条和 Phase 03 独立子索引 29 条均可逐 ID 回到中心索引。子集和中心索引的路径、版本、来源和存储哈希及存储字节数逐行一致。Q1/Q2/Q3 在追溯表有 1/2/1 行，三个需求来源证据 ID 均存在。所读 7 份 Markdown 有 87 次可定位的相对引用，另有 3 次相对引用指向外置原件。没有读取任何外置原件。 [证据索引](../../../07_evidence/evidence_registry.json) · [外置存储清单](../../../07_evidence/storage_manifest.json) · [需求追溯](../../../13_deliverables/report/requirements_traceability/README.md#L3) |

## 已定位的问题及修订建议

- **RC-01 外置原件引用。** 启动规范的招聘任务及补充需求两条链接，以及 Phase 02 对账的 Numbers 链接，在当前公开仓库缺少相对目标。已有证据 ID `PROJECT-BRIEF`、`PROJECT-USER-REQUIREMENTS`、`P03-PHASE02-WORKBOOK`。发布版应改为能打开的证据登记入口并注明原件访问边界，保留历史原件登记。[启动规范](../../../01_research/phase_00_protocol.md#L11) · [Phase 02 对账](../../../02_taxonomy/phase_02/reconciliation/RECONCILIATION.md#L3)
- **RC-02 历史审批措辞。** 启动规范与 M1 README 仍有固定 GPT 审查、负责人确认 G2 的原规则。报告采用 D-025 的现行授权，引用历史措辞时注明版本和适用时间。无需覆盖历史文件。[启动规范](../../../01_research/phase_00_protocol.md#L22) · [M1 原说明](../../../02_taxonomy/m1/README.md#L3) · [D-025](../../../DECISIONS.md#L61)
- **RC-03 正式交付表任务归属。** 大纲将 16.06 与 16.14 同列为正式实际交付表。后续正文分别列明 16.06 负责完整资源工作簿，16.14 已完成三项要求的证据及交付责任对照。每类两条真实数据集的约定仍按正式类型及资产验收核对。[报告大纲](../../../13_deliverables/report/REPORT_OUTLINE.md#L23) · [Master Plan](../../../MASTER_PLAN.md#L538)
- **RC-04 正式文件尚待产出。** 固定提交中 16.02、16.05、16.06 均为计划中，`13_deliverables/` 无正式 PDF、独立图表文件或完整工作簿。待正式范围明确后，按最终稿逐项核对正文、图注、图表数据、工作簿、实际资源库和证据索引，当前结果支持内部复核。[设计索引 R12](../../../13_deliverables/report/design_decisions/README.md#L18) · [固定回执](verification.json)

## 复跑

从仓库根目录运行。需要 Python 3.10 或以上、Git 和指定提交对象。不需联网或浏览器。标题片段、外部站点响应、外置原件及发布 PDF/工作簿不在本次运行范围。

```bash
set -o pipefail
python -B 11_validation/audit_reports/report_consistency_next/verify.py \
  | cmp 11_validation/audit_reports/report_consistency_next/verification.json -
```

[复跑脚本](verify.py) · [包含精确路径、行标及 SHA-256 的机器回执](verification.json)

## 本轮修订复验

固定基线报告保留 RC-01 至 RC-04 的审计发现。后续修订用证据 ID 代替三个公开仓库无法解析的原件链接，为两处历史治理文字补上 D-025，明确正式工作簿与需求对照表的归属。RC-04 继续等待正式材料。 [修订回执](correction_recheck.json)

从仓库根目录运行 `python -B 11_validation/audit_reports/report_consistency_next/verify_corrections.py`，可复核当前修订及前后文件摘要。
