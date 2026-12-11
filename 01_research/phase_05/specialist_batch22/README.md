# Phase 05 第22批 · 科研证据角色和通用方法评测

固定基线 `2bbf0e9ba65d545adc734f1064cc51f0829a7aea`。在 A10 方法域核验八项新候选，与第 2–21 批排重。每项保留原始 DREQ 和处置建议，逐项记录观测和评测单位、必要上下文、收录和排除、AI 用途、参照分割以及证据局限。

| 候选 | 核实内容 |
| --- | --- |
| DREQ-0516 物理化学测量对照 | 质量实物与电量比对支持区分参与测值、参考量与不确定度。化学值的比较基准还需记录具体材料与条件。 [NIST 质量标准](https://www.itl.nist.gov/div898/handbook/mpc/section3/mpc341.htm) · [BIPM G-11 指南](https://www.bipm.org/documents/20126/43742162/CIPM-MRA-G-11.pdf/9fe6fb9a-500c-9995-2911-342f8126226c) · [BIPM 实际比对记录](https://www.bipm.org/kcdb/comparison?id=182) |
| DREQ-0522 参考注释 | TREC 参考注释按任务与语料版本匹配。池化判断只支持实际评判范围，未判断对象须保留独立状态。 [NIST qrels 说明](https://trec.nist.gov/data/reljudge_eng.html) |
| DREQ-0523 性能和错误案例 | 评测失败记录单列预期行为、实际预测和例证。用例失败率限于已定义样例集合。 [CheckList §2 和表 1](https://aclanthology.org/2020.acl-main.442.pdf) |
| DREQ-0527 对应和配准 | 距离比较依赖参考系，空间最近邻只能生成候选关系。独立身份确认及实际映射质量仍需具体目录记录。 [Astropy 官方文档](https://docs.astropy.org/en/stable/coordinates/matchsep.html) |
| DREQ-0528 多模态配对 | DocVQA 支持图像、文本问题和人工参考答案的样本级对应。保留各输入和标注的出处。 [WACV 论文题录及摘要](https://openaccess.thecvf.com/content/WACV2021/html/Mathew_DocVQA_A_Dataset_for_VQA_on_Document_Images_WACV_2021_paper.html) · [DocVQA 官方任务](https://www.docvqa.org/datasets/docvqa) |
| DREQ-0532 模拟参考对照 | 外部数学解和基准数值解支持求解误差判断。实际观测支持有应用边界的物理验证。 [NASA 验证评估](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html) · [观测确认](https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess.html) |
| DREQ-0534 独立实测生理参照 | 膝关节项目公开记录区分待证模型估计、运动资料与仪器实测胫骨接触力。个体、活动、时间轴和目标量限定比较范围。 [SimTK 主办方项目页](https://simtk.org/projects/kneeloads) |
| DREQ-0543 评分与输出 | 独立参考判断和冻结运行输出为评价的两个输入。结果须能回查具体任务、变体、分母与判断版本。 [NIST TREC 流程](https://trec.nist.gov/overview.html) · [NIST trec_eval](https://github.com/usnistgov/trec_eval) |

## 证据与复验

- [逐项表](adjudications.psv) 引用 [证据回执](evidence_receipts.json) 的 17 条短句定位，来自 13 份实际读取来源。记录含版本或活动快照、获取时间、响应 URL、字节数和 SHA-256。
- [访问日志](retrieval_notes.json) 记录 15 次替代或未采信访问。部分旧路径返回 404。膝关节论文请求有 403 或非目标页面回包，本批使用可读取的主办项目记录，未认定已获得期刊正文。Astropy 支持配准候选语义，尚未获得目标 ESA 交叉匹配记录。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch22/verify.py`。验收输出见 [verification.json](verification.json)。如需字节复验，将证据 URL 的原始响应存为 `SOURCE_ID.fetch` 后加 `--source-cache 原文件目录`。网页更新后的哈希须另行记录。
- 实验操作、算法实施细节、原始科学载荷及真实预测运行均未纳入本批。正式准入为零，G2 保持待审。
