# Phase 04 · 医学与生物多模态模型

主计划 04.07 本批研究医学影像、关联文本、序列观察和生态多传感器的安全场景。以固定版本的原始模型论文和卡、官方数据发布及标准为依据，将观测、同单元配对、跨时点关联、派生标签和验证样本分别建模。 [结构化结果与原证](multimodal_evidence.json)

| 科学对象 | 可支持的关系或能力 | 归属边界 |
| --- | --- | --- |
| MIMIC-CXR v2.1.0 | 一次影像检查含一幅或多幅影像和一份对应报告，支持检查级图文关联。患者可在不同时间有多次检查。 | 同患者只能支持患者关联。检查键和配对数量另验。题录公开，文件限符合资质且签署 DUA 的使用者。 [PhysioNet 固定版](https://physionet.org/content/mimic-cxr/2.1.0/) |
| MIMIC-CXR-JPG v2.1.0 与 BIDS 1.10.1 | 发布方说明 JPG 资产包含基于报告的结构化标签，另记录人工标注子集。BIDS 支持受试者、会话、采集和衍生数据之区分。 | 图像可以作为观察，报告衍生标签仍保留同源关系。仅共享目录、实体或会话不足以判断采集同步与统计独立。 [JPG 固定版](https://physionet.org/content/mimic-cxr-jpg/2.1.0/) · [BIDS 定义](https://bids-specification.readthedocs.io/en/v1.10.1/common-principles.html#definitions) |
| BioViL 与 MS-CXR | 研究静态医学图文表示及图像区域—短语对齐。作者报告局部对齐基准源自 MIMIC-CXR。 | 图像和整份报告匹配、精确图像区域定位是不同评测。需分别登记同源、任务标签和可比较范围。 [BioViL 原文 §3.1](https://arxiv.org/html/2204.09817v4#S3.SS1) |
| BioViL-T | 模型可引入已有历史影像或报告，按不同任务观察变化、生成文本或检索报告。历史条件可以缺失。 | 当前配对与历史条件是不同时间角色。论文使用 MIMIC-CXR v2 的描述，当前 v2.1.0 目录状态不用于反推训练所用的具体版本或成员。 [BioViL-T 原文 §3](https://arxiv.org/html/2301.04558v2#S3) · [固定版模型卡](https://huggingface.co/microsoft/BiomedVLP-BioViL-T/blob/692f09e9be1bfe5fdd5f3efdd0e1eca7d2c10b23/README.md) |
| TreeSatAI v1.0.1 | 用林分空间片组织航空影像、雷达与光学影像，并对照林业管理数据中的标签年份。 | 匹配的林分空间和年份规则不能证明同秒或同株观察。论文引用概念 DOI，实际指定版本使用 10.5281/zenodo.6780578，两者通过 DataCite 关系互相定位。 [论文 §2.4](https://essd.copernicus.org/articles/15/681/2023/#Ch1.S2.SS4) · [v1.0.1 登记](https://api.datacite.org/dois/10.5281/zenodo.6780578) |

跨模态关系应先定对象、科学粒度和版本，再核验配对键、时间空间容差、关系基数和缺失条件。评测应标记同源、分组与成员重叠的实测状态。训练成员清单未核验时，评测独立性保留未证。对来自另一版本或机构的条目，还需分别验证交叉重叠、评价对象和实际运用范围。

## 复验与验收

本轮实收 9 项 HTTP 200 官方资料，逐一核对 33 个来源定位。按 JSON 中的 `sources` 复验字节数、SHA-256、“定位串或 JSON 路径”及发行版。网站动态页面改变时保留两次响应回执并用文本与版本语义确认。PhysioNet 的公开题录访问与临床文件授权按分别登记的证据判定。

执行 `python -B 11_validation/audit_reports/phase04_multimodal_next/check_examples.py -v`，8 项合成测试通过。覆盖同患者错配、单次检查一对多、派生标签误作独立观测、空间正确而时段未知、时间条件、同源重叠以及未知训练成员等情况。未请求任何数据载荷、模型参数，也未完成实际配对或执行评测。 [实际验证](verification.log)

建议按主计划独立研究任务验收 04.07。已明确代表性模型、观测单元、任务差异、跨领域配对边界和独立性条件。全面模型台账及真实数据资产验证留在各自后续任务。
