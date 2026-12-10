# M1-SCI-03 第 42 批 Gaia 双版发行、引用与许可

基线 `db01baf63706ad4f15d064243b1edd306586d7ed`。接续第 45 批已登记的公开天文测量案例，核对独立科学数据与发行论文的身份。 Gaia 仍按外域物理对照使用，无正式分类号。 [第 45 批原查证](../../../02_taxonomy/science_review/g2_batch45/README.md) · [结构化判定](review.json)

## 两个发行与引用

| ESA 发布 | 数据正式可用日 | ESA 引用的综述出版 |
| --- | --- | --- |
| [Gaia EDR3](https://www.cosmos.esa.int/web/gaia/early-data-release-3) | 2020-12-03 | [10.1051/0004-6361/202039657](https://api.crossref.org/works/10.1051/0004-6361/202039657)，2021-04-28 在线 |
| [Gaia DR3](https://www.cosmos.esa.int/web/gaia/dr3) | 2022-06-13 | [10.1051/0004-6361/202243940](https://api.crossref.org/works/10.1051/0004-6361/202243940)，2023-06-16 在线 |

ESA 的 DR3 发布页明确把 EDR3 天体测量和光度成果作为后版基础，保留两版共同的测量和标定范围，修正 EDR3 已知的 G 波段问题，并补发光谱和变源等产品。两版官方文档入口均 HEAD 200。实际分发文件、数值和记录级继承尚未核。 [ESA EDR3 论文目录](https://www.cosmos.esa.int/web/gaia/edr3-papers) · [ESA DR3 论文目录](https://www.cosmos.esa.int/web/gaia/dr3-papers)

法方馆藏在 DataCite 登记 `10.25666/dataosu-2021-09-09`（EDR3）及 `10.25666/dataubfc-2022-10-26`（DR3），明确记录互为前后版。后一登记 `IsCitedBy` 指向 DR3 综述；前一登记的 EDR3 对应关系指向综述更正 DOI `10.1051/0004-6361/202039657e`。ESA 自己的引用指南给出两个原生 DOI 说明页，本轮两入口均仅收到 301。独立探查其同主机 HTTPS 形式均返回 302，指向故障页，未跟随。原生档案 DOI 保留待证，两个馆藏 DOI 保留各自来源。 [ESA 引用指南](https://www.cosmos.esa.int/web/gaia-users/credits) · [EDR3 馆藏登记](https://api.datacite.org/dois/10.25666/dataosu-2021-09-09) · [DR3 馆藏登记](https://api.datacite.org/dois/10.25666/dataubfc-2022-10-26)

## 许可冲突

ESA 的 Gaia 数据条款明确为 **CC BY-NC 3.0 IGO**，ESA 航天科学档案条款规定商业使用须事先申请。两个法方馆藏登记同时声明 **CC BY 3.0 Unported**；DR3 的期刊论文登记另标 **CC BY 4.0**。本批保留三类原声明及对象。法方馆藏具体数据交付与 ESA 上游授权的关系待复核，无实际商业许可申请。 [Gaia 数据许可](https://www.cosmos.esa.int/web/gaia-users/license) · [ESA 档案条款](https://www.cosmos.esa.int/web/esdc/terms-and-conditions) · [DR3 论文登记](https://api.crossref.org/works/10.1051/0004-6361/202243940)

## 执行与复验

正式记录 11 次公开元数据 GET 和 7 次严格 HEAD，共 13 次 200、2 次 301、2 次 302、1 次 404。404 对应一个未证的原生 DOI 候选。未获取观测文件、数据正文、坐标或运行条件，未跟随跳转或使用账户。G2、G3 保持开放。 [采集程序](collect.py) · [原始回执](source_receipts.json)

使用固定 Git 基线及 Python 标准库复放。六项检查覆盖正式年版、实际引用角色、数据许可冲突和失败的原生 DOI 入口，含把馆藏 DOI 当作 ESA 原生 DOI、把期刊或馆藏许可传递至 ESA 数据的负例。 [复验程序](verify.py) · [实际结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch42/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch42/verification.json
```
