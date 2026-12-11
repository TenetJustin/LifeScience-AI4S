# 第 84 条木材性状与植物清单的发行核验

固定基线为 `a364f96041fac73aa6243c76449e7aaca91ff4a3`。本批补核 Global Wood Density Database（GWDD）v2.2 与 WCVP ChecklistBank 导入 246。保留 A06.01.03 ↔ E02.01.01.03 的「A 较窄」候选。严格包含所需的全范围证据及真实单轨差异仍待验证，G2 保持开放。 [原科学判断](../../../02_taxonomy/science_review/g2_batch28/README.md)

## GWDD v2.2

Zenodo 页面和 DataCite 均列 `v2.2 (with metadata)`，发行日为 2026-06-23，具体 DOI `10.5281/zenodo.20815517`。概念 DOI `10.5281/zenodo.16919509` 归集三个同名系列发行。作者说明引用 New Phytologist 的专业论文 `10.1111/nph.70860` 和概念 DOI。文章于 2026-01-16 在线发表，未证该篇分析严格绑定后发的 v2.2。作者另指认历史 GWDD v1 的 Dryad DOI `10.5061/dryad.234`，Dryad 登记的档案版本字段为 `5`。产品代际、仓储发行与文章日期分开。 [v2.2 发行](https://zenodo.org/records/20815517) · [系列版本](https://zenodo.org/api/records/20815517/versions) · [作者论文登记](https://api.crossref.org/works/10.1111/nph.70860) · [前代 Dryad 登记](https://api.datacite.org/dois/10.5061/dryad.234)

| 交付角色 | 固定 v2.2 清单中的文件 |
| --- | --- |
| 性状参考汇总 | 属、二名法、物种三个 `gwddagg_v2.2_*.csv`。作者说明其中的性状估计来自层级模型，另有直测归集与物种汇总口径。 |
| 观测资料归集 | `gwdd_v2.2.csv`、`gwdd_v2.2.RData` 与带树皮资料的 `gwdd_v2.2_withbark.csv`、`gwdd_v2.2_withbark.RData`。作者说明采用不同来源和观测层级。 |
| 字段说明 | `columns_gwdd_v2.2.csv`。 |

八个文件各有清单地址、字节数和发布者 MD5。物种参考 CSV、字段说明 CSV 的匿名 HEAD 均返回 200，长度分别为 2,101,694 与 3,497 字节，与发行清单一致。它们可在同一发布内分别定位，尚未查到独立发行 DOI。发版登记的 CC BY 4.0 与前代 Dryad 记录的 CC0 分列；各项原始研究授权范围、CSV/RData 内容一致性和任何具体观测值均未验证。 [文件角色原说明](https://zenodo.org/api/records/20815517) · [v2.2 许可登记](https://api.datacite.org/dois/10.5281/zenodo.20815517) · [HEAD 及文件回执](source_receipts.json)

## WCVP ChecklistBank 导入 246

官方项目 `2000` 为分类清单。导入 246 的具体 DOI 为 `10.48580/d4dz.v246`，归于概念 DOI `10.48580/d4dz`。2026-12-02 为项目与 DataCite 所列版本标签。可用的导入 API 将来源下载时间原样记为 `2026-12-02T08:45:38`，导入于 `2026-12-07T21:50:22.773543` 完成。两个时间戳在源中未附时区。Kew 作者独立归档 v10 使用另一 DOI `10.34885/nswv-8994`。其作者版号与 ChecklistBank 导入编号分别记录。 [项目记录](https://api.checklistbank.org/dataset/2000) · [精确导入记录](https://api.checklistbank.org/dataset/2000/import/246) · [导入 DOI](https://api.datacite.org/dois/10.48580/d4dz.v246) · [Kew v10](https://api.datacite.org/dois/10.34885/nswv-8994)

导入记录所用 Darwin Core Archive 来源名为 `powoNames.zip`，历史记录 MD5 为 `6cde1a3b82cc4c16a2bb7e63454f8d9e`。同一来源 URL 当前匿名 HEAD 返回 200、131,801,264 字节、仓储对象代号 `1796805812274490`，其供应商 `x-goog-hash` 中的 MD5 解码为 `fcfbbb79a2c7f57712041f4a5718bdec`。两个摘要明确不同。公开的同名当前对象不能用来指认导入 246 的历史文件。精确导入的可下载快照仍待证。 [历史来源声明](https://api.checklistbank.org/dataset/2000/import/246) · [当前头信息](source_receipts.json)

项目 API 只列通用 `cc by` 标记，导入 DOI 的权利字段为空，具体许可版本及实际再使用范围待证。这个发布身份支持学名和分类身份参考。当前证据没有读取现场出现记录或任何地理载荷。 [项目许可字段](https://api.checklistbank.org/dataset/2000) · [版本权利登记](https://api.datacite.org/dois/10.48580/d4dz.v246)

## 执行记录与复跑

最终 16 条公开回执为 15 次 200 和一次 307。前端导入页在固定请求中返回 307，未追随；先前常规访问最终观察到 403。曾试的复数导入 API 返回 404，最终采用可回查的单数导入 API。木材字段说明首次 HEAD 超时，固定复跑正常。未下载任何数据文件。 [正式回执](source_receipts.json)

`review.json` 保存版本、标识、权利和角色。`verification.json` 保存 8 组检查和四个负例，覆盖历史摘要被当前对象替换、项目通用许可冒充指定导入许可、论文被错绑到较晚版次以及错误文件长度。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch25/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch25/verification.json
```
