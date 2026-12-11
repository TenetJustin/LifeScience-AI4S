# M1-SCI-03 第 45 批 ERA5 与 ERA5T 更正时段和许可

固定基线 `8a125893bb43afdc23e9fa00577d64372306365a`。承接已登记的 ERA5 网格再分析案例，核对两项产品的独立标识、暂行与最终数据的更正边界，以及发布者条款。 [既有测量证据](../measurement_evidence_next/README.md) · [结构化判定](review.json)

## 产品身份

| Copernicus CDS 产品 | 固定产品 DOI |
| --- | --- |
| [逐小时单层再分析](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) | [10.24381/cds.adbb2d47](https://api.datacite.org/dois/10.24381/cds.adbb2d47) |
| [逐小时气压层再分析](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels?tab=overview) | [10.24381/cds.bd0915c6](https://api.datacite.org/dois/10.24381/cds.bd0915c6) |

两个 DOI 入口的严格 HEAD 均为 302，分别指向自己的 CDS 入口，与官方注册一致。两页记录出版日 2018-06-14、当次目录更新 2026-12-10。DataCite 只按年标注 2018，未给出产品版本号或暂行快照关系。具体日期、暂行状态及最终状态各需独立证据，目录更新时间不能固定其内容。 [原始回执](source_receipts.json)

## 两项已声明更正

ECMWF 当前技术目录明确指出，**2021-09-01 至 2021-12-13** 与 **2024-07-01 至 2024-11-17** 的最终 ERA5 产品与暂行 ERA5T 存在差异，发布者将原因归于错误雪观测同化的更正。该页还保留一处早期「只发生过一次」措辞。本批依据同页列出的两个明确日期保存记录。ECMWF 说明最终数据覆盖原 CDS 磁盘中的暂行值；本轮没有证明原暂行快照可恢复或任一分发文件存在特定逐值差异。资料仍按再分析归档，独立实测另有证据要求。 [ECMWF 原始更正与替换说明](https://confluence.ecmwf.int/spaces/CKB/pages/76414402/ERA5+data+documentation)

## 权利与回执

两 CDS 产品标示 **CC BY 4.0**，官方许可页列修订 1 ，其固定公开许可文本指向 CC BY 4.0 正式条款。两笔 DataCite 的权利字段为空。ECMWF 文档另引 `10.1002/qj.3803` 的正式综述，2020-06-15 出版。其期刊许可单独记录，数据产品许可依 CDS 声明。 [CDS 许可](https://cds.climate.copernicus.eu/licences/cc-by) · [综述正式登记](https://api.crossref.org/works/10.1002/qj.3803)

本次正式回执含八个元数据、说明或授权文本 GET，均 200；三次严格 HEAD 均为 302。ECMWF 文档旧入口仅记录重定向，另对正式新地址发独立题录请求。未跟随任何重定向，未获取网格、科学输出、位置或运行参数。G2、G3 保持开放。 [采集程序](collect.py) · [原始回执](source_receipts.json)

固定 Git 基线下以 Python 标准库复跑六项检查，包含遗漏第二次更正、把暂行覆盖前内容误认为可检索快照，以及把论文许可替代数据声明等负例。 [复验程序](verify.py) · [实际结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch45/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch45/verification.json
```
