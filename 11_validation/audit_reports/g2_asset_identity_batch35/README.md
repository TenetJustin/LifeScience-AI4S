# M1-SCI-03 第 35 批 NIST SRM 1950 证书版本核验

本批在 `694aa11a86a319f550584f50fcf20ff43b0c8589` 上补核 DREQ-0509、DREQ-0511 所用参考材料的证书引用及发行身份。第 69 批已核实当前证书于 2023 年 10 月 12 日修订，部分值的认证状态曾更改。本批新增两个历史引用及一个独立报告的发行身份。原需求和证据状态保持。 [第 69 批原证](../../../01_research/phase_05/specialist_batch69/evidence_receipts.json) · [结构化判定](review.json)

## 历史引用

| 已定位的正式对象 | 所声明的证书或报告关系 |
| --- | --- |
| Siskos 等，`10.1021/acs.analchem.6b02930`，2016-12-13 在线、2017-01-03 卷期出版 | 归档作者稿参考文献第 25 条明列 **Certificate Issue Date: 07 November 2012**；ACS 提交的 Crossref 参考键 `ref25/cit25` 确认同一证书题名和年份。 [作者稿参考文献](https://pmc.ncbi.nlm.nih.gov/articles/PMC6317696/) · [出版登记](https://api.crossref.org/works/10.1021/acs.analchem.6b02930) |
| Bowden 等，`10.1194/jlr.M079012`，2017 年 12 月卷期 | 作者参考文献与出版登记均明确引用 NIST SRM 1950 的 2012 年证书并记录查阅日 **2017-07-05**。这篇文章的引文未注明证书具体签发日。 [作者稿参考文献](https://pmc.ncbi.nlm.nih.gov/articles/PMC5711491/) · [出版登记](https://api.crossref.org/works/10.1194/jlr.M079012) |
| NISTIR 8185，`10.6028/nist.ir.8185` | Bowden 的另一条参考文献明确指向 2017 年 8 月的独立 NIST 报告。登记类型为 `report`。 [NIST 报告登记](https://api.crossref.org/works/10.6028/NIST.IR.8185) |

本轮可据作者公开参考文献登记 Siskos 所引证书的确切签发日。实际历史证书正文、其中各项认证状态，以及两篇研究在具体测量时所适用的证书仍待取得发行方历史记录与研究关联证据。2017 年的查阅日期单独入账。 [引用证据](source_receipts.json)

## 当前证书与历史入口

- 当前证书匿名 HEAD 为 200，媒体类型为 PDF，标示 789,144 字节、ETag `"9c089363efdd91:0"`、Last-Modified 为 2023-10-12 18:59:22 GMT。服务时间与上批从证书正文核得的修订日在同一天，大小也一致。本批仅取响应头，未重新比较正文哈希或认证项目。 [当前证书入口](https://tsapps.nist.gov/srmext/certificates/1950.pdf) · [上批证书回执](../../../01_research/phase_05/specialist_batch69/evidence_receipts.json)
- Bowden 参考文献给出的旧入口匿名 HEAD 返回 301，未跟随。旧服务换用当前主机时返回 404；诊断性的证书归档路径返回 200，但媒体类型为 HTML，正文明确写明证书暂不可用。未取得可核的 2012 年证书文件。 [原引证书入口](https://www-s.nist.gov/srmors/view_cert.cfm?srm=1950) · [NIST 诊断页](https://tsapps.nist.gov/srmext/certificates/archives/1950.pdf)

## 执行与复验

正式回执涵盖九个精确公开入口，三次 HEAD、六次 GET；实际状态为七次 200、一次 301、一次 404。学术归档只保留对应证书的参考文献短引，未保留方法、个体或采购信息。未跟随重定向，未请求任何证书 PDF、附件或研究数据正文。G2、G3 保持开放。 [采集程序](collect.py) · [来源回执](source_receipts.json)

从仓库根目录用固定 Git 基线和 Python 标准库作离线回放。八项检查覆盖引用日期、当前文件可见性、历史入口异常、报告身份，以及把参考文献误当作运行适用证据等负例。 [核验脚本](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch35/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch35/verification.json
```
