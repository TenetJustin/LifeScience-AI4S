# Phase 01.09 官方资料独立验收

固定仓库基线 `7a1759e7131953540e0ce4be7e1f23078ebbac43`。原任务要求获取并保存 Phase 01 所涉体系的官方资料及版本信息。本轮核对十四套分类体系、一组科研机构案例和 122 份留存文件的字节数及 SHA-256，并登记 19 次定点请求。官方资料覆盖确有进展，**01.09 仍为部分完成**。01.10 的结构化与 01.11 的映射验收分别保持部分完成。 [原任务范围](../../../MASTER_PLAN.md) · [逐体系验收](scope_matrix.json) · [复跑回执](verification.json)

## 中国图书馆分类法

- 国家图书馆出版社印行的中文版第五版，ISBN `9787501343935`，日本国立国会图书馆的公开机器书目可回查著录年、出版机构、18 页前置部分与 1019 页正文。经该馆页面的馆际链接，独立确认东京都立中央图书馆具体同版馆藏，著录出版月为 2010.9。东京馆藏号 `DRC/014.4/6001/2010`，单件号 `4001066470`，检查时记录为可利用，馆际协作借出为不可。两个机构的书目用途相同，均未取得正式分类详表。 [NDL 公开机器书目](https://ndlsearch.ndl.go.jp/api/opensearch?isbn=9787501343935&cnt=5) · [东京具体馆藏](https://catalog.library.metro.tokyo.lg.jp/winj/opac/switch-detail-iccap.do?bibid=1400056055)
- 东京政策说明远程复制以版权法许可范围为限，对已公开作品一般仅服务一部分。NDL 区分普通专著、政府标准等情形，政策的普通专著正文上限为一半，并将服务用途限定于研究或调查。本书可适用哪项规定、相关 Q/R/S 页是否可以申请、电子留存及再发布权利仍需由服务方或权利方确认。本轮未提交复制申请。 [东京远程复制政策](https://www.library.metro.tokyo.lg.jp/search/photocopy/remote/index.html) · [NDL 复制版权政策](https://www.ndl.go.jp/en/copy/copyright)
- 国图旧电子版地址在代理连接阶段返回 403，国图公共馆藏入口实收 HTTP 503，两者不能证明发行方永久下架或设定了访问权限。出版方 ISBN 页面返回通用目录，所查目录和电子书入口未列出准确版本。已有复旦简表、版次未明详表和旧 Web 存档索引，仍作为来源线索或摘录。合法途径为核对馆藏实物，或由馆方及出版社按具体卷页确认范围和许可。已核出版方公开发行联系方式，未发起承诺、联系、支付或复制。 [国图馆藏入口](https://find.nlc.cn/) · [出版社公开发行联系](https://www.nlcpress.com/Info.aspx?id=131&FirstId=1) · [既有 Web 追查](../authority_coverage_next/clc_retrieval.json)

## 其他权威发布

- Elsevier 官方公开 ASJC 表重新取得 HTTP 200。与既存当前页及 15181 历史归档逐个核对，334 个唯一四位码均同名、同大类，覆盖五个大类。2024-08-15 是官方页面的更新时间。页内实际链接的 `ASJC1.xlsx` 再次遭代理阶段 CONNECT 403，未核工作簿、生产版编号或生效日。 [官方数字分类表](https://www.elsevier.support/scopus/answer/what-is-the-complete-list-of-asjc-subject-areas-in-scopus)
- GB/T 13745—2009 全套预览分块、两份修改单及 NSFC 2026 的 9 个部与 27 张官方图片已按留存原件核对。ANZSRC 原工作簿封面再次核定为 FoR/SEO 的 2025-10-24 和 ToA/对应表的 2020-06-30，GO 官方 OBO 头部重新核到 `releases/2026-07-26`。同一矩阵保留教育部、OECD、LCC、WoS、OpenAlex、MeSH、EDAM、NCBI Taxonomy 和机构样本各自的公开版本证据或访问快照。 [逐体系定位](scope_matrix.json) · [原件索引](../../../07_evidence/evidence_registry.json)

本轮新增的是官方馆藏、公开复制条款与 ASJC 官方表复核证据。第五版正文仍是 01.09 的必需缺口。另有 ASJC 正式工作簿和生产版信息待核，来源取证结论未替代全量结构化、跨体系映射或关卡决定。

## 复跑

`scope_matrix.json` 保存体系、版本、受理范围及未证条件。`source_observations.json` 保存公开响应的 URL、实际状态、字节哈希、锚点及授权边界。程序读取固定提交的登记，依证据存储清单使用获准可见的留存副本。使用 `--registry-only` 只核索引，可在无外置文件的独立仓库中运行，输出明确记为零份重算。`--source-cache` 可对本次公开响应重新校验并复算实时数字表。存档 verification 使用有授权原件及本次响应缓存的完整模式。

```sh
python -B 11_validation/audit_reports/authority_source_acceptance_next/verify.py
python -B 11_validation/audit_reports/authority_source_acceptance_next/verify.py --registry-only
```
