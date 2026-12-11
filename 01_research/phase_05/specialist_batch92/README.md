# Phase 05 第 92 批科学图谱交付与零售食品证据复核

固定基线 `a7e434fe8f1184a7651a98f993ca2a2826a3c628`。与第 2–91 批排重后，新增两项待证记录，完整范围增量 0。累计 302/449 项，余 147 项。正式准入 0，G2 开放。

## DREQ-0690 的同版证据

| 固定交付 | 有原证的联合用途 | 仍缺证据 |
| --- | --- | --- |
| 荒漠生态指标图谱 1.1.1 | 发布描述把文献指标、采纳判断、遥感质量筛查和区域生态估计连在同一追溯用途中。作者仓库标签可复核，另查 GitHub Release 返回 404。 [编号发行](https://doi.org/10.5281/zenodo.24705822) · [作者标签](https://api.github.com/repos/Dimzephyr/muus-condition-reproducibility/git/ref/tags/v1.1.1) | 目前仅能独立确认同一生态主问题。未证两轨各自的第二实证一级，以及拆分时保留稳定关联键后仍无法复现结果。 |
| FAIR²-FoodHealth 标题版 0.4.0 | 发布者明确区分实测食品成分、受限定的术语关系、规范与合成示例。带限定语义的关联支持其所述查验用途。档案的独立版本字段未填写。 [编号发行](https://doi.org/10.5281/zenodo.23764845) | 未证同版另一科学领域的实证输出，也没有可复核的保留关联键拆分比较。 |

两案均核至公开档案声明及关系类型。未运行图查询或拆分试验，未将两类数据并置当作一级跨域成立。原 DREQ 保持待证。

## DREQ-0674 的零售证据

原作者摘要确认商业酸奶成品组的聚合结果，并另述其他材料组。公开摘要尚未提供能独立追查的同一零售样本标识与检验可信度。产品法规定义仅用于识别商品体裁。未查方法或底层记录，维持待证。[出版社原作者摘要](https://api.crossref.org/works/10.15316/sjafs.2022.056) · [商品身份法规](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-B/part-131/subpart-B/section-131.200)

`adjudications.psv` 保存范围与纳排。`evidence_receipts.json` 保存 8 份来源的版次、字节数、SHA-256 及 8 个原文锚点。`retrieval_notes.json` 保存 HTTP 失败和未采用来源。`scope_reconciliation.json` 保存前后累计，`verification.json` 保存工程复验结果。未获取图谱、商品样本数据、方法或个体位置。

从仓库根目录复跑。

```bash
python -B 01_research/phase_05/specialist_batch92/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 92
```

验收另用 `--source-cache /tmp/ai4s-b92` 复验公开元数据与文档回执。相同历史响应可按 `SOURCE_ID.fetch` 命名回放。
