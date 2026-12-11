# 06.01 编码设计的前置研究

以固定提交 `7a1759e7131953540e0ce4be7e1f23078ebbac43` 的规范化示例，与本轮实收的三份公开官方文档交叉核对。比较范围包括《中图法》简表、美国国会图书馆分类号和索书号、NCBI Taxonomy 节点标识。06.01 登记为前置研究，正式 Phase 06 依 Phase 03、05 和 G2 的验收启动。 [原证定位](source_receipts.json) · [固定输入复跑](verification.json) · [阶段依赖](../../../08_governance/DELIVERY_ROADMAP.md)

| 设计问题 | 原证与可复核示例 |
| --- | --- |
| 分类位置怎样表示 | LCC 科学大类 `Q` 下设 `QH` 和 `QK`。`QH1–278.5` 与 `QH301–705.5` 分属该分册的两段范围，含义依公布类表及其上下文。分类号的字面相似度不足以确定科目或层级。 [LCC Q 大纲](https://www.loc.gov/aba/cataloging/classification/lcco/lcco_q.pdf) |
| 索书号各字段的角色 | MARC 21 字段 050 的 `$a` 为索书号中的分类号部分，`$b` 为具体文献部分，可包含 Cutter 号、日期等。由字段分别保存主题分类位置与具体文献定位。 [MARC 21 字段 050](https://www.loc.gov/marc/bibliographic/bd050.html) |
| 跨体系的同码识别 | 《中图法》第五版高校简表的 `Q` 表示生物科学，`Q1` 与 `Q94` 分别为普通生物学和植物学。LCC 的 `Q` 表示整个科学大类。引用代码时同时保留体系和版次。样例覆盖简表，正式详表另在 01.09 核对。 [中图法来源及范围](../../../01_research/classification_standards/PHASE_01_COMPLETENESS.md) |
| 节点身份与谱系怎样分别记录 | NCBI 的 `nodes.dmp` 分开节点标识、父节点和阶元，`names.dmp` 按节点标识关联名称。原 API 样本中 3702 所在分支的父节点为 3701，9606 的父节点为 9605，均从显式关系回查。 [NCBI 格式说明](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) · [样本覆盖](../../../01_research/classification_standards/PHASE_01_COMPLETENESS.md) |
| 变更如何追溯 | NCBI 的 `merged.dmp` 给出旧标识到当前目标的对应，`delnodes.dmp` 列出删除标识。历史身份、迁移目标和当前父级需要各自查明，研究分类的正式转换规则按 Phase 06 另行核定。 [NCBI 合并和删除字段](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) |

对六条固定父边验证了体系、两端代码、原证 ID 和定位，其中两条 NCBI 父边不能通过前缀恢复。新取得的 LCC Q 大纲和 NCBI 格式说明均与已登记副本 SHA-256 一致。正式项目分类号发布注册表在该基线为空。 [发布注册表](../../../04_standards/m1/formal_classification_registry.json)

## 复跑

从仓库根目录运行，需 Python 3 和固定 Git 对象。若另有获准保存的三份原文，可传 `--source-dir` 复核字节、摘要和片段，PDF 定位使用 `pdftotext`。本轮已完成三份原文复跑。 [原文复跑回执](source_replay.json)

```bash
set -o pipefail
review=11_validation/audit_reports/classification_notation_research_next
python -B "$review/verify.py" | cmp - "$review/verification.json"
```
