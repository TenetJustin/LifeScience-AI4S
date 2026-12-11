# M1-SCI-03 第 38 批 NIST SRD 173 固定目录、方法文献及权利

固定基线 `e0a697ccf3c3c8ae3abe00ec74777bb6eab9c0f4`。承接 DREQ-0530 的非生物流体参考对象，仅补 NIST 官方发行、目录组件、分发权利和文献角色。 [第 74 批研究](../../../01_research/phase_05/specialist_batch74/README.md) · [本批结构化判定](review.json)

## NIST 发布历史与两个 DOI

| 固定档案 | NIST 发行历史日期及说明 | 登记组件 |
| --- | --- | --- |
| [ARK 1.0.0](https://data.nist.gov/od/id/ark:/88434/mds002gn2f/pdr:v/1.0.0)，DOI `10.18434/T4M88Q` | 2016-09-22，`initial release` | 一项 `Hidden`／`Distribution`，指向该 DOI |
| [ARK 1.0.1](https://data.nist.gov/od/id/ark:/88434/mds002gn2f/pdr:v/1.0.1)，DOI `10.18434/mds2-232` | 2017-09-01，`metadata update` | 一项 `AccessPage`／`Distribution`，指向 NIST 项目 HTML |

NIST 两份固定档案的 `releaseHistory` 均列出上述两个精确 ARK 和同一发行顺序。两 DOI 匿名 HEAD 均返回 302，指向同一个 NIST 最新题录。本轮另行请求该题录和未标版的 ARK，均显示当前版本 1.0.1。DataCite 分别标记 1.0.0、1.0.1，两笔均记录 2017 为 `publicationYear`、2017-09-01 为 `Updated`，均无 `relatedIdentifiers`。初版的 2016-09-22 以 NIST 发行史登记。项目页标签显示数据内容更新至 2024 年 9 月，日期单独保留。 [最新 NIST 记录](https://data.nist.gov/od/id/FF429BC178798B3EE0431A570681E858232) · [项目 DOI 登记](https://api.datacite.org/dois/10.18434/T4M88Q) · [档案 DOI 登记](https://api.datacite.org/dois/10.18434/mds2-232) · [项目页](https://www.nist.gov/programs-projects/nist-standard-reference-simulation-website)

两份档案的关系可固定到同一发布者的题录谱系；两个编号或科学载荷的等价性仍未证实。唯一组件在旧档是 DOI 回链，在新档是项目访问页，两档都未给该组件文件的 `downloadURL`、固定版本或摘要。 [逐档原始证据](source_receipts.json)

## 参考文献与版权

NIST 的非生物流体索引引用 2003-06-08 发布的 Errington 论文。Crossref 明列类型为期刊文章，未登记到上述 NIST 档案的资料关系。所核证据能登记一条从 NIST 索引到方法文献的引用，尚不能将某个归档组件绑定为该文的产出。 [NIST 参考索引](https://www.nist.gov/mml/csd/chemical-informatics-group/lennard-jones-fluid-properties) · [文献 DOI 登记](https://api.crossref.org/works/10.1063/1.1572463)

两档案的 `license` 字段指同一个 NIST 通用权利页面；DataCite 的项目 DOI 提供旧版通用许可链接，档案 DOI 的 `rightsList` 为空。NIST 政策分开说明受 Standard Reference Data Act 约束的 SRD 和一般 NIST 数据。SRD 173 的精确组件许可、再分发及训练用途仍需专属声明，当前保留空值。 [NIST 官方权利条款](https://www.nist.gov/open/license)

## 执行与复验

正式采集记录十个公开网页、注册或目录响应（200），两个 DOI 的 HEAD 响应（302），均禁止自动跟随。初查中的旧许可 HTTP 入口返回 301，采用两个固定档案直接标示的通用条款。未请求任何科学文件、账号或模拟数据正文，未保留方法操作、参数或数值。G2、G3 保持开放。 [采集程序](collect.py) · [实际回执](source_receipts.json)

从仓库根目录以 Python 标准库和固定 Git 基线离线回放。八项检查覆盖档案谱系、分发链接类型、许可及文献关系，含把共享跳转当作内容等价、把网页更新时间当作正式版次等负例。 [复验程序](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch38/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch38/verification.json
```
