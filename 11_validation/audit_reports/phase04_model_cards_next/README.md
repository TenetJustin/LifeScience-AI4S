# Phase 04 · 代表性医学图文模型材料补证

主计划 04.12 本批补充 BiomedCLIP，覆盖科研医学图像与英文文献图注的模型方向。已核对官方模型登记、固定版原卡、作者论文、正式出版元数据，以及发布方公开的代码仓库身份。 [结构化模型资料及回执](model_evidence.json)

| 核验对象 | 本批确认 |
| --- | --- |
| 模型和版本 | Microsoft 模型登记与模型卡固定在 `9f341de24bfb00180f1b847274256e9b65a3a32e`。模型卡说明图文检索、图像分类与视觉问答研究，限英语背景与科研或复现。其许可声明限定为该模型发布字段。 [固定版模型卡](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224/blob/9f341de24bfb00180f1b847274256e9b65a3a32e/README.md) |
| 论文版本 | 作者开放稿固定为 arXiv v3。模型卡关联正式版 DOI 10.1056/AIoa2400640，Crossref 登记 NEJM AI 2 卷 1 期的出版日期为 2025 年 1 月 1 日。模型卡内嵌 BibTeX 年份与该登记不同，分别保留。 [作者原文](https://arxiv.org/html/2303.00915v3) · [正式出版登记](https://api.crossref.org/works/10.1056/AIoa2400640) |
| 训练披露 | PMC-15M 的记录单位为科研论文图片与图注的配对，作者稿报告 15,282,336 对。原文和模型卡可支持这一语料身份及内容说明。逐项成员、个别权利、同版本训练实际纳入和训练与评测交集仍待证。 [作者原文的语料说明](https://arxiv.org/html/2303.00915v3#Sx2.SSx1.SSS0.Px1) |
| 评测披露 | 作者稿报告使用留出的 725,739 对作图文检索评估，并说明图像分类及视觉问答等标准科研基准。按母资源分区、外部基准和实际独立场景分别登记。 [检索评估](https://arxiv.org/html/2303.00915v3#Sx2.SSx2) |
| 可获取状态 | NEJM AI 出版方正文返回 HTTP 403。Crossref 确认正式出版信息，训练与评测原文使用作者开放稿。发布方的代码仓库存在，本轮只核查代码仓库元数据。 [代码仓库公开登记](https://api.github.com/repos/microsoft/BiomedCLIP_data_pipeline) |

建议 **04.12 部分完成**。本模型族可加入代表性模型台账，Phase 04 各研究范式的覆盖和对应论文、模型卡、训练披露仍需逐项验收。未获取权重、训练语料或任何图像载荷。本次收集也未作临床可用性、语料再分发权和论文效果复现结论。

复验时读取 JSON 的 `sources`，按所列固定版本获取原件并核对 5 项成功回执、字节摘要和 19 个原文或元数据定位。Crossref 等服务的返回字节可能改变，继续保留本次响应摘要与获取时刻。原有科研 Agent 与科学证据研究可另行对照。 [科研 Agent 评测证据](../phase04_agent_methods_next/README.md) · [证据推理研究](../phase04_knowledge_methods_next/README.md)
