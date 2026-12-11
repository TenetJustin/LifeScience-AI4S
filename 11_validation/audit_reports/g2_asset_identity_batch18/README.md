# M1-SCI-03 · OpenBiodiv 与 KnowWhereGraph 的确切发布

以 `84eaf727bad9cda65232a0d6c3aee89d8f3a2bd4` 为基线，为第 224 条映射的两个已有压力案例补核事实图谱身份。物理文件尚未导入，也未检验其中的关系边和可拆分性。 [既有映射与证据缺口](../../../02_taxonomy/science_review/g2_batch17/README.md) · [本轮判定](review.json)

## OpenBiodiv-LOD

期刊文章《Infrastructure and Population of the OpenBiodiv Biodiversity Knowledge Graph》的官方 XML 在 **Web location (URIs)** 中明确标示下载 DOI `10.5281/zenodo.5283207`。Zenodo 与 DataCite 均登记 **Version 0.0.3**、2021-08-27 发行、CC BY 4.0。发布者说明这是 **2021-08-23** 的图谱快照，文件为 `openbiodiv_v3.nq.gz`，是 gzip 压缩的 RDF N-Quads。匿名 HEAD 返回 HTTP 200、6,034,680,237 字节，与文件清单一致。登记 MD5 保留为来源声明，本次未下载计算。 [原论文 XML](https://bdj.pensoft.net/article/67671/download/xml/) · [明确图谱发行](https://zenodo.org/api/records/5283207) · [DataCite](https://api.datacite.org/dois/10.5281/zenodo.5283207)

DataCite 登记该记录对 DOI `10.5281/zenodo.3763429` 的 `IsNewVersionOf` 边；前一版登记为 0.0.1。前后记录分别通过自身的概念 DOI 管理，直接版本关系可跨这两个概念记录追查。作者论文在 Zenodo 的记录 5545403 只列期刊 PDF，以文章 DOI 标识；尝试把仓储编号解释成 Zenodo DOI 返回 404。既有 OpenBiodiv-O 本体和 FAIRsharing 条目继续各自登记。 [正式前版登记](https://api.datacite.org/dois/10.5281/zenodo.3763429) · [论文保存记录](https://zenodo.org/api/records/5545403) · [既有本体和目录证据](../../../02_taxonomy/science_review/g2_batch17/README.md)

公开说明支持生物多样性文献、分类身份及来源联系的事实图谱边界。没有读取并测试固定版中哪些事实跨两个一级领域，也没有做拆分对照，因此第 224 条保留条件候选。

## KnowWhereGraph Seed Graph Repository

Figshare 确认 **2025-02-14** 发布的版本 1 及 DOI `10.6084/m9.figshare.28422698.v1`，只列一个归档 `kwg-seed-graph-master.zip`，登记 187,192,514 字节及 MD5。Figshare 许可证字段为空；同一版本 DOI 与不带版本后缀的登记在 DataCite 均明确 CC BY 4.0。本轮按来源分别记录。匿名文件端点 HEAD 返回 302，未跟随，未确认实际文件长度或内容。 [Figshare 固定版本](https://api.figshare.com/v2/articles/28422698/versions/1) · [DataCite 权利登记](https://api.datacite.org/dois/10.6084/m9.figshare.28422698.v1) · [不带版本后缀的 DOI 登记](https://api.datacite.org/dois/10.6084/m9.figshare.28422698)

Crossref 另核到了 KnowWhereGraph 的研究论文身份，静态登记中没有证据把该论文的具体事实边、生产图版本和种子仓库归档视作同一个发行。实际跨域关系、拆分后是否损失和生产图库身份继续开放。 [Crossref 论文题录](https://api.crossref.org/works/10.1609/aimag.v43i1.19120) · [既有映射试验](../../../02_taxonomy/science_review/g2_batch17/review.json)

## 实际复验

2026-12-11 北京时间 02 时执行 13 条正式请求，11 次 HTTP 200，1 次 HTTP 302 和 1 次 HTTP 404。标题精确搜索未命中 OpenBiodiv-LOD，随后依期刊 XML 所列 DOI 获取正确发行。7 项离线检查通过。未获取 ZIP 或 RDF 数据载荷，未进行正式准入或批准 G2。 [原证回执](source_receipts.json) · [离线结果](verification.json)

```bash
python -B 11_validation/audit_reports/g2_asset_identity_batch18/collect.py
python -B 11_validation/audit_reports/g2_asset_identity_batch18/verify.py
```
