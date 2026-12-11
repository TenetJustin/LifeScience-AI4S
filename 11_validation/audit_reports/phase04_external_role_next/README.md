# Phase 04.13 · 洪水预测中的训练、实测参照和时空外域评测

固定基线 26f466fca40191530dc3278aa56ec75e5f17c841。Nearing 等，Nature 627, 559–563，2024-03-20，DOI 10.1038/s41586-024-07145-1。该例补充一个作者实际执行且报告的宏观环境时空留出实验，Phase 04.13 仍建议部分完成。 [出版原文](https://www.nature.com/articles/s41586-024-07145-1)

| 研究角色 | 已核口径 | 正式证据 |
| --- | --- | --- |
| 输入 | 气象预报、再分析、仪器衍生降水估计以及地球物理流域属性。作为输入的降水估计与用于验证的流量实测具有不同物理量和任务角色。 | [Methods · Input data](https://www.nature.com/articles/s41586-024-07145-1#Sec10) |
| 训练及验证参照 | 训练和测试目标来自 Global Runoff Data Center 的水文站流量观测。两套模型均对照流量观测。AI 输出是预测的流量序列，事件统计由预测及实测独立定义的事件阈值导出。 | [Target and evaluation data](https://www.nature.com/articles/s41586-024-07145-1#Sec11)、[Metrics](https://www.nature.com/articles/s41586-024-07145-1#Sec14) |
| 基准 | Copernicus GloFAS v4 是比较模型。论文说明结果混有校准与验证时段、设站与未设站位置，且没有按 AI 的逐折设置重新校准。 | [Methods · GloFAS](https://www.nature.com/articles/s41586-024-07145-1#Sec13) |
| 留出机制 | 1984–2021 总窗口内，作者报告训练测试隔离至少一年，主结果取空间随机 10 折。另报告按洲 6 折、气候组 13 折、终端流域组 8 折，同一终端流域在单折中不会同时贡献训练及测试站点。扩展图 8、9 报告各折的水文指标，覆盖 2014–2021，分别汇报 4,089 站及 GloFAS 已校准的 1,144 站子集。该证据支持研究内部按空间组及时间留出。 | [Experiments](https://www.nature.com/articles/s41586-024-07145-1#Sec12)、[扩展图 8](https://www.nature.com/articles/s41586-024-07145-1/figures/14)、[扩展图 9](https://www.nature.com/articles/s41586-024-07145-1/figures/15) |
| 主文实证 | 随机空间折的两年重现期事件，AI 提前 5 日与 GloFAS 当日预报的 F1 比较给出 N=2,162、P=0.98、d=0.0002。这个结果是作者未检出显著差异，正式等效检验未见披露。扩展实验的 KGE、NSE 等另按相应试验组汇报。 | [Forecast lead time · 图 3](https://www.nature.com/articles/s41586-024-07145-1#Sec4)、[Methods · Metrics](https://www.nature.com/articles/s41586-024-07145-1#Sec14) |
| 档案与权利 | 文章链接的 Zenodo 固定 DOI 为 10.5281/zenodo.10397664，其概念 DOI 为 10.5281/zenodo.8139379。固定记录报 CC BY 4.0 且没有标签式版本号。作者称档案含研究预测、基准输出和已训练模型，同时说明缺少输入产品再分发许可。档案登记和该限制均已定位，各输入的权利及实际成员仍须单独核定。 | [Data availability](https://www.nature.com/articles/s41586-024-07145-1#data-availability)、[Code availability](https://www.nature.com/articles/s41586-024-07145-1#code-availability)、[DataCite 版本登记](https://api.datacite.org/dois/10.5281/zenodo.10397664) |

## 原文差异及未决点

- Methods 报告清洗后 5,680 站用于分折。扩展图 6 图注以 5,860 描述训练站；本文所取来源尚未解释差异。两个数字均保存并保留口径未解状态。按具体评测分别保留 4,089、1,144 和 2,162 的分母。 [Methods](https://www.nature.com/articles/s41586-024-07145-1#Sec11) · [扩展图 6](https://www.nature.com/articles/s41586-024-07145-1/figures/12)
- 可证同一研究的时空外域留出。逐成员完全独立、第三方重跑、训练输入发行版本及模型与档案的逐文件对应待证。未访问受限输入或实际资料负载。

## 可复跑交付

evidence.json 保存四个原始来源回执、稳定对象标识和有范围的结论。fixtures.json 给出 15 个范围和身份断言。verification.json 是离线逻辑结果。source_snapshot_replay.json 保存以实际来源快照重跑得到的 31 项原文断言及 4 个字节哈希。依赖 Python 3 和含基线对象的项目 Git 工作树。

    python 11_validation/audit_reports/phase04_external_role_next/verify.py

如果本地仍持有与证据哈希相同的四份来源快照，可在同一命令后添加 --source-cache /tmp 复跑原文。快照未复制进入仓库。
