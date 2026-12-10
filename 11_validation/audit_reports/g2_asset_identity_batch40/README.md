# M1-SCI-03 第 40 批 JRC Global Surface Water 双版核查

以 `6e311a712dc98ae163c56b5e1f15ceda26a44e16` 为基线，补核 P08A-09 已登记的地表水物理覆盖对照。此次只核 Global Surface Water（GSW）的 v1.4 与 v1.5 的发行组成、科学范围、公开条款与运行可见性。 [既有对照原案](../../asset_reference_fallback/README.md) · [结构化判定](review.json)

## 年度时间序列与长期汇总

| 发行及组件 | 出版方声明的范围 | 科学角色 |
| --- | --- | --- |
| v1.4 `JRC/GSW1_4/YearlyHistory` | 1984–2021。JRC 下载页标示 v1.4 已停用，Earth Engine 的正式目录仍公开 | 水体季节性逐年分类。目录登记的派生图层继续作为限定的产品对照 |
| v1.5 `YearlyHistory_2016_2021` | 对 2016–2021 使用 Landsat Collection 1 重算。原先可能高估季节性水体，发布方明确将此次更正反映到同期年度图层 | 历史重算组件，保留原 v1.4 结果及同年术语 |
| v1.5 `YearlyHistory_2022_2024` | 2022–2024 延展，发布方注明输入改为 Landsat Collection 2 | 独立延展组件 |
| v1.5 部分长期汇总 | Occurrence、Recurrence、Transitions 覆盖 1984–2024 | 长期汇总期限仅适用于明确列出的产品。月度 Recurrence 在 v1.4、v1.5 有同一待修缺口 |

JRC 目录还说明，1984–2015 数据是 2016 年 Nature 论文用于原分析并经原验证的版本，随后扩展没有接受同一验证。旧版、重算和扩展各自记载。网页最后更新显示 2026-10-15，未证为数据正式发行日。原 WorldCover 对照的类别范围及独立真值缺口保持原案记录。 [JRC 更新说明和底部资产表](https://global-surface-water.appspot.com/download) · [历史年度目录](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory) · [2016 论文登记](https://api.crossref.org/works/10.1038/nature20584)

## 分发与再利用

JRC 的正式下载页和旧版年度目录都说明 Copernicus 数据免费提供且无使用限制，科学出版和衍生产品须注明数据及论文，发布的地图需额外注明 `Source: EC JRC/Google`。记录来源的实际文字，未推断未明示的 SPDX 标识。两个版本的用户指南链接均通过匿名 HEAD，分别为 1,367,842 和 1,142,853 字节。三个数据资产的 Earth Engine API 匿名 HEAD 均实际返回 404，仅登记该方法的观察结果。资产是否可在获授权环境中访问、精确成员、科学栅格和运行质量均待证。 [JRC 公开条款](https://global-surface-water.appspot.com/download) · [旧版 Terms of Use](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_YearlyHistory#terms-of-use) · [逐项响应头](source_receipts.json)

## 执行与复验

正式收据保存三个公开题录 GET 与五个不跟随的 HEAD，五次 200、三次 404。初查曾成功取得论文登记，随后一次遇到 429；最后一次已再次取得同一 DOI 正确题录。未下载指南或科学文件正文，未执行空间查询、访问受控账号或保存精确点位。G2、G3 保持开放。 [采集程序](collect.py) · [正式收据](source_receipts.json)

七项检查以固定 Git 基线及本批回执离线回放，覆盖对照范围、历史论文验证边界、权利、年度记录误作全期汇总和 404 误作权限结论等负例。 [复验程序](verify.py) · [实际结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch40/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch40/verification.json
```
