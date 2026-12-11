# E 树逐叶研究与招聘交付 E-LEAF-1.0

面向评阅者的五件文件位于 [submission](submission)。建议先打开 [交付文件阅读指南](submission/交付文件阅读指南.pdf)。

- [生命科学关键数据集研究报告](submission/生命科学关键数据集研究报告.pdf)
- [生命科学数据资源与标签库](submission/生命科学数据资源与标签库.xlsx)
- [生命科学分类树](submission/生命科学分类树.html)
- [生命科学数据资产目录 Demo](submission/生命科学数据资产目录Demo.html)
- [交付文件阅读指南](submission/交付文件阅读指南.pdf)

研究固定 Phase 03 V1.0 的 332 个节点和 221 个末端主题。末端研究记录、科学数据类型候选、平台参考与固定获取入口分别登记。两个完整标注示范为 PTB-XL v1.0.3 和 NEON 植物出现及百分比盖度 RELEASE-2026。A/E 双轨研究决策继续有效，E 仅为此次招聘交付所用展示体系。G2–G5 状态沿用项目主计划。

逐叶分工与出处位于 [batches](batches)，类型归并边界位于 [merge_review.json](merge_review.json) 和 [aliases.json](aliases.json)，报告与指南的 GPT 协作记录位于 [gpt_editorial_review.md](gpt_editorial_review.md)。构建和抽查结果见 [verification.json](verification.json)。页面和工作簿共用 [结构化研究底表](internal_catalog.json)。这些研究与工程底稿放在提交目录外。

在仓库根目录可执行下列命令复建。依赖 Python、openpyxl、pypdf、Playwright、Chromium 与 Pandoc。

```sh
PYTHONDONTWRITEBYTECODE=1 python 13_deliverables/e_leaf_final/assemble.py
```
