# 跨疾病标志物与疾病模型边界复核

复核第 104 条 A07.01.03 ↔ E03.01.01.03，并逐层对照 A07.01、E03.01.01 和各自祖先。候选共同范围要求可辨明的跨疾病比较对象、测量角色和疾病结果。保留原映射、历史条件与本轮范围判断。两端完整范围和共同病理模型仍需专门复核，G2 开放。[独立裁决输入](review.json) · [映射回放](verification.json)

| 案例 | 能支持的编目判断 |
| --- | --- |
| 跨疾病标志物比较 | 同一 C 反应蛋白浓度在心血管病及若干癌症和肺部疾病相关终点中分别有来源可回查的关联结果。原论文指出这种广泛关联的科学含义仍不清楚，可审为局部映射的实证例。 [Europe PMC 原登记摘要](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID%3A20031199&resultType=core&format=json) |
| 功能测量与疾病结果 | 握力研究同时分析多个领域的结果，保持原测量和结局语义。若要用于标志物分类，还需要明确的用途依据。FDA 的限定说明可区分生物学指示量与功能评估。 [BMJ 论文](https://www.bmj.com/content/361/bmj.k1651) · [FDA 定义](https://www.fda.gov/drugs/biomarker-qualification-program/about-biomarkers-and-qualification) |
| 心血管多终点风险 | Framingham 模型的多个临床事件处于同一心血管疾病领域。候选参见专科疾病分类。 [研究方模型说明](https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/cardiovascular-disease-10-year-risk/) |
| 多重慢病人群统计 | CDC 使用 2018 年 NHIS 估计多重慢病人群百分比，保持人群分母和疾病统计的编目语义。 [CDC 官方原文](https://www.cdc.gov/pcd/issues/2020/20_0130.htm) |
| 模型报告规范 | TRIPOD+AI 是报告指南。原 DOI 和出版社勘误 DOI 由 Crossref 两向关系指认，保持规范、勘误和独立模型评测发布的区别。 [指南原文](https://www.bmj.com/content/385/bmj-2023-078378) · [勘误](https://www.bmj.com/content/385/bmj.q902) |

ANZSRC 3201、3202、4202 用于核对学科语境和版本。两次浏览验证响应和两项实际内容不匹配的地址均记录，并使用适用的原始出版或正式题录替代。TRIPOD+AI 原文还记录一次实际 HTTP 500，重试后取得正确内容。只保留研究范围、来源指针、摘录和响应哈希。[证据与访问记录](source_receipts.json)

从仓库根目录运行 `python -B 02_taxonomy/science_review/cross_disease_marker_boundary_next/verify.py` 可比对回执。可选 `--source-cache PATH` 从本轮临时缓存重新核对响应哈希和摘录。三项拒绝样例复验异文、访问验证与机制过度推断。
