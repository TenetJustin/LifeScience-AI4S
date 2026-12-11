# FORD 标签差异和 FoR 端点迁移反例

固定基线 `f9b63038907b83980ac9e41fffe893c5195e274a`。2026-12-11（北京时间）完成 01.11 的限定原证复核。复查字段账本的 19 条名称或端点差异中的 7 条 FORD 一侧差异，并用一个安全的跨版本 FoR 例子检验转接条件。01.11 维持部分完成，G2 保持开放。

## 七条 FORD 标签核验

| ABS 2020 对照表 | OECD 原手册对应项 | 说明 |
| --- | --- | --- |
| B162 的 3.5 `Other medical sciences`，辖 E162–E165 四条纳入 | 3.5 `Other medical science` | 末词单复数不同 |
| B168 的 4.1 `Agriculture, forestry and fisheries`，辖 E168–E170 三条纳入 | 4.1 `Agriculture, forestry, and fisheries` | 并列连词前的逗号不同 |

ABS `Contents!A3` 标 2020-06-30，`Contents!C7` 明确指向 FORD 2015。OECD《Frascati Manual 2015》Table 2.2 位于 PDF 第 61 页（印刷第 59 页），两个目标代码分别与 B162、B168 对应。七条记录可补充“同码同版，官方名称存在词形或标点差异”的端点说明，继续并存 ABS 原词和 OECD 正式标签。该说明只解决目标身份定位，范围仍由各自的 E/F 声明支持。无需把范围扩大为等价、父组继承、分类发布授权或 A/E 的正式归属。既有账本的严格标签计数 148 与其余 12 条 FoR 差异均保持可追溯。 [ABS 官方对照工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020for_ford_correspondence.xlsx) · [OECD 官方手册](https://www.oecd.org/content/dam/oecd/en/publications/reports/2015/10/frascati-manual-2015_g1g57dcb/9789264239012-en.pdf)

## FoR 跨版本反例

2020 发布的对照表把 `440708 Urban community development` 在 5.4 Sociology 下明确排除（B223、F225），在 5.7 Social and economic geography 下明确纳入（B255、E258）。2025-10-24 FoR 原表的同码 `440708` 对应 `Public administration`（Table 3 C1285:D1285，父组 4407 Policy and administration）。旧名称 `Urban community development` 在当前表另有代码 `440408`（C1250:D1250，父组 4404 Development studies）。实证支持两种历史定位线索，当前两个可能的落点都需发布者明确的跨版转接或等效原证才能承接旧规则。工作簿中对应行的文字、代码和父级回执均已保存。 [ABS 2020 对照](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020for_ford_correspondence.xlsx) · [ABS 当前 FoR 原表](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx)

## 执行与复跑

- 第二次定点取证保存三份官方请求的实际 HTTP 200、获取时间、响应字节、SHA-256 和限定锚点。均与中央原件摘要匹配。保存回执即可复算，未保存原始文件副本。
- `verify.py` 使用固定 Git 对象复核七条既有记录、两个历史字段声明、2025 当前父边与十个合成用例。新核验区分同版目标身份、未知或错误证据、关系升级，以及同码异名与同名异码的迁移风险。实际回执 `verification.json` 已逐字节比对并通过。
- 按证据原样留存 7 条 FORD 标签差异和其他 12 条 FoR 端点差异。未改既有账本、标准映射规则或关卡。

```bash
scope_dir=11_validation/audit_reports/authority_endpoint_drift_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

通过 `python -B "$scope_dir/capture_scope.py"` 重新获取官方工作簿和手册锚点。在线脚本依赖 `openpyxl` 与 `pdftotext`。
