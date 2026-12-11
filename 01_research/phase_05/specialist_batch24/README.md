# Phase 05 第24批 · 测量证据、尺度配准与模型评测

以 `325ca9ccb5e7c6c93492fbd4016a48539ad08b6b` 为固定基线。复核 A10 方法域七项此前未重点核验的 DREQ，其中六项取得范围证据，一项待补直接原证。全部保留原始编号、候选身份和原类型处置建议，与第 2–23 批按 DREQ 排重。

| 候选 | 核实内容 |
| --- | --- |
| DREQ-0513 空间定位与分辨 | 独立高精度同点参照用于定位误差。分辨能力另按测量条件与对应指示的最小变化认定，产品像元间距仅记为采样尺度。 [FGDC 历史标准 3.2.1](https://www.fgdc.gov/standards/projects/accuracy/part3/chapter3#page=7) · [JCGM VIM 3，4.14](https://jcgm.bipm.org/vim/en/4.14.html) |
| DREQ-0514 成像技术评测 | ACRIN 公开论文中的同一受检对象影像判断与病理、随访参考可分别登记。研究适用范围以对象、观察窗、盲态和样本覆盖为限。 [PMC 公开作者稿](https://pmc.ncbi.nlm.nih.gov/articles/PMC3891886/) |
| DREQ-0520 方法灵敏度和重复性 | 分别保存测量系统响应灵敏度、检测限、临床真阳性比和重复性，保留每项口径与验证范围。 [JCGM 灵敏度](https://jcgm.bipm.org/vim/en/4.12.html) · [检测限](https://jcgm.bipm.org/vim/en/4.18.html) · [重复性](https://jcgm.bipm.org/vim/en/2.21.html) · [NIST 量具研究](https://www.itl.nist.gov/div898/handbook/mpc/section4/mpc4.htm) |
| DREQ-0535 参数可辨识性 | 多组参数可能确定同一个可观测结果。结构或有限数据诊断、独立预测误差及优化收敛需分别记录。 [Stan 官方指南](https://mc-stan.org/docs/stan-users-guide/problematic-posteriors.html) · [scikit-learn 验证评分说明](https://scikit-learn.org/stable/modules/learning_curve.html) |
| DREQ-0537 不同尺度状态对应 | 以具体坐标边界、时间支持和聚合口径界定对应关系，保留源与目标坐标。 [CF 1.12 §7.1、§7.3](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.12/cf-conventions.html) · [ESMF 网格文档](https://earthsystemmodeling.org/regrid/) |
| DREQ-0538 跨尺度误差传播 | 通用指南支持以输入依赖和误差来源限定传播证据。仍缺同一真实资产的跨接口误差与独立对照，本批继续待证并从新增重点计数中排除。 [GUM 5.2.5](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf) · [IPCC AR6 WG1 §1.4.3.2](https://www.ipcc.ch/report/ar6/wg1/chapter/chapter-1/) |
| DREQ-0545 解释与参考证据 | 解释忠实性、可理解性及外部科学依据分别审查。具体研究的科学证据仍需逐项挂接。 [NISTIR 8312 §2.3](https://nvlpubs.nist.gov/nistpubs/ir/2021/NIST.IR.8312.pdf) · [独立应用评价研究 §3.1](https://arxiv.org/pdf/1702.08608) |

## 执行与复验

- [逐项表](adjudications.psv) 保存观测和评测单位、纳排、适用性和限制。其证据锚引用 [证据回执](evidence_receipts.json) 中 15 份已实读来源的 18 处定位。回执保存源版本、访问时间、实际 URL、响应字节数及 SHA-256。
- [访问日志](retrieval_notes.json) 保存 15 次替代或未采信访问。USGS 和期刊出版商部分地址返回 HTTP 403，采用可读的 FGDC 历史标准和同文章 PMC 公开作者稿。FGDC 首选地址和归档地址返回相同字节，按单一来源计。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch24/verify.py`，确定性输出保存在 [verification.json](verification.json)。将源响应按 `SOURCE_ID.fetch` 保存在一个目录，可加 `--source-cache 原文件目录` 复验字节与哈希。网页更新后保留新旧版本回执。
- 核验限于数据结构、公开方法学概念、元数据及证据角色，未取实际科学资产载荷、实验操作或模型预测运行。正式准入为零，G2 待审。
