# Phase 11 · 数据知识产权、许可与 AI 使用限制

主计划 11.08 的独立研究对照许可原文、成文规范和两个实际发行记录，覆盖权利层、授予主体、许可链及训练、评测、再分发的具体作用。保存 10 项官方来源实际成功回执、38 个定位及 5 次受阻访问。 [原证及结构化结论](rights_evidence.json)

| 条款或案例 | 研究结论 |
| --- | --- |
| CC0、CC BY 4.0 | CC0 依表意人可处分的版权和相关权利范围放弃权利并设置回退许可。分别核验其他权利主体、适用法律及第三方内容。CC BY 另有共享时的署名、许可标识和修改说明等条件，核验数据库特殊权利和具体获许可事项。 [CC0 §§2–4](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en#waiver) · [CC BY §§2–4](https://creativecommons.org/licenses/by/4.0/legalcode.en#s2) |
| CC BY-NC 4.0 | 是否非商业取决于实际用途是否主要意图用于或指向商业利益或金钱对价。主体为高校、内部使用或者执行评估是辅助信息。用途未知时保持待审。 [CC BY-NC 的 NonCommercial 定义](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en#s1i_noncommercial) |
| ODbL 1.0 和 MIT | ODbL 的数据库许可与内容的独立权利分开。公开使用 Produced Work、派生数据库等涉及不同通知、同许可和访问条件，按输出的实际内容与行为判断。MIT 文本的许可对象为软件及相关文档。数据、基准、模型和输出分别定位发行条款。 [ODbL §§2.4、4.3–4.6](https://opendatacommons.org/licenses/odbl/1-0/) · [MIT 许可原文](https://opensource.org/license/mit) |
| 欧盟 DSM 指令第 2、3、4 条 | 第 3 条规定科研组织、文化遗产机构为科学研究作文本与数据挖掘时的例外及合法访问、副本安全条件。第 4 条规定一般文本与数据挖掘情形，受合法访问与适当方式明确保留权约束，机器可读方式是线上公开内容的例子。第 4 条不影响第 3 条的适用。是否适用到某项训练流程，仍需核实实施地、主体、用途及权利。 [EU Official Journal 英文原典第 21–23 页](https://publications.europa.eu/resource/cellar/214471fe-786e-11e9-9f05-01aa75ed71a1.0006.01/DOC_1#page=21) |
| WorldCover v200 | 通过发行版 DOI 在 DataCite 实读 CC BY 4.0 声明。保存发行版、具体需用组件、来源及署名条件。另行核验外部参考数据或组合发行的权利。 [v200 发行记录](https://api.datacite.org/dois/10.5281/zenodo.7254221) |
| MIMIC-CXR v2.1.0 | 公开题录、凭资质取件、实际签署 DUA、绑定许可及用途是独立证据。许可与 DUA 分别记录科研范围、保密及访问共享限制。训练和评测转到外部服务时核验主体、服务环境、传输、保留及输出再分发。 [发布记录](https://physionet.org/content/mimic-cxr/2.1.0/) · [发行绑定许可](https://physionet.org/content/mimic-cxr/view-license/2.1.0/) · [发行绑定 DUA](https://physionet.org/content/mimic-cxr/view-dua/2.1.0/) |

对具体工作保留三类记录。训练记录核对发生复制或抽取的材料、处理人和环境、访问凭据与用途。评测单独核对组成组件和参考标签等各自的许可，记录运行和其环境。计划发布时分清原载荷、派生数据库、结果摘录、报告、代码和权重等，再判断适用条款和所需通知。许可冲突、第三方权利未核、主体或用途不明均保留待审状态。

## 复验与验收

EUR-Lex 尝试返回 HTTP 202 或空正文，后续经官方 Publications Office 下载等字节英文 PDF。PhysioNet 的一个通用 DUA 路径返回 404，使用具体发行记录链接完成复验。按 JSON 中记录的原典 URL、版本、时间、HTTP、SHA-256 和锚点核对正文。EU 原典可用 `pdftotext -layout` 按 PDF 页码及条款定位。实际 HTTP 200 的范围仅为公开原证。

运行 `python -B 11_validation/audit_reports/training_rights_research_next/check_examples.py -v`。11 项合成测试通过，覆盖未知动作或许可、资质未绑定、MIT 代码误列为数据许可、BY-NC 用途不明、署名待准备、ODbL 内容权和公开产物、文本与数据挖掘的保留以及临床外部目的地。脚本只生成备审状态。 [实际测试记录](verification.log)

建议按独立研究范围验收 11.08。实际资产许可、当地适用法律、签署方、工作环境与权重出口仍按用途及相应任务核验。本轮无实际授权、未签署 DUA 或获取数据载荷。
