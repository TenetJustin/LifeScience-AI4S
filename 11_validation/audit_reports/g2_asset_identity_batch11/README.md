# M1-SCI-03 · 植物分布评测与 USDA 营养成分发布

以 `0862b18b4792aef9af4f72a0e50bbc50625b33b9` 为基线，为 P03-18 的评测和生态成分、P03-23 的两个分发格式落实来源路径。 [既有案例](../../../02_taxonomy/m1/stress_review.json) · [结构化裁定](review.json)

## P03-18 GeoLifeCLEF 2024

赛事发布方明确目标是给定位置和时间预测植物种类。训练用出现记录由 GBIF 等来源汇集，属机会式采样；未记录的物种不能据此视为不存在。样方的多标签调查用于校准与评测，遥感影像和环境栅格属于输入。 [赛事原始说明](https://www.imageclef.org/node/317) · [主办方所链 Pl@ntNet 存放目录](https://seafile.plantnet.org/d/bdb829337aa44a9489f6/)

| 实际目录对象 | 登记字节数 | 角色 |
| --- | ---: | --- |
| `PresenceOnlyOccurrences/GLC24-PO-metadata-train.csv` | 502,022,409 | 仅出现训练素材 |
| `PresenceAbsenceSurveys/GLC24-PA-metadata-train.csv` | 97,677,806 | 样方训练素材 |
| `PresenceAbsenceSurveys/GLC24-PA-metadata-test.csv` | 275,277 | 样方测试元数据，标签实际内容未核 |

实际目录使用 `Occurrences` 和带连字符的文件名；赛事介绍文本有 `Occurences` 及下划线写法。原文本与实测路径均保留。目录时间戳和字节数用于定位当前条目，不作为不可变版本或摘要。Kaggle 竞赛文件 API 匿名访问为 401，未取得评分资料和相应许可。维护者的 MIT 许可证属于工具代码库，竞赛和各来源记录的许可另待核。 [PO 目录](https://seafile.plantnet.org/api/v2.1/share-links/bdb829337aa44a9489f6/dirents/?path=%2FPresenceOnlyOccurrences%2F) · [PA 目录](https://seafile.plantnet.org/api/v2.1/share-links/bdb829337aa44a9489f6/dirents/?path=%2FPresenceAbsenceSurveys%2F) · [工具库元数据](https://api.github.com/repos/plantnet/GeoLifeCLEF)

保留竞赛交付 A10.04.02 / E06.03.01.02。单独登记生态出现资料须有确定来源、自己的发布身份和可复核权限，候选路径 A06.03.03 / E02.02.01.03 继续保留。

## P03-23 USDA SR Legacy

USDA 的 FoodData Central 发布目录及技术说明把 **2018-04** 定义为 SR Legacy 最终版。两个官方分发的匿名 HEAD 均返回 HTTP 200 和 ZIP 类型。Last-Modified 是分发端记录，同版两种封装分别有各自日期。ETag 留作响应头证据，未将其认定为文件哈希。 [发布目录](https://fdc.nal.usda.gov/download-datasets/) · [版本定义](https://fdc.nal.usda.gov/data-documentation/)

| 格式 | 固定分发文件 | HEAD 字节数 |
| --- | --- | ---: |
| JSON ZIP | `FoodData_Central_sr_legacy_food_json_2018-04.zip` | 13,456,312 |
| CSV ZIP | `FoodData_Central_sr_legacy_food_csv_2018-04.zip` | 6,074,592 |

USDA 原版说明表 2、表 6 界定食品描述编号与营养素编号、每 100 克可食部含量和分析、计算、插补等数据来源。食品成分支持候选 A14.01.01 / E04.06.01.01。人群摄入、暴露和健康结局须各有观测和发行证据。FoodData Central 声明 CC0 1.0，并请求使用者标明来源。本次未校对两个封装的实际内容、实际摘要或等价性。 [USDA 数据字典，表 2 与表 6](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR-Legacy/SR-Legacy_Doc.pdf) · [许可与引用说明](https://fdc.nal.usda.gov/api-guide/)

## 实际运行

2026-12-11 北京时间 01 时执行 13 条正式取证请求，12 次 HTTP 200（含两个 HEAD），1 次 HTTP 401。最初的公开网页定位存在 Pl@ntNet 新域名及 USDA 末尾斜杠跳转，最后使用对应 HTTPS 终点复验。8 项离线断言通过。未下载数据载荷，未完成正式准入，G2 仍开放。 [来源回执](source_receipts.json) · [核验结果](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch11/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch11/verify.py
```

在线取证的数据字典锚点需要 `pdftotext`。离线命令重放已保存证据。归档请求均为 HEAD，程序不跟随跳转。
