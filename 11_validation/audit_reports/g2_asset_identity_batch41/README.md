# M1-SCI-03 第 41 批 USDA Standard Reference 历史发行和引用

固定 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`。续查 USDA FoodData Central（FDC）既有食品成分候选，保留 A14.01.01、E04.06.01.01。限定于公开年版、分发组件及引用权利。 [原资产核验](../g2_asset_identity_batch11/README.md) · [结构化判定](review.json)

## 版本和数据角色

| USDA 发行 | 日期和发布状态 | 已核组成 |
| --- | --- | --- |
| USDA National Nutrient Database for Standard Reference，SR28 | 2015 年 9 月发行，2016 年 5 月轻微修订。正式目录单列 2016 年 5 月补丁，推荐引文明确写明对应修订版本 | [FDC ASCII 归档](https://fdc.nal.usda.gov/fdc-datasets/SR-Legacy-Archive/sr28asc.zip)、[FDC 修订补丁](https://fdc.nal.usda.gov/fdc-datasets/SR-Legacy-Archive/sr28upd0516.zip)、[FDC PDF 说明](https://fdc.nal.usda.gov/fdc-datasets/SR-Legacy-Archive/sr28_doc.pdf) |
| FDC SR Legacy | 2018 年 4 月发布，USDA 标为 Standard Reference 数据类型最终发行且不再更新 | [JSON ZIP](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip)、[CSV ZIP](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip) |

FDC 技术说明把 SR Legacy 定义为经分析、计算或发表文献整理的历史食物成分数据。现有证据可核发行身份和表的科学角色，单条测定来源、营养成分数值、跨版字段差异、食品摄入与健康结局未核。2016 年补丁和 2018 年最终发行的来源各自保存。 [USDA 发布及推荐引文原页](https://fdc.nal.usda.gov/download-datasets/) · [USDA 数据类型说明](https://fdc.nal.usda.gov/data-documentation/)

## 官方分发对照

FDC 与 USDA ARS 的两个 SR28 同名对象均匿名 HEAD 200。ASCII 主包两处均为 6,231,932 字节，补丁均为 592,813 字节；两个服务的 ETag 和 Last-Modified 各异。FDC 中的补丁响应日期为 2026 年 10 月 28 日，ARS 中的响应日期为 2016 年 5 月 20 日，正式修订仍按目录记为 2016 年 5 月。字节内容是否相同、当前 ASCII 包是否等同于 2015 年未修订包、以及 JSON 和 CSV 两封装的内容等价性均待独立验证。 [ARS ASCII 归档](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR/SR28/dnload/sr28asc.zip) · [ARS 补丁](https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR/SR28/dnload/sr28upd0516.zip) · [逐对象响应头](source_receipts.json)

## 引用与许可

USDA FDC 对平台数据声明采用 CC0 1.0，并请求注明数据来源。ARS 老文件的单文件授权没有单独核实。FDC 技术文档把 `10.1093/ajcn/nqab397` 列为平台综述，出版登记确认 2022 年 3 月期刊文章并另列 American Society for Nutrition 著作权声明。历史数据版本的正式引用依据 USDA 历史发布表；综述没有在出版登记中绑定为某个固定文件的发行或许可证。 [USDA FDC 使用条款](https://fdc.nal.usda.gov/api-guide/) · [USDA 推荐总览文献](https://fdc.nal.usda.gov/data-documentation/) · [出版登记与权利声明](https://api.crossref.org/works/10.1093/ajcn/nqab397)

## 执行与复验

正式回执涵盖四次公开目录或注册 GET、七次直接分发 HEAD、两次旧候选入口 HEAD。其中两个旧候选均返回 404，其余均为 200。访问未跟随跳转，未请求或读取归档、食品数据、个人资料或 PDF 正文。G2、G3 保持开放。 [采集说明](collect.py) · [原始回执](source_receipts.json)

七项检查使用 Python 标准库及固定 Git 原案离线回放。负例覆盖把历史补丁作为最终版本、把当前档案写成 2015 年未修订原件，以及把综述版权当作数据许可等错误。 [复验程序](verify.py) · [实际检查](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch41/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch41/verification.json
```
