# Phase 04.12 · TerraMind 的固定发布、训练出处与评测边界

审查基线 fc99630987634cde8421dadf2c292d9a768bb81d。核对一套普通地球观测模型的论文、模型卡及训练资料来源声明。该案例具备三类来源，训练成员、权重对应关系及独立评测仍待证，Phase 04.12 建议维持部分完成。

## 可在原文回查的结论

| 问题 | 结论与证据位置 |
| --- | --- |
| 模型及正式论文身份 | 发布方登记为 ibm-esa-geospatial/TerraMind-1.0-base。固定模型卡 fb96c70d0a5f68dcc44030b89cbfd8ec3fb0c67a 的页首和 Training Data 对应基座模型的作者声明。CVF 会议页记录 ICCV 2025、7383–7394 页。DataCite 登记 10.48550/arXiv.2504.11171 的对象为预印本，固定第 5 版于 2026-06-17 修订。 |
| 训练出处与档案时间 | 模型卡声明来自 TerraMesh 的约 900 万配对样本、5000 亿 token。模型登记的 lastModified 为 2025-11-03。资料当前固定卡 ada84038b9d383d44e62fd2ee71a7535e112489e 的登记时间为 2026-11-16。资料卡的 Changelog 记载 2026-03-05 时间对齐修正、8 月验证分片及空间隔离修订、10 月辐射偏移修正。当前快照晚于模型登记时间，且模型方没有提供可对照的训练资料提交号或逐成员清单。登记时间不能代替训练时间。这些资料修订也不能反推特定训练成员受到影响。 |
| 资料说明与档案身份 | 10.48550/arXiv.2504.11172 的 DataCite 版本为 2、对象为资料说明预印本。数据档案由独立的固定卡修订号定位。 |
| 作者评测 | CVF PDF 第 8 页及固定预印本第 5 版表 6 均列出 TerraMindv1-B 平均 mIoU 58.35、平均名次 3.94。作者使用 PANGAEA 的 9 个可复现子任务（全套 11 个），以冻结编码器比较相应方法。两个版本中的一致数值为同作者报告，字节级模型权重同一性、训练与评测逐成员互斥、第三方独立复测均未核实。 |
| 声明许可证 | 固定模型卡与登记均报 Apache-2.0，当前 TerraMesh 固定卡与登记均报 CC BY-SA 4.0。两个声明附着于各自对象，当前资料卡及模型卡不能证明历史训练资料许可、上游组成层权利或项目具体用途的许可结论。 |

表中来源依次为 [固定模型卡](https://huggingface.co/ibm-esa-geospatial/TerraMind-1.0-base/raw/fb96c70d0a5f68dcc44030b89cbfd8ec3fb0c67a/README.md)、[CVF 正式论文](https://openaccess.thecvf.com/content/ICCV2025/html/Jakubik_TerraMind_Large-Scale_Generative_Multimodality_for_Earth_Observation_ICCV_2025_paper.html)、[模型论文预印本第 5 版](https://arxiv.org/html/2504.11171v5)、[固定资料卡](https://huggingface.co/datasets/ibm-esa-geospatial/TerraMesh/raw/ada84038b9d383d44e62fd2ee71a7535e112489e/README.md)及[资料说明登记](https://api.datacite.org/dois/10.48550/arXiv.2504.11172)。

## 复跑

evidence.json 记录正式链接、版本、来源用途、访问时间、字节数和哈希。fixtures.json 的 15 个断言验证结论适用范围，包括版本缺失、分母或变体替换、资料说明 DOI 混用、从模型继承资料许可、未经验证的独立性。普通复跑依赖 Python 3、Git 和基线对象。从仓库根目录运行以下命令。

    python 11_validation/audit_reports/phase04_fixed_model_card_next/verify.py

source_snapshot_replay.json 是实际对临时获取的来源快照执行的结果。若有与 evidence.json 匹配的缓存，添加 --source-cache /tmp 可复跑 10 份哈希和 29 个原文断言，另需 Poppler 的 pdftotext。会更新的登记应以新回执追加核对。原文件未复制入仓库。该轮只读取公开论文、目录、卡片和登记元数据，实际没有运行模型或下载模型权重、代码及科学数据负载。
