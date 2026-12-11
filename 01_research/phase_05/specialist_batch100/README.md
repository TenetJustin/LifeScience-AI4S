# Phase 05 第100批专业证据复核

固定基线为 `26f466fca40191530dc3278aa56ec75e5f17c841`。三项取得边界原证，原定义涉及的联合条件继续待证。累计范围补证 308/449 项，余 141 项。正式数据类型准入为零，G2 开放。

- **DREQ-0422**　FAO 2026 年固定版元数据 5.1–5.2 证实国家品种亚群的统计单位，官方查询进一步证实物种与国家身份维度。原需求的另一独立观测及配对继续待证。 [FAO 原始元数据](https://openknowledge.fao.org/handle/20.500.14283/ce1156en) · [FAO 品种档案](https://www.fao.org/dad-is/data/breed-information/en)
- **DREQ-0424**　加拿大农业部 D081 定义省级农场总产量及报告期。美国 USDA NASS 的发行目录明确区分头均产量与总量。两者均可核统计口径，未核个体或群体层的联合记录。 [加拿大 D081](https://agriculture.canada.ca/en/market-information-system/rp/index-eng.cfm?action=pR&r=234&pdctc=) · [USDA 刊物目录](https://usda.library.cornell.edu/concern/publications/h989r321c)
- **DREQ-0690**　2021 年《Rangelands Atlas》在共同草地范围内分别发布畜牧生产系统和关键生物多样性两类图层，具不同且明确的原始来源。相较第98批，A06/A08 和 E02/E04 的两边主题可分别回查。共同图谱尚缺同版联合科学输出，保留关联键后拆分引起的损失也未实证。 [固定出版档案](https://hdl.handle.net/10568/114064) · [畜牧系统图层说明](https://www.rangelandsdata.org/atlas/maps/types-ruminant-production-systems-found-rangelands-globally) · [保护生物学图层说明](https://www.rangelandsdata.org/atlas/maps/key-biodiversity-areas-kbas-rangelands-globally)

`adjudications.psv` 保存原始 DREQ ID、观察与评价单位、纳排及用途。 `evidence_receipts.json` 记录发行信息、网页或文档定位和响应哈希。 `retrieval_notes.json` 记录失败渠道及替代证据。 `verification.json` 和 `scope_reconciliation.json` 保存独立复验与历史排重。只查阅官方公开目录和文档，未运行数据查询或获取数据载荷。

从仓库根目录执行以下命令。可向第一个命令追加 `--source-cache /tmp/ai4s-b100` 执行字节与文档锚点复验，该模式需要 `pdftotext`。网页动态更新后哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch100/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 100
```
