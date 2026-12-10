# M1-SCI-03 第 39 批液态水模拟的论文引证与档案差异

在 `a7c91780fdef17815ab50d9ad371e945faea3957` 上补核 DREQ-0072 和 DREQ-0075。证据限普通液态水物理模拟的期刊引文、归档身份、分发目录及权限声明。 [Phase 05 第 76 批](../../../01_research/phase_05/specialist_batch76/README.md) · [结构化判定](review.json)

## 论文与精确版本

期刊登记显示论文 `10.1038/s41467-023-37069-9` 发表于 2023-03-11。原出版页的 Data availability 和 Code availability 两节均明确引至 `10.5281/zenodo.7646486`。本轮期刊入口匿名 HEAD 为 303，未跟随；利用 Phase 05 保存的同一公开出版响应，以原 SHA-256 校验并复提两个局部链接。该论文的直接档案引证仍固定在原版。 [期刊页面](https://www.nature.com/articles/s41467-023-37069-9) · [出版 DOI 登记](https://api.crossref.org/works/10.1038/s41467-023-37069-9) · [既有作者出版页回执](../../../01_research/phase_05/specialist_batch76/evidence_receipts.json)

| Zenodo 对象 | 仓储创建日期 | 登记发行日 | 版本索引（从零开始） | 外层文件数 |
| --- | --- | --- | ---: | ---: |
| [7646486](https://zenodo.org/api/records/7646486) | 2023-02-16 | 2023-02-16 | 0 | 19 |
| [8152491](https://zenodo.org/api/records/8152491) | 2023-07-17 | 2023-02-16 | 1 | 20 |

数据 DOI 登记分别以 `IsVersionOf` 指向概念 DOI `10.5281/zenodo.7646485`，该概念以 `HasVersion` 列出二者。Zenodo 版本目录独立确认二者顺序。登记没有自定义版本字符串，创建日期、发行字段及索引分别保存。独立轨迹归档 `6963217` 属于另一概念 DOI `10.5281/zenodo.6828539`。它继续支持 DREQ-0072 的独立轨迹对照，未作为上述论文的附属分发件。 [向量档案版本目录](https://zenodo.org/api/records/7646486/versions) · [向量概念 DOI](https://api.datacite.org/dois/10.5281/zenodo.7646485) · [独立轨迹 DOI](https://api.datacite.org/dois/10.5281/zenodo.6963217)

## 分发差异与许可

两版外层清单中 18 件同名、同登记大小和 MD5，1 件同名但登记大小或 MD5 有异，另新增 1 件。已单独核对 README 与一项明确向量组件，两版各自匿名 HEAD 均返回 200，字节数分别为 2,919 和 714,364,858。所保存 MD5 是归档方登记值。分发目录和响应头尚不能确定内容逐字节相同、全部原子轨迹可读或两个档案可以互换。 [原始回执](source_receipts.json)

Zenodo 和 DataCite 均对两个精确向量档案和独立轨迹档案登记开放访问及 CC BY 4.0。各档的权利声明单独保留；组件或代码是否另有专属条款、数据适用性与内容完整性仍待证。 [原版权利](https://api.datacite.org/dois/10.5281/zenodo.7646486) · [后版权利](https://api.datacite.org/dois/10.5281/zenodo.8152491)

## 执行与复验

正式响应包含 10 次目录或注册 GET（200）、4 次文件 HEAD（200）和 1 次期刊 HEAD（303）。未跟随任何重定向，也未请求或读取数据、程序、配置、README 或向量文件正文。旧公开出版 HTML 只抽取两个所需的引证，不发布全文、科学参数或运行内容。G2、G3 保持开放。 [采集程序](collect.py) · [实际回执](source_receipts.json)

仓库根目录下离线回放使用 Python 标准库和固定 Git 基线，无需本地旧 HTML。若重做在线采集，`--publisher-cache` 需给出与原研究回执同哈希的公开出版响应。七项检查包含错误替换论文指向的 DOI、把两版外层目录误认为一致、以及把独立轨迹归档强行并入该论文等负例。 [复验程序](verify.py) · [实际结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch39/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch39/verification.json
```
