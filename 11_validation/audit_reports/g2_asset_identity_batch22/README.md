# 第 90 条群落时序与物种互作发行核验

固定基线为 `d05e2d69328a0627fbbcd667012827f329df6fb9`。本批复核已有的 BioTIME 和 DoPI 发行。保留 A06.03.02 ↔ E02.02.01.02 的「局部条件相同」候选，G2 继续开放。 [第 90 条科学判据](../../../02_taxonomy/science_review/g2_batch24/README.md)

## BioTIME 2.0 的仓储 v4

BioTIME **2.0** 是研究产品版，**v4** 是 Zenodo 页面标签。v4 的发行 DOI `10.5281/zenodo.15222193` 对应 2025-04-15，概念 DOI `10.5281/zenodo.10932823` 登记四次发行。v4 的 Zenodo API `metadata.version` 与 DataCite `version` 均为空。内部修订计数 `revision` 在四个发行中依次为 6、4、4、4，公开页面版次依次为 v1–v4。 [原版页面](https://zenodo.org/records/15222193) · [仓储版本清单](https://zenodo.org/api/records/15222193/versions) · [概念登记](https://api.datacite.org/dois/10.5281/zenodo.10932823)

| 仓储版次 | 仓储发行日 | 精确 DOI |
| --- | --- | --- |
| v1 | 2024-04-05 | `10.5281/zenodo.10932824` |
| v2 | 2024-12-18 | `10.5281/zenodo.14513937` |
| v3 | 2024-12-18 | `10.5281/zenodo.14514183` |
| v4 | 2025-04-15 | `10.5281/zenodo.15222193` |

v4 原清单含下列五项。元数据表和 SQL 两条匿名 HEAD 均为 200，响应长度与清单相符。文件级 MD5 为仓储声明，本批未测正文值或本地摘要。 [固定文件清单](https://zenodo.org/api/records/15222193) · [实际响应头](source_receipts.json)

| 原文件 | 交付角色 | 登记字节数 |
| --- | --- | ---: |
| `biotime_v2_sql_15April25.sql` | 数据库 SQL | 1,183,809,389 |
| `biotime_v2_query_15April25.rds` | 原数据与物种名称合并后的查询结果 | 173,851,491 |
| `biotime_v2_metadata_15April25.csv` | 研究与分发表元数据 | 2,545,416 |
| `references_biotime_v2_15April25.csv` | 参考文献表 | 647,723 |
| `BIB_biotime_v2_15April25.csv.txt` | 参考文献文本 | 635,957 |

圣安德鲁斯大学 BioTIME 项目建议引用论文 `10.1111/geb.70003`。Crossref 登记文章网上出版日为 2025-05-14。该文章用于引用研究产品，v4 分发仍按其独立发行 DOI 登记。Zenodo 和 DataCite 对 v4 声明 CC BY 4.0；项目使用说明要求同时引用具体来源研究，并按元数据表为各来源研究列明的许可使用。本批未检查来源研究的许可原件。BioTIMEr 是单列的软件包，CRAN 当前登记 `0.3.2`、`10.32614/CRAN.package.BioTIMEr` 和 `MIT + file LICENSE`。其自带示例子集的复用范围未单独核对。 [机构项目站](https://biotime.st-andrews.ac.uk/) · [文章登记](https://api.crossref.org/works/10.1111/geb.70003) · [数据 DOI 权利](https://api.datacite.org/dois/10.5281/zenodo.15222193) · [数据使用说明](https://biotime.st-andrews.ac.uk/usageGuidelines.php) · [CRAN 题录](https://cran.r-project.org/web/packages/BioTIMEr/index.html)

## DoPI 1.0 历史发行

历史版本 `1.0` 的发行 DOI `10.5281/zenodo.15224385` 对应 2025-04-15。DataCite 另列 `Available` 值为 2019。唯一清单文件 `ecy3801-sup-0001-data_s1(3).zip` 匿名 HEAD 返回 200 和 3,081,947 字节，与清单一致。`2.0` 后发版的 DOI 是 `10.5281/zenodo.22876365`，发行于 2026-09-21，清单包含 `DoPI_dataset_2.0.csv` 与 `README.md`。历史案例仍绑定 1.0。 [1.0 清单](https://zenodo.org/api/records/15224385) · [2.0 清单](https://zenodo.org/api/records/22876365) · [概念 DOI](https://api.datacite.org/dois/10.5281/zenodo.15224384)

两版都登记 CC BY 4.0，DataCite 都以 `IsMetadataFor` 指向 `10.1002/ecy.3801`，Crossref 记录论文于 2022-08-29 在线出版。仓储 ZIP 与期刊原始补充材料的字节一致性仍待证，底层来源的单独许可亦未核。 [1.0 权利及文章关联](https://api.datacite.org/dois/10.5281/zenodo.15224385) · [2.0 权利及文章关联](https://api.datacite.org/dois/10.5281/zenodo.22876365) · [期刊文章登记](https://api.crossref.org/works/10.1002/ecy.3801)

## 第 90 条的科学边界

BioTIME 发布说明定义的交付是采样事件中各物种丰度估计构成的群落时间序列。相同事件的物种记录可为共现提供范围明确的证据。DoPI 1.0 的资料说明区分直接访花与依据花粉分析推断的记录，并注明从访花者到传粉者的证据强弱。有效传粉需单独核实证据。本批保留以上不同主交付角色，未核具体互作边、群落重复采样的可比性或真实统计量。 [BioTIME 原发行说明](https://zenodo.org/records/15222193) · [DoPI 原发行说明](https://zenodo.org/records/15224385)

## 执行记录与复跑

- `source_receipts.json` 保存 26 次实际请求及定位。24 次返回 200，两个 Wiley 出版入口返回 403，改用 Crossref 与大学项目题录核查文章身份。三次文件请求均为 HEAD，未获取数据正文或提交表单。
- `review.json` 保存两套发行、文件角色、许可和边界结论。`verification.json` 保存 8 组离线检查。四个负例覆盖仓储标签冒充产品版、新发行替换历史绑定、共现冒充互作、代理证据冒充有效传粉。

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch22/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch22/verification.json
```
