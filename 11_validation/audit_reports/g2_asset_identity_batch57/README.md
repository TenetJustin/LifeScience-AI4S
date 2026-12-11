# M1-SCI-03 · 四腔心脏虚拟队列的出版与发行边界

基于 `8dc4b1e912f1f9304b4b19dfe83c52b6430af6e4`，复核 P03-24 历史候选 v2。原来的 PLOS 数据可用性说明已把论文与公开 Zenodo 数据 DOI 关联。本轮补核出版登记中的独立组成、具体分发记录的版本字段以及相关软件的仓库发行入口。 [既有论文与数据绑定](../g2_asset_identity_next/README.md) · [已核派生软件](../g2_asset_identity_batch13/README.md) · [本轮结构化裁定](review.json)

## 分别确认论文、数据记录与软件

- **论文。** PLOS 的公开出版者索引将 `10.1371/journal.pone.0235145` 记为 2020-06-26 的 Research Article。PubMed DOI 精确查询得到 PMID `32589679`。Crossref 给正式发表版本登记 CC BY 4.0，并以 `has-part` 注册 8 个图、4 个表和 9 个论文附属 DOI。当前 Crossref 关系未把这些对象登记为队列发行，也未登记文章替代或更新。未请求附属对象或文章正文。 [PLOS 题录入口](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0235145) · [Crossref 论文题录](https://api.crossref.org/works/10.1371/journal.pone.0235145) · [PubMed 题录](https://pubmed.ncbi.nlm.nih.gov/32589679/)
- **数据来源。** `10.5281/zenodo.3890034` 公开记录发布于 2020-06-11，类型 Dataset，登记 CC BY 4.0。Zenodo 元数据列 24 个归档附件，当前版本列表只列此记录。记录的 `revision=2`，Zenodo 和 DataCite 的发行版本字段均为空。DataCite 概念 DOI `10.5281/zenodo.3890033` 指到该唯一数据发行。限定题名的 DataCite 数据集检索也只命中这一组概念和发行记录。历史 v2 的正式绑定保持未知。 [数据发行](https://zenodo.org/api/records/3890034) · [版本清单](https://zenodo.org/api/records/3890034/versions) · [概念登记](https://api.datacite.org/dois/10.5281/zenodo.3890033)
- **相关软件。** heArt 项目 API 明确标记 MIT，本轮 GitHub Releases 列表返回 200 和空列表。既有 Zenodo 派生软件发行继续以其各自的 DOI 和条款登记。原队列的数据许可证和科学发行版本仍独立核验。 [heArt 官方仓库题录](https://api.github.com/repos/msucompbiolab/heArt) · [既有派生软件记录](../g2_asset_identity_batch13/review.json)

## 实际执行与尚缺条件

2026-12-11 北京时间定点请求 12 次，11 次 HTTP 200 和 1 次 HTTP 403。KCL 旧候选入口的匿名 HEAD 返回 403，无法确认其条目。Crossref 的前五条预印本筛查未出现同题记录，检索范围仅限当前 API 返回。PLOS 发布者与 PubMed 的题录替代来源已收到。没有下载数据、模型、软件、论文正文或附录，也未记录坐标、参数和方法。原 v2 仍需原发行方的精确绑定，A/E 正式首选留空，G2 和 G3 保持开放。 [来源回执](source_receipts.json) · [实跑验证](verification.json)

在仓库根目录运行。第一条重取公开题录，在线状态及哈希可能变化。后两条使用已存回执和固定 Git 基线离线验证。 [取证程序](collect.py) · [离线核验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch57/collect.py > /tmp/cardiac_batch57_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch57/verify.py > /tmp/cardiac_batch57_verify.json
cmp /tmp/cardiac_batch57_verify.json 11_validation/audit_reports/g2_asset_identity_batch57/verification.json
```
