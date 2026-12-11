# 双轨分类树历史名称查询预览

Phase 03 分类树的历史查询预览可在所属轨道检索 37 条已登记的历史词形。历史结果显示原节点、`phase03-v1.0` 的词条来源，以及 `m1-draft.1` 对应的候选路径。对一条旧路径有多个去向的八个节点，保留原来列出的全部候选。查询历史词形会保留当前详情选择，候选路径用于审查。 [交互预览](../../../10_prototype/taxonomy_history_preview/index.html) · [固定历史索引](../../../02_taxonomy/science_review/historical_name_index_next/index.json)

生成器从历史索引指定的 Git 提交读取定义库，核对库与规范化词条的 SHA-256，然后投影名称和版本化证据指针。生成页面继续使用 Phase 03 V1.0 树的 642 个节点和 226 条映射，测试逐字段核验树数据，并对照前一提交复验原树文件。历史记录用于审查，正式同义词或迁移另行批准。 [V1.0 浏览器](../../../10_prototype/taxonomy_explorer/index.html) · [生成器](../../../09_scripts/phase_03/explorer.py) · [独立回执](verification.json)

Chromium 复跑 37 次轨道内查询，覆盖双轨同形、多个候选去向、版本化证据链接、保留选中详情、全角搜索、轨道切换及发行 DOI 空结果。验证过程在浏览器内加载已读的独立 HTML，外部请求数为零。测试和预览均使用研究基线，真实用户检索验收沿用 14.17 的获准目录和原评价设计。 [科研检索预检](../research_search_preflight_next/README.md)

## 复跑

从仓库根目录运行。需要 Git 固定对象、Python、Playwright 和 Chromium。运行时的 Chromium 版本记录在回执中。

```sh
set -o pipefail
python -B 09_scripts/phase_03/explorer.py --history-preview
python -B 11_validation/audit_reports/explorer_history_preview_next/verify.py | cmp - 11_validation/audit_reports/explorer_history_preview_next/verification.json
```
