# M1-SCI-03 第 43 批 IAPWS 普通水黏度参考版本

固定基线 `522949b5f52a1d10c98dbf1425697962caf42350`，承接第 43 批科学复核中的普通水物性外域对照。此次补核旧版、继任文件及论文引用。 [原科学判定](../../../02_taxonomy/science_review/g2_batch43/README.md) · [结构化判定](review.json)

## 出版者声明和实际引用

IAPWS 官方说明，R12-08 于 2008 年由协会采纳，取代 1985 年发布、2003 年最后修订的前版。2012 年仅更新文献等编辑内容，技术内容未变。现行网页另列 2018 年 5 月 29 日作为页面发布字段。1985 年、2003 年、2008 年、2012 年与 2018 年分别登记。 [IAPWS 原发布页及修订史](https://iapws.org/technical-guidance/release/viscosity)

NIST 出版题录将 2009 年 4 月 21 日的论文明确关联到 2008 年 IAPWS 标准。出版社的 Crossref 参考文献 `c27` 独立列出 1985 版的 2003 年修订，`c28` 另引 2008 年标准。论文、旧标准和现行标准保留各自引用和日期。原 2003 版 PDF 文件、现行 PDF 正文版号以及论文如何对应到确切文件字节尚未核。 [NIST 出版题录](https://www.nist.gov/publications/new-international-formulation-viscosity-h2o) · [论文引用登记](https://api.crossref.org/works/10.1063/1.3088050)

## 文件响应与权利边界

| 对象 | 实际响应 |
| --- | --- |
| IAPWS 现行下载入口 | 单跳 HEAD 302，指向现行 PDF。对精确 PDF 地址单独 HEAD 200、204,555 字节，Last-Modified 为 2025-05-12。该时间是服务端文件日期 |
| IAPWS 两个旧入口 | 单跳 HEAD 均 301 到现行网页，无独立历史文件证据 |
| AIP 期刊出版入口 | 匿名 HEAD 403 |
| NIST 论文 PDF 入口 | 采集程序的 Python 请求返回 HEAD 404。同一官方链接用 curl 单跳复核为 200、PDF、1,379,366 字节。差异原因未知 |

IAPWS 网站有版权声明，但候选条款页实际返回 404，文件专属再利用许可未核实。NIST 的通用政策保留第三方著作权，论文 Crossref 未提供许可字段。公开响应只能验证各自可见性，未据此登记复制、再分发或训练等授权。 [现行 IAPWS PDF 入口](https://iapws.org/public/documents/FPpx6/visc.pdf) · [NIST 论文附件入口](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=832389) · [NIST 使用政策](https://www.nist.gov/open/license) · [实际响应头](source_receipts.json)

## 执行与复验

正式记录四次公开题录或政策 GET 和八次严格 HEAD，六次 200、两次 301、一次 302、一次 403、两次 404。未跟随重定向或下载 PDF、模型、计算数据或科学载荷，未保存方程、参数或操作条件。G2、G3 保持开放。 [采集脚本](collect.py) · [证据回执](source_receipts.json)

六项离线检查使用固定 Git 提交及 Python 标准库，包含旧文件误认、编辑变动误认作技术变更、跨站许可继承及服务时间误作正式发行时间等负例。 [复验程序](verify.py) · [实际检查结果](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch43/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch43/verification.json
```
