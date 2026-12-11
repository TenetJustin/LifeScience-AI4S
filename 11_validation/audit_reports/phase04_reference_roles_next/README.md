# Phase 04.15 · 地表覆盖制品、参考标注和模型评测边界

固定基线 189c36aead0c1144cc37990d8d80852997cb765a。以 Brown 等发表于 Scientific Data 的 Dynamic World 数据论文及正式配套档案为例，核对传统地表覆盖类别和产品目录属性可支持的 AI 数据判断。该个案给出可执行的覆盖缺口，04.15 仍为部分完成。 [原论文](https://www.nature.com/articles/s41597-022-01307-4)

## 原文核对与字段边界

| 场景 | 可证范围 | 仍需单独记录的 AI 用途字段 |
| --- | --- | --- |
| 输入与标注支持影像 | 作者将基于 Sentinel-2 L2A 地表反射率绘制的标注配对到 L1C 大气层顶反射率作为模型输入。目录以单景 L1C 为生产关联单元，每像素输出九类概率和 Top-1 标签，并提供逐影像的模型算法版本及云掩膜版本字段。 | 输入处理等级、作为标注支持或模型输入的角色、配对依据、算法及质控版本。仅核有字段与角色说明，论文实际逐影像版本未补齐。 [Image preprocessing](https://www.nature.com/articles/s41597-022-01307-4#Sec5) · [官方制品目录](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1) |
| 参考标注与自动分类 | 研究二者基于相同的测试单景做比较。409 个验证图块排除于训练和训练中验证，作者另说明同地点其他影像也未用于模型训练。模型 Top-1 对专家共识一致率为 73.8%，人类非专家标注对专家共识为 77.8%。 | 区分预测、共识参考、人际一致；记录测试单元、隔离维度、标注参与条件与实际适用分母。该论文自身的留出设计不能证明独立第三方复跑。 [Technical validation](https://www.nature.com/articles/s41597-022-01307-4#Sec9) · [模型与标注比较](https://www.nature.com/articles/s41597-022-01307-4#Sec11) |
| 年度地图与单景参考 | 同一比较图块集合上，表 10 报 Dynamic World 原生 10 m 一致率 73.8%，ESA CGLS ProbaV 2019 原生 100 m 一致率 66.3%。作者作了类别对照及最近邻重采样，将对应范围映射到相同像元格网。 | 保留原生分辨率、目标格网、重采样、类别对照及实际有效时间范围。该测试未证两制品观测窗口相同。重采样的 10 m 像元尺寸不能用于声称年度地图有 10 m 的原生分辨率。 [表 10](https://www.nature.com/articles/s41597-022-01307-4#Tab10) |
| 连续制品和汇总制品 | 作者明确测试混淆矩阵不能作总体参数估计，也不能代替解释类别概率的不确定性。对特定派生地图，参考抽样应匹配明确的时间汇总和图例转换。 | 保存产物级抽样及分母、覆盖起止日期、汇总函数、图例版本和适用范围。原论文单景 73.8% 不适用于任意月、年或多年的聚合制品。 [Quantifying accuracy of derived products](https://www.nature.com/articles/s41597-022-01307-4#Sec17) |
| 训练与评测的身份 | 论文分别链接 PANGAEA 训练数据 DOI 10.1594/PANGAEA.933475 与 Zenodo 测试版本 v2 DOI 10.5281/zenodo.4766508。两项登记均报 CC BY 4.0。测试概念 DOI 10.5281/zenodo.4766450 单独保存，训练登记版本标签没有填写。 | 训练和测试采用两条角色证据，固定发布标识及训练档案版本缺项保留。许可归登记对象，实际逐样本成员及源影像可使用条件未核。 [训练 DOI 登记](https://api.datacite.org/dois/10.1594/pangaea.933475) · [测试 v2](https://zenodo.org/records/4766508) |

专家共识的像元纳入条件尚有一处需要核对。Technical Validation 正文将只有一名专家表达意见、另外两人无意见的情形列入 “Expert Consensus”。表 7 图注把参加条件写为至少两名专家标注且意见一致。目前可按原作者报告引用 73.8%，精确的逐像元纳入规则未能由这两处原文对齐。 [投票方案说明](https://www.nature.com/articles/s41597-022-01307-4#Sec9) · [表 7](https://www.nature.com/articles/s41597-022-01307-4#Tab7)

该案例支持的缺口是，用数据主题与产品标签可以发现候选资源，仍需额外字段判断是否具有同源参考、是否适合特定汇总后的数据产品、是否满足评测独立条件。此结论以本案例和所查发布记录为界。

## 交付与复跑

evidence.json 保留六项原始回执及一次 Crossref HTTP 429。替代发表依据为出版者网页及 Europe PMC 固定归档全文。fixtures.json 保存 17 个范围断言，verification.json 和 source_snapshot_replay.json 分别保存常规回放及实际来源缓存回放。原文件未复制入仓库。

    python 11_validation/audit_reports/phase04_reference_roles_next/verify.py

添加 --source-cache /tmp 可对与 evidence.json 哈希匹配的来源再运行 30 个原文断言。两个复跑均只需 Python 3 和具有基线提交的 Git 工作树。实际没有取样本、位置、模型及代码，也没有重训或第三方复测。
