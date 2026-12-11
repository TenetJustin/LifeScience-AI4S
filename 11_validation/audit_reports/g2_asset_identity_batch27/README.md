# 第 83 条恐龙形态矩阵与拓扑比较的组件核验

固定基线为 `f9e5a9112345180d4f1115c71a9680a7bbe7130b`。本批复核第 30 批已登记的恐龙高阶亲缘关系比较归档，核验一个正式发行下两件可分别定位的文件。第 83 条继续保留「局部条件相同」候选，G2 保持开放。 [原科学判据](../../../02_taxonomy/science_review/g2_batch30/README.md)

## 具体发行与组成

Zenodo 标为 **v5**，发行日期 2023-05-28，具体 DOI `10.5281/zenodo.7979718`，概念 DOI `10.5281/zenodo.7648235`。DataCite 与 Zenodo API 的结构化版本字段均为空，版号取自 Zenodo 公开界面。官方清单有 26 个对象，现行发行登记 CC BY 4.0，前引材料的独立权利仍待证。 [v5 原发行](https://zenodo.org/records/7979718) · [文件清单](https://zenodo.org/api/records/7979718) · [许可和版本关系](https://api.datacite.org/dois/10.5281/zenodo.7979718)

| 单独定位的文件 | 归档说明支持的角色 | 匿名 HEAD | 仓储声明 MD5 |
| --- | --- | --- | --- |
| `baron.nex` | 形态性状矩阵输入候选 | HTTP 200，37,128 字节 | `f7f0270ca0a524ebc49fa98b6a8540c5` |
| `Tree_comparisons.zip` | 单列的树比较归档 | HTTP 200，1,318,297 字节 | `dd229989cfca8861817b0ac86192a583` |

两件文件的请求地址、响应附件名、响应长度与清单一一对应，组件处于同一正式发布。现有元数据只核实到可单独定位，独立组件 DOI、ZIP 内成员、各性状值和树分支仍未验证。作者说明该研究比较备选亲缘关系，所讨论的方案在其统计比较中不能明确区分。 [作者归档说明](https://zenodo.org/api/records/7979718) · [实际文件头](source_receipts.json)

同一概念 DOI 的五次发行都列有这两个文件，且对应名的登记大小与 MD5 在五次发行中相同。因此这两个摘要不能唯一指认 v5；v5 的发行身份由其精确 DOI 锚定。v4 的 DOI 为 `10.5281/zenodo.7945723`，发行于 2023-05-17；v4 与 v5 的完整清单有两个对象登记摘要变化。这里没有以实际文件重算摘要。 [v4 原发行](https://zenodo.org/records/7945723) · [五版官方清单](https://zenodo.org/api/records/7979718/versions)

## 同题出版物

Crossref 登记正式论文 `10.1038/s41598-023-35784-3` 于 2023-06-07 在线出版，以 `has-preprint` 指向 `10.1101/2023.01.25.525612`。bioRxiv 的原始题录将其列为预印本第 1 版，日期为 2023-01-26，并回指同一正式论文。期刊主页 HEAD 返回 303，本批未跟随。这组来源确证预印本和论文关系；论文使用归档 v5 的精确关联仍待直接声明。 [正式论文 Crossref](https://api.crossref.org/works/10.1038/s41598-023-35784-3) · [bioRxiv 元数据](https://api.biorxiv.org/details/biorxiv/10.1101/2023.01.25.525612)

## 执行与复跑

正式回放 11 条公开请求，10 次返回 200，1 次返回 303。两件形态科学文件及期刊主页只请求 HEAD。未下载、解包或读取文件正文，未保留产地坐标。 [实际来源回执](source_receipts.json)

`review.json` 保存正式身份、授权、组件关系和未决项。`verification.json` 保存 8 组离线核验及四个负例，覆盖交换文件回执、从共同摘要推定唯一版次、未证论文绑定、由矩阵输入推定拓扑。 [独立核验结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch27/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch27/verification.json
```
