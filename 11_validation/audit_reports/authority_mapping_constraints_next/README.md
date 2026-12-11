# FoR–FORD 组级对应与字段例外的独立回归

固定基线 `cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e`。2026-12-11（北京时间）复核 01.11，继承上一轮的 410401，增核两项原表字段。以公开分类标准为范围，无生态底层观测或个人记录。01.11 维持部分完成，G2 保持开放。

| FoR 字段 | FORD 1.5 明确排除 | 其他 FORD 区块明确纳入 |
| --- | --- | --- |
| 410103 Human impacts of climate change and human adaptation | Table 1 B53、F53 | 5.7 Social and economic geography，B255、E255 |
| 450901 Te ahuwhenua me ngā mahi ngahere o te Māori (Māori agriculture and forestry) | Table 1 B53、F56 | 4.1 Agriculture, forestry, and fisheries，B168、E169 |
| 410401 Conservation and biodiversity（继承回归控制） | Table 1 B53、F54 | 1.6 Biological sciences，B71、E71 |

ABS 对照表于 2020-06-30 发布。上述字段的父组 4101、4509、4104 在对应的两组 FORD 区块均带 `(p)`。叉表中的字段列 E、F 独立作用于 B 列区块。例如 410401 的 E71 与 D71 的 3101 同行，它的当前 FoR 父组由 2025-10-24 原表证明为 4104。三个字段的当前标签与父级均对齐已有标准。OECD 2015 手册第 61 页 Table 2.2 确认四个目标代码及标准名称。各版本角色保存在机器规则内。 [ABS 官方对照](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020for_ford_correspondence.xlsx) · [ABS 当前 FoR](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [OECD 手册](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf)

## 已重现的旧库行为与预检

官方三份响应均为 HTTP 200，摘要匹配中心证据。用取得的 **完整官方对照文件**、固定 Git 基线、规范化节点和既有 CSV 在临时目录运行原有 `official_crosswalk.py --check`。实际退出码 0，输出 283 条官方组级关系、8 条研究候选、3 条未物化的组级记录，输入文件摘要未变。固定旧代码只读原表 A–D，三个字段的六条明示约束在旧 CSV 均缺失。这是一项可复现的覆盖缺口。现有代码检查范围内未观察到消费者自动生成错误字段映射；把部分组级关系无条件传播给子项会在三个明确排除上失败，该场景属于合成回归。

独立 `preflight.py` 校验调用方给出的来源版本、方向、关系和具体单元格。通过的字段约束是原表范围内的纳入或排除。父组对应材料、同物理行的不同组、逆向等价及无关 A/E 路径不足以支持正式关系。没有落入三条已审字段及相关组规则的输入保持待证。18 个合成判例复跑通过。实际 CLI 对有证排除返回 0，对同一条可定位排除的错误继承返回 1。

## 文件与执行

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 三份实际请求的 URL、北京时间、原文定位和 SHA-256，以及临时目录中的旧版完整复跑回执 |
| `rules.json` | 固定版本下六条可定位字段约束与对应父组定位 |
| `preflight.py` | 只读检查单条 JSON 候选，退出码 0 表示在本次证据范围内支持 |
| `fixtures.json` | 18 个离线判例 |
| `verify.py`、`verification.json` | 固定 Git 原记录的比对、静态范围核查和实际预检回执 |
| `capture_scope.py` | 重新读取三份官方资料并在临时目录实际执行旧规范化脚本，依赖 `openpyxl` 和 `pdftotext` |

```bash
scope_dir=11_validation/audit_reports/authority_mapping_constraints_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

使用 `python -B "$scope_dir/capture_scope.py"` 将在线复跑输出写入临时文件。正式分类、旧 CSV 和现有规范化脚本均保留；整个对照表 E、F 列的扩展仍需对各来源版本和行块逐项核验。
