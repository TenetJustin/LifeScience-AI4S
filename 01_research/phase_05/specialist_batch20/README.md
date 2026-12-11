# Phase 05 第20批 · 通用计量与科研评测

以 `1d87e1c3a84fa445e55499f7152a46edf616451e` 为固定基线，补齐 A10 方法域九项候选。逐项记载观测与评测单位、科学上下文、收录和排除、AI 用途、依据适用范围及待证边界。第 2–19 批按 DREQ 排重通过。保留原始 ID、候选身份及原处置建议。

| 候选 | 核实内容 |
| --- | --- |
| DREQ-0510 技术重复性与偏差 | 技术重复以测量条件和对象为界，偏差保留独立参考及方向。 [JCGM VIM 3，2.20](https://jcgm.bipm.org/vim/en/2.20.html) · [2.18](https://jcgm.bipm.org/vim/en/2.18.html) |
| DREQ-0517 测量响应与误差 | 校准比较成对记录参考量和仪器响应，保留不确定度、量程和参考版本。 [JCGM VIM 3，2.39](https://jcgm.bipm.org/vim/en/2.39.html) · [NIST/SEMATECH，2.3.6](https://www.itl.nist.gov/div898/handbook/mpc/section3/mpc36.htm) |
| DREQ-0525 统计推断参照 | NIST 逐项区分观察和合成输入。认证参考值的适用范围为给定输入的软件统计计算。总体参数及真实世界推断需独立参照。 [NIST StRD 单变量试例](https://www.itl.nist.gov/div898/strd/univ/homepage.html) · [背景说明](https://www.itl.nist.gov/div898/strd/univ/backgroundinfo.html) |
| DREQ-0526 因果方法评测 | 原评估仅部分场地采用随机设计。MatchIt 例证的 PSID 比较组有不同的观察来源。评测时须对齐估计目标，区分经验参考、不确定度与模拟真值。 [MDRC 1980 报告第 36 页](https://www.mdrc.org/work/publications/summary-and-findings-national-supported-work-demonstration/file-full#page=36) · [CRAN MatchIt 文档](https://search.r-project.org/CRAN/refmans/MatchIt/html/lalonde.html) |
| DREQ-0531 算法精度与成本 | HPL 提供同任务的数值残差和计时依据。该案例用于计算检验，科学模型的预测效度须另行验证。 [Netlib HPL](https://www.netlib.org/benchmark/hpl/) · [HPL 一次测试说明](https://www.netlib.org/benchmark/hpl/HPL_pdtest.html) |
| DREQ-0542 独立评测标签 | GeoLifeCLEF 2024 的大量存在记录与样地多标签评测承担不同任务角色。仅可登记已证的分割和标签口径，评测标签获取及盲态等待具体资产复查。 [ImageCLEF 官方任务说明](https://www.imageclef.org/node/317) |
| DREQ-0546 跨对象泛化 | iWildCam 以相机为域。跨相机验证的结论适用于该分组定义，跨物种和跨时段需独立证据。 [WILDS 论文](https://proceedings.mlr.press/v139/koh21a.html) · [WILDS 数据集说明](https://wilds.stanford.edu/datasets/) |
| DREQ-0560 知识抽取与推理 | CoNLL 的实体抽取、FEVER 的陈述判定和参考证据定位分别入账。证据不足有独立标签。 [CoNLL 2003 任务论文](https://aclanthology.org/W03-0419.pdf) · [FEVER 任务与记录规格](https://fever.ai/dataset/fever.html) |
| DREQ-0564 数据质量缺陷 | 质量指标、质量标注与具体字段约束各有作用。规则触发应保留版本和坐标，科学缺陷由明确证据复核。 [W3C DQV §4.1、§4.7](https://www.w3.org/TR/vocab-dqv/) · [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/) |

## 执行与复验

- [逐项表](adjudications.psv) 的 `source_anchor_ids` 引用 [证据回执](evidence_receipts.json)。本次读取 17 份来源并逐字核对 20 处定位。回执记录发布版本、访问时间、实际 URL、响应字节数及 SHA-256。
- [访问日志](retrieval_notes.json) 记录 19 次替代或未采信访问。NBER 项目页和 PDF 返回 HTTP 200 的服务不可用提示，原作者旧路径返回 503，出版商 DOI 返回 403，JSTOR 返回访问验证页。已读到 MDRC 对应原报告正文和 CRAN 发布文档。两份资料分别支持原实验设计与软件示例对照来源。
- [验证脚本](verify.py) 和 [实际输出](verification.json) 核对原注册表、逐项字段、候选状态、排重、证据引用与已读取响应。可在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch20/verify.py`。源响应按各 URL 存成 `SOURCE_ID.fetch` 后可加 `--source-cache 原文件目录` 复核哈希。网页响应随版本和预置内容变化时，保留新旧回执。
- 本批为计量、统计和通用评测范围核验。未获取研究数据载荷，未验证模型真实性能，未批准任何正式数据类型，G2 保持待审。
