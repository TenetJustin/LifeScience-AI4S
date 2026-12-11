# M1-SCI-03 · HEST-1k 与 TreeOfLife-10M

依据固定基线 `397589817c8200f403ae444841b4043424b30d31` 独立验证两个竞争归属案例。既有裁定确认 HEST 可作组织空间配对的科学例证，并把 TreeOfLife 图像与分类标签视为物种鉴别资料。本轮补充可回查的发布身份、观测和评测边界以及访问与许可事实。 [既有压力案例](../../../02_taxonomy/m1/stress_review.json) · [结构化本轮判定](review.json)

## P03-12 HEST-1k 科学观测与独立基准

| 资产 | 版本和科学对象 | 许可、访问和未验范围 |
| --- | --- | --- |
| HEST-1k | `MahmoodLab/hest` 的题录提交为 `7e8d5a0b0aace41d8c8ec0f6ecea80e4ad2a61ec`，目录列出 `HEST_v1_3_0.csv`。维护者说明 v1.3.0 新增样本，并报告现有 1,276 对空间转录组与 H&E 全切片；公开题录同时列出 1,276 个观察元数据文件名。NeurIPS 原始论文摘要报告 1,229 个空间表达样本，两个数字随各自记录保留。 | 公共 API 题录标有 CC BY-NC-SA 4.0 和 `gated=auto`。匿名读取 refs 及该提交的原始卡片均为 HTTP 401。逐项来源、原样本权利、具体用途和受控流转均待核，未读取切片及表达载荷。 [公开题录](https://huggingface.co/api/datasets/MahmoodLab/hest) · [固定维护者文档](https://github.com/mahmoodlab/HEST/blob/3ddb5eaf5bd2a8133e0c0e8015816489a3d99dc3/README.md) · [原论文](https://proceedings.neurips.cc/paper_files/paper/2024/hash/60a899cc31f763be0bde781a75e04458-Abstract-Datasets_and_Benchmarks_Track.html) |
| HEST-Benchmark | 独立仓库 `MahmoodLab/hest-bench` 固定主分支提交 `b039b5965ed7092f280d4f336da7972ef9a10e1a`，refs 中无维护者版本标签。目录确有 58 个训练和测试划分 CSV 文件名（各 29 个）。维护者将其用于评估从组织形态预测表达的性能。 | 基准的公共元数据可达，宿主元数据未给独立许可字段，维护者文档给出 CC BY-NC-SA 4.0。实际划分内容、样本复用边界、评分文件绑定和复跑仍待验。题录中未定位名称含 score、result 或 leaderboard 的文件，此为范围有限的目录检查。 [基准数据题录](https://huggingface.co/api/datasets/MahmoodLab/hest-bench) · [精确目录](https://huggingface.co/datasets/MahmoodLab/hest-bench/tree/b039b5965ed7092f280d4f336da7972ef9a10e1a) · [维护者基准及许可说明](https://github.com/mahmoodlab/HEST/blob/3ddb5eaf5bd2a8133e0c0e8015816489a3d99dc3/README.md#hest-benchmark) |

组织配对库的候选 A03.04.01 / E01.06.02.01 继续描述直接科学对象。独立基准可另登记候选 A10.02.03 / E06.02.01.03。空间配对缺乏纵向动态的必要证据。两项资产发布身份的边界从公共元数据获得支持，真实评测切片、样本和评测结果仍待核。

## P03-17 TreeOfLife-10M 的三个实际版本

| 可核身份 | 实际证据 |
| --- | --- |
| 注册数据集 | DataCite 为数据集 DOI `10.57967/hf/7542` 记录版本 `ffa2a31`；可解析到完整提交 `ffa2a318a1396f2f9e456ba171d3b5b5d8b4f051`，其中列有目录、许可及分类谱系清单。 [DataCite 官方登记](https://api.datacite.org/dois/10.57967/hf/7542) · [精确发行](https://huggingface.co/datasets/imageomics/TreeOfLife-10M/tree/ffa2a318a1396f2f9e456ba171d3b5b5d8b4f051) |
| 核验时默认分支 | refs 和公开 API 同时返回 `91debffb7146c32c89d76feb1eb575b555e2ecc7`。登记 DOI 的落点是仓库入口，具体发版用登记版本及完整提交定位。 [发布者 refs](https://huggingface.co/api/datasets/imageomics/TreeOfLife-10M/refs) |
| BioCLIP 原始训练 | 精确发行数据卡明确引用训练使用的 `69ca82e7481dcae0764f7c5452ea32b3a41cf620`；该旧提交的公开题录仍可访问。数据卡说明 `train_small` 与 `train` 有包含关系，另述 iNat21 的目录引用及分发限制。 [精确发行数据卡](https://huggingface.co/datasets/imageomics/TreeOfLife-10M/blob/ffa2a318a1396f2f9e456ba171d3b5b5d8b4f051/README.md) · [原始训练提交题录](https://huggingface.co/api/datasets/imageomics/TreeOfLife-10M/revision/69ca82e7481dcae0764f7c5452ea32b3a41cf620) |

科学对象是带分类标签的生物体图像汇编，候选 A06.01.01 / E02.01.01.01 继续适用其观察内容。CC0 适用于汇编；数据卡明确单张图像保留各自许可，DataCite 并未列出统一的权利清单。已核到仓库中的逐项许可目录文件名，未读取具体条目或下载图像。原始训练资料、当前汇编和独立评测的清单与权限分别查验；本次未核得独立评测发行的完整身份。 [版本数据卡的 Licensing Information 和 Data Splits](https://huggingface.co/datasets/imageomics/TreeOfLife-10M/blob/ffa2a318a1396f2f9e456ba171d3b5b5d8b4f051/README.md)

## 实际执行

2026-12-11 00:43（北京时间）共 13 次公开题录或说明请求，11 次 HTTP 200、HEST 受限目录 2 次 HTTP 401。离线复验 7 项全部通过。未获取任何数据载荷、未完成实际使用核验、未进行正式准入或批准 G2。 [原证收据](source_receipts.json) · [离线结果](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch8/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch8/verify.py
```

在线结果如发生变化，另存新收据以追查版本演进。离线命令以同目录中保存的原始回执为准。
