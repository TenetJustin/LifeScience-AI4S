# Phase 04.13 模型任务、输入输出与评测数据

固定基线 `a691ee78eeceeec18eac2111050a41e596e02d50`。本轮从五项地球观测、林分、天气和公开科学文献工作流中，提取任务、输入与输出角色、训练声明、参照来源和公开实报指标。核实范围为已发行的论文、模型卡及目录。当前建议 04.13 部分完成。[逐项机器可读结果](evidence.json)

| 模型或工作流 | 任务输入、输出及训练资料 | 作者报告的实际评测及界限 |
| --- | --- | --- |
| Prithvi-EO-2.0-300M | 输入是多时相栅格影像。预训练用遮盖重建，模型卡披露 HLS V2、30 米和约 420 万样本。下游输出登记为 Sen4Map 地表覆盖类别预测。 | 原文表 X 的数据比例 1.0 下，300M 的加权 F1 为 76.0，标准差 0.3。下游比例和预训练总规模分别解释，已知资料不确认训练成员或评测标签独立。 [固定卡](https://huggingface.co/ibm-nasa-geospatial/Prithvi-EO-2.0-300M/blob/9eb1b1102806593963daa333bcc491b1c6f8562f/README.md) · [原文表 X](https://arxiv.org/html/2412.02732v3#S4.T10) |
| TreeSatAI 论文比较 | 输入为按林分和标签年份对应的航空、雷达或光学图块，林业资料提供监督标签。输出为林分树种的多标签预测。 | 论文所列模型比较中，航空相对 Sentinel-2 的加权 F1 与 mAP 分别高 17%、13%，保留作者的比例用语。数据发行 v1.0.1 与运行真实采用的训练、测试成员之间尚未核到绑定。 [作者原文](https://essd.copernicus.org/articles/15/681/2023/) · [固定数据发行](https://doi.org/10.5281/zenodo.6780578) |
| GenCast | 条件输入为前两个大气分析状态，输出为未来天气的集合轨迹。作者披露 ERA5 开发训练和验证，用 1979–2018 重训及 2019 测试。 | 相对 ENS，作者报告有 97.2% 的 1,320 项变量、提前期及垂直层组合表现显著更好。组合之间有关联，不能计为独立观察。ERA5 与 HRES-fc0 保存各自的分析参照角色。 [作者技能评价](https://www.nature.com/articles/s41586-024-08252-9#Sec6) · [训练数据](https://www.nature.com/articles/s41586-024-08252-9#Sec22) |
| NeuralGCM 历史条件模拟 | 记录大气初始状态及规定的海面温度边界。输出为条件模拟轨迹和统计量。论文披露 ERA5 用于相应模型训练或评价。 | 指定 40 年稳定性试验中，37 次运行有 22 次全程稳定。稳定性分母保留 37 次，作者聚焦的稳定结果集另列。未逐项核实剩余运行的状态、模型版和独立参照。 [作者原文 Climate Simulations](https://arxiv.org/html/2311.07222v3#Sx2.SSx2) |
| SciFact-Open | 输入为科学主张和可检索摘要，输出为候选定位、证据句及相对关系判断。论文附录说明其中 VERT5ERINI 的证据选择模型用 SciFact 训练。开放语料属于评估语境。 | 作者报告 SciFact-Open 对比 SciFact-Orig 的 F1 低 15–30 点。评价使用开放候选池内的部分人工标注，约 50 万摘要是语料规模。池外未知和未标注不能充当反驳样本。 [原论文第 2、3、6 页及附录](https://aclanthology.org/2022.findings-emnlp.347.pdf#page=2) |

科学评测需要绑定输入与输出的角色、任务或端点、计量单位、分母、基准或分析参照的来源和独立性。模型估计、多标签预测、集合成员和机器核审标签均保留生成来源。五案的**实际训练成员、推断输出资产身份与独立参照确认**全数留空。当前候选记录仍需核模型版本、实际输入、输出制品、精确成员和同范围独立复验，作者论文报告的数值不因本次抽取而成为项目实测。

## 复跑

核对八条固定来源回执和十四处已登记定位。另对六份公开文档复跑哈希及十九处新精选定位，其中只有 NeuralGCM 原文在本轮定点重取，哈希与先前一致。十八项无害合成用例复跑通过。无数据或模型载荷、实际模型运行、训练成员核查、独立评测或正式准入。[离线回执](verification.json) · [文档回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_model_io_audit_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

首条命令只依赖含固定提交的本地 Git 仓库和 Python。第二条需要 `pdftotext` 及所列公开文档快照。获取的文档留在临时缓存，版本、摘要和定位可见证据登记。
