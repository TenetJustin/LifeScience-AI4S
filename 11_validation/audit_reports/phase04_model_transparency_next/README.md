# Phase 04.12 公开模型、训练与评测披露

固定基线 `07cb124ce765d277cece1598f916a35cef514774`。本轮核验四组地球观测、自然林分、天气和普通科研工作流实例。分别登记模型与公开卡身份、来源方的训练披露、可回查的作者评测、需额外证明的精确输入和独立验证。建议 04.12 维持部分完成。[逐案证据](evidence.json)

| 模型与公开资料 | 核到的训练披露 | 评测与待证范围 |
| --- | --- | --- |
| IBM/NASA Prithvi-EO-2.0-300M。发布者注册库和固定提交卡均核到，论文定位 arXiv v3。 | 模型系列卡注明 NASA HLS V2、30 米和 420 万样本。NASA CMR 可定位 HLSL30 2.0 上游集合。集合身份和产品总名不枚举进入训练的全部组件。 | 原文表 X，Sen4Map 地表覆盖分类数据比例 1.0 时，300M 的加权 F1 为 76.0，标准差 0.3。卡中 8% 的描述归于 600M-TL。当前缺训练成员、实际制品和精确拆分证据。 [固定 300M 卡](https://huggingface.co/ibm-nasa-geospatial/Prithvi-EO-2.0-300M/blob/9eb1b1102806593963daa333bcc491b1c6f8562f/README.md) · [作者表 X](https://arxiv.org/html/2412.02732v3#S4.T10) · [NASA HLS 发布](https://doi.org/10.5067/HLS/HLSL30.002) |
| TreeSatAI 论文中的林分分类模型。原文及单独数据发行可定位，未核到对应具体模型制品的独立卡。 | 论文说明航空、雷达及光学图块和林业标签，图块时戳须匹配标签年。v1.0.1 是已核的数据发布。 | 作者的 ResNet／MLP 单源比较报告，使用航空数据的模型比使用 Sentinel-2 数据的模型在加权 F1 和 mAP 上分别高 17%、13%。保留原文比较口径。具体运行实际输入、模型制品、成员和独立性仍待证。 [作者原文](https://essd.copernicus.org/articles/15/681/2023/) · [v1.0.1 数据发布](https://doi.org/10.5281/zenodo.6780578) |
| GenCast 发表版本。公开论文和上游 ERA5 目录已核，本批未确认与具体模型发行绑定的独立模型卡。 | 作者报告 1979–2017 开发训练、2018 开发验证，固定方案后 1979–2018 重训和 2019 测试。精确 ERA5 输入快照未取得。 | 论文报告相对 ENS，在 1,320 项变量、提前期和垂直层组合中有 97.2% 表现显著更好。组合间存在依赖。评估参考保留 ERA5、HRES-fc0 的分析资料身份，本批无独立实测对照或复算。 [作者技能评价](https://www.nature.com/articles/s41586-024-08252-9#Sec6) · [训练数据说明](https://www.nature.com/articles/s41586-024-08252-9#Sec22) |
| Meta Llama 3.1 70B Instruct。已有 Meta 系列固定卡与论文，两者的系列披露和外部评测模型分别记录。 | 系列披露约 15 万亿预训练 token，截止 2023 年 12 月，说明训练及微调材料大类。完整语料成员未证。 | ScienceAgentBench 作者论文 §§3–4、表 3 定位实际外部基线比较。评价区分可执行和任务成功，并与原有设置绑定。未核模型权重与实际训练暴露，也未下载题目或复跑。 [Meta 固定卡](https://github.com/meta-llama/llama-models/blob/e2e67cd8b0feca839666b7082dcc1c4fc0ae11e2/models/llama3_1/MODEL_CARD.md) · [评测论文表 3](https://arxiv.org/html/2410.05080v3#S4.T3) |

在模型台账中分别保存出版物、固定卡提交、具体模型变体、训练来源族与精确成员、实际评测范围和作者或项目的证据角色。精确模型制品与证据可以相互链接，模型卡或数据归档的存在只覆盖各自范围。缺少模型卡的两项结论限本轮检查范围。更广泛的代表性覆盖、精确训练/评测成员及独立实测留待后续科学验收。

## 复跑

七项既有公开回执及十三处原证定位全部通过。六份本轮文档的 SHA-256 与十四处字段或文本锚点全部通过，TreeSatAI 原文响应与既有记录的 SHA-256 一致。十五项纯合成反例和正例通过。原文文档快照在临时缓存，回执保存哈希与取得时点，缓存本身不进入仓库。无模型或科学数据载荷、训练、基准运行、实际复算或授权，关卡无变更。[离线回执](verification.json) · [文档字节复核](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_model_transparency_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

第二条命令需要相同原文快照，可据 `evidence.json` 核查源址、缓存名与摘要。公开网页响应变化时记录新的实际回执。
