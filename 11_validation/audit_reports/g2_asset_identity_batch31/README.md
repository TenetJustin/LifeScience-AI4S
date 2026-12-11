# 灰雁群体起飞与叫声研究补充资料的发行复核

固定基线为 `cfc24599b84f6bec5853e3972e0f240607a267dd`。本批核对第 34 批已登记的两件资料。第 62 条的群体动作事件候选与第 64 条的发声研究主题候选均保留。两件归档的文件身份和许可分别登记，G2 继续开放。 [第 34 批原报告](../../../02_taxonomy/science_review/g2_batch34/README.md)

## 叫声研究补充发行 v2

Figshare 版本 2 的精确 DOI 为 `10.6084/m9.figshare.34014629.v2`，仓储发行日为 2026-10-13。该版 DataCite 将非版本 DOI `10.6084/m9.figshare.34014629` 记为 `IsIdenticalTo`，并以 `IsSupplementTo` 关联期刊论文 `10.1080/09524622.2026.2731373`。Figshare 也在原始 `references` 字段列出该论文。两处均为此补充发行登记 **CC BY 4.0**。 [Figshare 精确版次](https://api.figshare.com/v2/articles/34014629/versions/2) · [DataCite 关系与许可](https://api.datacite.org/dois/10.6084/m9.figshare.34014629.v2)

发布者的公开外层文件清单仅列一件 `tbio_a_2731373_sm3179.docx`，对象 ID 为 `69424655`，声明类型为 `application/vnd.openxmlformats-officedocument.wordprocessingml.document`，登记为 307,464 字节，仓储 MD5 为 `ec03883f1e17c030456eacffde90b608`。此记录的文件名与声明媒体类型都指向 Word 文档。匿名 HEAD 返回 302 至对象存储，本批未跟随。公开外层清单没有单列音频；DOCX 内部是否嵌入音频、其他站点是否另有已发布声学资料及文件实际摘要均未核实。 [原始文件清单](https://api.figshare.com/v2/articles/34014629/versions/2) · [分发回执](source_receipts.json)

## 群体起飞归档 v6

Zenodo 正式发行 `10.5281/zenodo.17691992` 为 **6**，登记发行日 2025-11-23，是概念 DOI `10.5281/zenodo.15107001` 所归集的一版。系列另登记发行 `10.5281/zenodo.21831138`，日期 2026-08-07，旧绑定仍保留 v6。v6 清单有 13 件，`Flight_masterfile.csv` 和 `README.txt` 分别登记 193,677 与 9,975 字节；后者匿名 HEAD 返回 200，响应长度与清单一致。视频组件只核计数，本批未保存文件名或观察细节。 [v6 原发布](https://zenodo.org/records/17691992) · [版本清单](https://zenodo.org/api/records/17691992/versions) · [实际响应头](source_receipts.json)

v6 的 Zenodo 与 DataCite 精确记录均写 **CC BY-ND 4.0**，概念 DOI 的当次登记写 CC BY 4.0。适用授权按所使用的精确发行定位。BY-ND 原文允许按适用条件分享许可材料，共享改编件不在该许可授予的权利内。相关预印本 `10.64898/2026.10.26.761644` 题录以自然发生的群体起飞尝试为研究主题。该预印本与 2025 年 v6 归档的精确文件对应仍待证。 [v6 权利登记](https://api.datacite.org/dois/10.5281/zenodo.17691992) · [概念 DOI 登记](https://api.datacite.org/dois/10.5281/zenodo.15107001) · [CC BY-ND 4.0 原文](https://creativecommons.org/licenses/by-nd/4.0/legalcode.en) · [预印本题录](https://api.crossref.org/works/10.64898/2026.10.26.761644)

## 第 34 批范围对账

| 原口径 | 本批建议补充的口径 |
| --- | --- |
| 「独立出版物提供发声个体身份及沟通研究。本批没有假设与起飞归档共享个体、现场观察或文件。研究主结果支持第 64 条候选。」 | 论文研究发声个体身份与沟通。Figshare 补充发行 **v2** 的公开外层清单仅列一件 Word DOCX，未单列音频文件。保留第 64 条的研究主题候选；DOCX 内嵌内容及其与群体起飞归档的个体、观察和文件对应均待证。 |
| 「正式核到单独的第2版声音研究归档。」 | 已核到叫声研究的第 2 版 Word 补充发行，官方公开外层清单仅列一个 DOCX。 |

原句已从固定 Git 基线复核，表中保留前后口径。研究内容、正式论文与可取得的档案组件粒度各自保留证据。当前核验不支持把补充发行计为已确认的独立录音数据资产，也不支持两件灰雁资料来自同一观察或个体。 [原报告](../../../02_taxonomy/science_review/g2_batch34/README.md) · [原执行回执](../../../02_taxonomy/science_review/g2_batch34/source_receipts.json) · [结构化对账](review.json)

## 执行与离线复验

固定复跑 13 次公开题录与分发请求，12 次返回 200，一次返回 302。未获取 DOCX、CSV、视频或其他科学载荷，未保存敏感观察地点、时空条件或视频文件名。`verification.json` 记录 8 组离线检查及四个负例，覆盖把概念许可套入精确版次、把补充文档计为独立音频、推断 DOCX 内含内容和推定共享个体或资料。 [公开回执](source_receipts.json) · [实际验证](verification.json)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch31/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch31/verification.json
```
