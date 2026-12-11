# Phase 04.14 模型、科学问题与数据需求对照

固定基线 `e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4`。本批把六个已可回查的公开问题拆到训练、推断、模拟和评价，共形成 15 项研究阶段与数据角色的对应。保留数据实体、观测单位、模型变体、参照、来源披露以及权利状态。记录只支持相应文档级用途，建议 04.14 保持部分完成。[机器可读映射与原证](links.json)

| 科学问题 | 真实来源所记录的数据角色 | 待补的证据 |
| --- | --- | --- |
| **Prithvi 300M。** 多时相地表影像能否支持 Sen4Map 地表覆盖分类？ | 模型卡以 HLS V2 多时相栅格说明遮盖重建的预训练。作者表 X 给出 Sen4Map 下游结果。 | 模型卡中的 600M-TL 汇总与 300M 的任务表记录各自绑定。实际训练成员、数据组件权利及模型制品仍待核。[固定卡](https://huggingface.co/ibm-nasa-geospatial/Prithvi-EO-2.0-300M/blob/9eb1b1102806593963daa333bcc491b1c6f8562f/README.md) · [作者表 X](https://arxiv.org/html/2412.02732v3#S4.T10) |
| **TreeSatAI。** 按林分与标签年份组织的不同遥感输入能否支持树种多标签分类？ | 作者把遥感图块和林业标签纳入比较。统计结果依模型与传感器组合登记。 | 保留既有 DREQ-0420 和 P08A-01 的配对类比。实际训练输入与 v1.0.1 发行、成员及独立评测的绑定未核。林分图块和同株同事件各有自己的单位与参照。[原论文](https://essd.copernicus.org/articles/15/681/2023/) · [数据发行](https://doi.org/10.5281/zenodo.6780578) |
| **GenCast。** 给定两个已可用的分析状态，2019 年测试的集合预测对照 ENS 有何技能？ | ERA5 用于作者披露的训练。推断产生集合天气轨迹，评价参考按系统记录 ERA5 与 HRES-fc0。 | 旧 `P04-MAP-05` 记录 GraphCast，本例只沿用其参照作用的类比。不同时间分区仍可共用上游资料族，独立现场参照与输入精确身份待核。[作者技能评价](https://www.nature.com/articles/s41586-024-08252-9#Sec6) · [训练数据](https://www.nature.com/articles/s41586-024-08252-9#Sec22) |
| **ESA WorldCover v200。** 以时间、位置、语义匹配的独立标签核验指定 2021 图幅。 | 固定发行的 Map 属于模型分类产物。公开验证报告支持区域方法，部分样本重访参照了候选地图。 | 指定图幅的独立标签无法从公开报告取得。v200 的 CC BY 4.0 声明绑定地图发布，参照标签的具体权利及拟用条件仍待核。区域或全局分数不进入图幅分母。 [固定发行](https://doi.org/10.5281/zenodo.7254221) · [验证报告](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf) |
| **NeuralGCM。** 规定大气初始状态和海面边界时，有多少次历史条件模拟全程稳定？ | 区分 ERA5 训练资料族、规定边界、条件轨迹和运行计量。作者报告指定试验为 22/37 次全程稳定。 | 继续按 DREQ-0242、DREQ-0524 的原类比使用。稳定性计数与真实观测验证各需对应数据。实际运行绑定和独立直接观测未取得。[作者原文](https://arxiv.org/html/2311.07222v3#Sx2.SSx2) |
| **SciFact-Open。** 由开放候选摘要可否找出一项主张的可核证据，并判定对应关系？ | 论文披露一项证据选择模型使用 SciFact 训练。开放评测的检索候选、池内标注与生成判断分别记录。 | 保留 DREQ-0695 和 DREQ-0698 已有组件角色。未标注、未检出与反驳各有独立状态。实际语料成员、评测重叠和不同组成材料的用途权利待核。[作者原论文，§§2–4](https://aclanthology.org/2022.findings-emnlp.347.pdf#page=2) |

所有记录保留 `training_manifest`、`actual_project_run`、`independent_reference` 和 `use_authorization` 未知。未来按有证的资产、发行、组件、主体、用途与环境核对训练、评测或再分发；许可声明和使用决定分别留证。已登记的 DREQ 和试点关系没有改变分类、数据类型或准入状态。[既有映射](../phase04_mapping_next/README.md) · [许可证据研究](../training_rights_research_next/README.md)

## 复跑

从固定 Git 对象核对九条公开回执、二十七处字段及一组历史候选关系，二十个合成用例复跑通过。检查了研究单位错配、变体指标错配、训练成员未知、参照重叠、测试时间及素材权利误归。没有新网络请求、模型或数据载荷、训练、真实评测、授权或试点准入。[实际回执](verification.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
python -B 11_validation/audit_reports/phase04_model_problem_links_next/verify.py | cmp - 11_validation/audit_reports/phase04_model_problem_links_next/verification.json
```
