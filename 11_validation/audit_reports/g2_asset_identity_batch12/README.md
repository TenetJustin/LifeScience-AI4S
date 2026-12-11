# M1-SCI-03 · FAOSTAT 林业分发与 EltonTraits 性状资产

以 `8a3453d30487912f45d4e1ba0f68fdd4d4bcc3a0` 为基线。本批补核先前只定位统计栏位的 FAOSTAT 原木生产案例，以及此前只核到文献和集合 DOI 的 EltonTraits。 [林业案例前批](../../../02_taxonomy/science_review/g2_batch7/README.md) · [脊椎动物案例前批](../../../02_taxonomy/science_review/g2_batch11/README.md) · [结构化裁定](review.json)

## FAOSTAT FO 森林产品生产与贸易

FAO 官方批量目录 `datasets_E.json` 的 `DatasetCode=FO` 项由 FAO Forestry Division 维护，登记 2026-01-09 更新、2,457,869 行，链接到 `Forestry_E_All_Data_(Normalized).zip`。固定 URL 的匿名 HEAD 返回 HTTP 200、18,122,620 字节。HTTP Last-Modified 是 2026-04-01，按分发端状态保存；发布页中的 2024 是汇总统计参考年。目录更新、分发时间和参考年分别记录。固定 URL 指向滚动分发，目前未证实有不可变发行标识。 [FAO 森林产品说明](https://www.fao.org/forestry/statistics/data/en) · [官方批量目录](https://bulks-faostat.fao.org/production/datasets_E.json)

直接对象包括原木、锯材、纸浆等产品按地区、年份和统计指标记录的生产与贸易。前批 review 中的 Roundwood — Production 属于其中的生产组件。A08.08.02 / E04.03.03.01 的候选判断限于这项生产量；整包还含初级木制品、纸制品和贸易，组件独立筛选条件与实际行尚未验证。FAO 统计数据库条款给出 CC BY 4.0 的有条件默认许可，并补充注明来源、禁止暗示赞助与第三方限制等条件。未获得项目按特定行使用和再交付的逐项结论。 [FAO 统计数据库许可条款](https://www.fao.org/contact-us/terms/db-terms-of-use/en/) · [前批统计组件](../../../02_taxonomy/science_review/g2_batch7/review.json)

## EltonTraits 1.0 数据子项

Figshare 的上级集合 `10.6084/m9.figshare.c.3306933.v1` 对应原出版物 `10.1890/13-1917.1`，其许可登记为 CC BY 3.0 US。尝试集合的版本级子项列表返回 HTTP 404；公开集合子项列表显示唯一数据子项，已进一步读取子项的精确版本 `10.6084/m9.figshare.3559887.v1`，并由同一原出版物引用及 Figshare/DataCite 注册材料相互核对。该数据子项独立声明 CC0 1.0、公开且未禁运。两个许可分别随各自记录保存。 [Figshare 集合 v1](https://api.figshare.com/v2/collections/3306933/versions/1) · [集合许可登记](https://api.datacite.org/dois/10.6084/m9.figshare.c.3306933.v1) · [数据子项 v1](https://api.figshare.com/v2/articles/3559887/versions/1) · [子项许可登记](https://api.datacite.org/dois/10.6084/m9.figshare.3559887.v1)

| 精确数据子项内对象 | 登记大小 |
| --- | ---: |
| `BirdFuncDat.txt`，鸟类性状 | 2,199,507 字节 |
| `MamFuncDat.txt`，哺乳类性状 | 579,107 字节 |
| `BirdFuncDatSources.txt`，鸟类来源 | 7,667 字节 |
| `MamFuncDatSources.txt`，哺乳类来源 | 31,927 字节 |

两张性状表的文件端点都返回 HEAD 302。本次保留重定向状态，未跟随归档重定向。登记 MD5 保留在收据和处理记录，未读取或计算文件实值。科学范围是鸟类和哺乳类的物种级摄食、活动和体量性状汇编，含得到标记的按分类插补值。保留 A05.02.01 / E01.07.04.01 候选。该范围未提供横跨脊椎与无脊椎动物整合的证据。 [数据子项文件元数据](https://api.figshare.com/v2/articles/3559887/versions/1)

## 实际执行

2026-12-11 01:26（北京时间），12 条公开题录或 HEAD 请求共 9 次 HTTP 200、2 次 HTTP 302、1 次 HTTP 404。7 项离线复核全部通过。未下载科学文件或完整表，G2 保持开放。 [实际来源证据](source_receipts.json) · [离线验证](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch12/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch12/verify.py
```

复验在线证据时将新回执独立保存，以便区别滚动目录与已取证版本。离线命令只重放目录内保存的回执。
