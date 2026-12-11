# LCC 植物学 QK 详表与纲要补录

美国国会图书馆官方 Q 分册和纲要已重新获取，两个 PDF 的 SHA-256 均与项目留存原件一致。详表 PDF 的创建及修改标记同为 2026-12-05，纲要 PDF 的修改标记为 2007-07-11。保留各自日期、来源与文件指纹。公开 QK JSON 请求实际返回 404，字段从公开 PDF 分别定位。 [官方详表](https://classweb.org/lcc/Q.pdf) · [官方纲要](https://www.loc.gov/aba/cataloging/classification/lcco/lcco_q.pdf) · [获取回执](source_receipts.json)

| 补录 | 可复查结果 |
| --- | --- |
| 纲要和详表 | 9 个纲要条目含 8 个范围。详表保留 34 个可用类号和 3 个只作参见的括号条目。原行、页码和子标题随记录登记。 |
| 类号与参见 | 原文将括号类号 QK(905) 的植物生态生理指向 QK717。QK(903) 与 QK(683–707) 也分别保存参见目标及原印范围限定。 |
| 跨标准对照 | 对中图法、基金委、ANZSRC 和 OECD FORD 登记 8 条相关关系。LCC 的 QK900–989 纲要范围还含后段植物演化和系统发生，关系按文献排架和科研分类的适用上下文复核。 |

分册数字范围只表达已出版编排位置。此批局部结构化保留了植物学、解剖、生理和生态中抽取的原始位置，未对 QK 全部细项作完成登记。中图法正式详表及其他分类原件继续依 Phase 01 清单核验。[机器可读类号与对照](classmarks.json) · [复核结果](verification.json) · [页行定位](anchors.json)

在仓库根目录运行 `python -B 01_research/classification_standards/lcc_qk_source_alignment_next/verify.py` 可复跑关系和格式校验，加 `--structured` 可重建类号表。另可通过 `--source-dir PATH` 核对保存为 `LCC-Q-OFFICIAL`、`LCC-Q-OUTLINE` 的两个官方 PDF，逐行复跑使用 Poppler 25.03.0。
