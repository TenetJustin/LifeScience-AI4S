# 14.17 科研检索预检

固定 Git 基线 `9a815858aaa8d81b9b147bb6d9b4c5402e891561`。预检用四个公开科研题录问题复核已有原证指针和结果边界，另在本地环回核查 A/E 树、历史词形命令及合成目录。建议 14.17 部分完成，G3 与 G4 仍开放。[问题集](questions.json) · [验证回执](verification.json) · [Phase 14 检索验收设计](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md#3-四大目标的测试与验收)

## 科研问题的离线证据回查

逐项复算 26 个已登记字段，定位 11 个先前公开元数据响应的 URL 和响应 SHA-256，并重放 3 份配套发行验证回执。这个过程核查固定问题的可定位答案，实际资产尚未编入用于比较的目录。

| 科研问题 | 可复核答案及边界 |
| --- | --- |
| 群落组成时序需要找 BioTIME 2.0 的仓储 v4 | 精确发行 DOI 为 `10.5281/zenodo.15222193`，发行日为 2025-04-15。2.0 是产品版，v4 是公开仓储标签，结构化版本字段为空。概念 DOI、论文 DOI 和 DoPI 1.0 的发行均另有身份。采样事件中的共现和已核互作证据应分别检索。 [公开发行](https://doi.org/10.5281/zenodo.15222193) · [源记录复核](../g2_asset_identity_batch22/README.md) |
| 古花粉研究需要计数发行，而题录还出现百分比、定年、合集及论文 | 计数、百分比、定年分别对应 `10.1594/PANGAEA.898389`、`10.1594/PANGAEA.898397`、`10.1594/PANGAEA.909360`。三件数字版次留空。合集和论文有独立身份，合集成员关系不足以证明样本配对。 [计数发布](https://doi.org/10.1594/PANGAEA.898389) · [源记录复核](../g2_asset_identity_batch26/README.md) |
| 需要自然物种出现记录，检索发现 GeoLifeCLEF 2024 | 发布者页面支持竞赛评测的主要角色，候选为 `A10.04.02`、`E06.03.01.02`。独立生态记录需另找自己的发行和地理观察证据，分别沿 `A06.03.03`、`E02.02.01.03` 发现。 [竞赛官方页](https://www.imageclef.org/node/317) · [M1 来源回执](../../../07_evidence/m1/source_observations.json) |
| 论文引用 SeaFlux 2021.04.03，仓储有同日同标两次发行 | 论文直接指向 `10.5281/zenodo.5482547`。同标签的 `10.5281/zenodo.5148795` 是另一发行。通量格网及全球结果是估算净交换，海面状态是输入资料。 [论文及数据说明](https://essd.copernicus.org/articles/13/4693/2021/) · [发行复核](../g2_asset_identity_batch29/README.md) |

## 实际工程运行

- **双轨分类树。** Chromium 环回检查“群落结构、物种互作及食物网”“生命起源与古生物学”“生物地理与物种分布”三项。各主题在 A 和 E 均有 1 个匹配节点，打开详情后核对研究编号、名称和路径。树使用 Phase 03 V1.0。查询实际 BioTIME DOI 在两轨均为 0 命中。 [分类树](../../../10_prototype/taxonomy_explorer/index.html)
- **历史词形命令。** `lookup.py --build` 和 `--verify` 的输出逐字节匹配保存件，37 条历史词形可索引。`Taxonomy and Systematics` 和 `Landscape and spatial ecology` 各检查全轨、A 轨和 E 轨的精确命中。另用一条旧词形核到 3 个并列迁移候选，无自动分类。真实发行 DOI 在词形命令里无首选名或旧名命中。 [历史词形索引](../../../02_taxonomy/science_review/historical_name_index_next/README.md)
- **合成目录原型。** Chromium 在 A、E 和全部题录查询同一真实 DOI 均为 0 命中，空态提示可见。`河口 湿地`、`GeoTIFF`、`2024-demo.2` 组合查询命中 `DEMO-WETLAND-2024`；前版证据沿 `/records/1/release` 回到同个合成快照的 `2023-demo.1`。外部请求数为 0。 [合成目录说明](../../../10_prototype/dataset_catalog/README.md)

真实 DOI 的空态仅描述当前分类节点与合成目录的范围。检索确认方案要求冻结合规真实目录、A/E/B0 同条件排名、独立盲评及真人任务。当前没有真实排名或用户会话，未测 `nDCG@10`、`Recall_pool@20` 或用户成功率，也未获取科学文件或变更授权。当前结果只登记为工程及题录回查预检。[验收原设计](../../../01_research/gpt_independent_08a_11_12_14/phase-14.md)

## 复跑

需要 Python 3、Playwright、`/usr/bin/chromium` 和固定提交对象。命令自动开启及关闭临时环回 HTTP，复核公开证据回执仅依赖本地 Git。交互回执使用 Chromium `156.0.8078.79`，换浏览器版本时查看回执中的版本差异。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/research_search_preflight_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
```

[回放脚本](verify.py) · [浏览器用例](browser_checks.py) · [输入路径及摘要](verification.json)
