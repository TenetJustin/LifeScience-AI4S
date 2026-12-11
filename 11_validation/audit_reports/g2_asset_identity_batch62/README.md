# M1-SCI-03 · EDI HF003 v37 的公开访问与许可证据

基于 `259425eca2ebca0a92549eccad01e071161d861f`，复核 DREQ-0190 已登记的 Harvard Forest HF003 v37。范围限于固定版次、公开访问证据和发布者权利用语。已有物候日期与状态的科学判定维持。 [前轮独立科学审查](../phenology_dual_track_independent_next/README.md) · [本轮结构化裁定](review.json)

## 已核实的访问和权利

- Harvard 发布方档案明确引用 **HF003 v.37** 与 EDI DOI `10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91`。档案标注 CC0 1.0，要求适当致谢，并请告知创建者、强烈建议咨询。DataCite 记录的发行字段仅为 **2024**，结构化版本与许可字段为空。2024-02-16 14:27:33 UTC 是 DOI 注册时刻，不能补作精确发行日。 [Harvard 原档](https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003) · [DataCite 登记](https://api.datacite.org/dois/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91)
- DOI 严格 HEAD 返回 302 至正式包 `knb-lter-hfr.3.37` 的 EDI 入口。该页返回 200，返回的页面中没有包号或该档题名。出版社所链精确 PASTA EML 返回 403，DataONE 的系统元数据与解析端点分别返回 503。EDI 政策更新于 2026-04-01，明确数据提供者可为具体包设置访问控制，应在包元数据说明，受限数据不会与 DataONE 共享。当前这些 HTTP 状态无法确认该包是否要求授权、处于禁运或可匿名下载。 [EDI DOI 落地点](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-hfr.3.37) · [EDI 数据政策](https://edirepository.org/about/edi-policy#data-policy) · [回执](source_receipts.json)
- Harvard 原档中的 `hf003-02-daily.csv` 链接经严格 HEAD 返回 302。对目标单独请求 HEAD 得到 200、13,969 字节，Last-Modified 为 2024-02-10。该入口 URL 无固定版号。仅确认 Harvard 渠道这个文件入口返回有效响应头，无法证明它与 EDI v37 包内组件内容相同，也不能据此确认其他对象的可达性。 [Harvard 发行目录](https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003) · [实测 HEAD 回执](source_receipts.json)

## 实际执行和复跑

2026-12-11 北京时间，10 条固定请求中有 5 次 HTTP 200、两次 302、一次 403、两次 503。初探的 Harvard 文件 HEAD 使用 CSV 接受头时返回 406，用通用接受头的严格 HEAD 获得响应元数据。未请求科学文件正文、记录、位置或方法，未联系发布者。正式准入、G2 与 G3 维持开放。 [回执](source_receipts.json) · [验证结果](verification.json)

在仓库根目录执行。第一条可重查当前站点，后两条离线回放固定回执。 [取证程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch62/collect.py > /tmp/hf003_batch62_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch62/verify.py > /tmp/hf003_batch62_verify.json
cmp /tmp/hf003_batch62_verify.json 11_validation/audit_reports/g2_asset_identity_batch62/verification.json
```
