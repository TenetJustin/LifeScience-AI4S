# Phase 05 第26批 · 计量参照、生态基准及运行元数据

以 `9de23389bf0c53b48435ee871ceb0f36d71a2920` 为固定基线。本批核验 A10 方法域七项此前未重点覆盖的候选。所有原始 DREQ、类型处置建议与候选状态保留，与第 2–25 批排重。范围证据用于观测单位、评测单位、纳排规则和证据角色。既有待证项的状态由原记录保留。

| 候选 | 已核实范围 |
| --- | --- |
| DREQ-0512 标准成像 | 标准体模给出用于评价扫描仪的参考对象，临床阅片、体模参考影像与实际计量报告分别记录。 [NIST 原研究摘要](https://www.nist.gov/publications/standard-system-phantom-magnetic-resonance-imaging) · [ACR 认证说明](https://accreditationsupport.acr.org/support/solutions/articles/11000061035-large-and-medium-phantom-testing-mri) |
| DREQ-0515 传感器参考对照 | FDA 文书说明设备的校准状态。公开临床研究给出传感器报告与独立参考值的配对角色。设备实际校准原读数仍需直接证明。 [FDA K213919](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K213919.pdf) · [临床比较公开论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9208857/) |
| DREQ-0529 整合保真与批次评价 | HLS 官方文件描述近似光学仪器之间的技术残差，NEON 论文提供多模态独立评测角色。科学信号和技术偏差各须明确参照。 [NASA HLS](https://hls.gsfc.nasa.gov/algorithms/) · [NEON 树冠评测论文](https://doi.org/10.1371/journal.pcbi.1009180) |
| DREQ-0536 跨尺度基准 | HighResMIP 比较标准和增强分辨率，并区分仅大气配置及耦合运行。CORDEX 单列再分析资料的驱动角色，外部独立确认仍需要合适的参考。 [HighResMIP 1.0](https://gmd.copernicus.org/articles/9/4185/2016/) · [CORDEX v2 正文](https://zenodo.org/records/15268192/files/CORDEX-CMIP6_experiment_design_DD_20250428.pdf?download=1) |
| DREQ-0539 生态学习任务 | 树冠检测与轮廓刻画是已定义任务。图像标注、实地标注与实测点的粒度和评价角色分别保存。 [NEON 树冠任务与评价](https://doi.org/10.1371/journal.pcbi.1009180) |
| DREQ-0541 训练数据对照 | 通用语料论文公开区分对照语料和评价任务。数据去重伴随语料规模与暴露变化，结论限于所记录的成套设置。 [Pythia §2.2、§2.5](https://proceedings.mlr.press/v202/biderman23a/biderman23a.pdf) |
| DREQ-0554 计算运行状态 | Process Run Crate 区分因失败产生的记录和可选错误信息。仅在明确兼容的包装中适用规范默认，可靠性统计仍需可审计的运行范围和分母。 [Process Run Crate 0.6](https://www.researchobject.org/workflow-run-crate/profiles/process_run_crate/) · [SRE 度量定义](https://sre.google/sre-book/service-level-objectives/) |

## 取证与复验

- [逐项表](adjudications.psv) 逐行保存单位、必要上下文、纳排、AI 用途和后续待证边界。[证据回执](evidence_receipts.json) 含 11 份实际读取来源与 17 条原文定位、版次、UTC 获取时间、响应 URL、字节数及 SHA-256。
- [访问日志](retrieval_notes.json) 记录另外 15 次替代或未采信访问。看不到 MRI 论文出版商全文时，改用 NIST 公布的该研究摘要和 ACR 资料。HLS 数据目录、评估路径及出版商论文入口部分返回 403 或 404，改引实际读到的 NASA HLS 官方技术说明，未宣称取得原始数据和替代论文正文。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch26/verify.py` 可复跑 [验证结果](verification.json)。源响应按 `SOURCE_ID.fetch` 保存后，用 `--source-cache 原文件目录` 核验字节和哈希。网页改变时保留新旧版本回执。
- 本批核验公开文档和证据角色。未获取原始科学载荷、训练配置或实验操作，未批准正式数据类型，G2 待审。
