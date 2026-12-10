# 第 226 条映射的 IPBES Nexus 发行与权利复核

本批以 `03da6c549369b3819bb3fb577b391750a90ea8ac` 为基线，仅核验既有 IPBES Nexus 案例。第 226 条 A00.01.03 ↔ E00.01.03 仍为部分重叠候选，G2 保持开放。 [原科学复核](../../../02_taxonomy/science_review/g2_batch19/README.md)

## 政策摘要与全文

| 交付件 | 正式发行 | 精确公开 PDF | Zenodo 文件清单记录 |
| --- | --- | --- | --- |
| 政策制定者摘要 | v5，2025-06-16，`10.5281/zenodo.15673657` | `EN_SPM_NEXUS ASSESSMENT_ENGLISH_FINAL.pdf` | 14,724,903 字节，`md5:8ac3a8174e655d392621d7eb9a393c54`。 [发行页](https://zenodo.org/records/15673657) · [结构化记录](https://zenodo.org/api/records/15673657) |
| 专题评估全文 | Zenodo v1，记录发行日 2024-09-27，`10.5281/zenodo.13850055` | `IPBES_NEX_FULL REPORT_V2.pdf` | 61,678,983 字节，`md5:55fb132bd68b56efb89058e7ce3714a4`。 [发行页](https://zenodo.org/records/13850055) · [结构化记录](https://zenodo.org/api/records/13850055) |

两条精确文件路由匿名 HEAD 均返回 200，`Content-Length` 与清单一致。MD5 为 Zenodo 声明，本批没有下载文件计算摘要。全文文件名中的 `V2` 与 Zenodo 公开发行页的 `v1` 属于不同元数据字段。2024-09-27 是全文存档登记的发行日，正文的审批或定稿沿革未核验。 [摘要文件路由](https://zenodo.org/api/records/15673657/files/EN_SPM_NEXUS%20ASSESSMENT_ENGLISH_FINAL.pdf/content) · [全文文件路由](https://zenodo.org/api/records/13850055/files/IPBES_NEX_FULL%20REPORT_V2.pdf/content)

摘要存档单独记载 IPBES 全会于 2024 年 12 月批准政策摘要，并推荐以 **IPBES（2024）** 引用概念 DOI `10.5281/zenodo.13850289`。要定位本批检查的分发，使用 v5 的精确 DOI。下表合并 Zenodo 发行页的版次标签和 API 发行日期，并核对了 DataCite `HasVersion` 关系。 [摘要 v5 记录](https://zenodo.org/api/records/15673657) · [版本清单](https://zenodo.org/api/records/15673657/versions) · [概念 DOI](https://api.datacite.org/dois/10.5281/zenodo.13850289)

| 摘要版次 | 记录发行日 | 精确 DOI |
| --- | --- | --- |
| v1 | 2024-12-16 | `10.5281/zenodo.13850290` |
| v2 | 2025-03-13 | `10.5281/zenodo.15017206` |
| v3 | 2025-03-25 | `10.5281/zenodo.15082544` |
| v4 | 2025-06-12 | `10.5281/zenodo.15646553` |
| v5 | 2025-06-16 | `10.5281/zenodo.15673657` |

DataCite 记录全文版本 DOI `10.5281/zenodo.13850055` 对摘要概念 DOI `10.5281/zenodo.13850289` 的 `HasPart`。因此可追溯同一评估的全文与摘要两种交付。全文内部是否收录 v5 摘要原件、两处摘要是否逐字一致、各版间的具体修订内容仍未核验。 [全文关系登记](https://api.datacite.org/dois/10.5281/zenodo.13850055)

Zenodo 和 DataCite 对两件报告均登记 **CC BY 4.0 International**。许可文本允许分享原件和改编件，分享时须依适用条件署名，保留有关通知，标明修改并提供许可文本或链接。第三方素材的单独再使用权本批未查。IPBES 项目站返回 403，版次、许可和交付关系改用 IPBES 在 Zenodo 的存档与 DataCite 原登记定位。 [IPBES 项目站](https://www.ipbes.net/nexus-assessment) · [摘要权利登记](https://api.datacite.org/dois/10.5281/zenodo.15673657) · [全文权利登记](https://api.datacite.org/dois/10.5281/zenodo.13850055) · [正式许可文本](https://creativecommons.org/licenses/by/4.0/legalcode.en)

## 对第 226 条映射的影响

发行证据把政策摘要和全报告固定为有明确组成关系的科学综合候选。本批未读取报告载荷。现有证据仍缺少按具体结论核实 A/E 两轨各自覆盖的一级领域，以及分拆后能否靠既有引用恢复综合判断。待补证需要结论定位、各自机制与适用范围的出处、两轨一级映射，以及分拆恢复的结果。 [原科学判据](../../../02_taxonomy/science_review/g2_batch19/README.md)

## 记录与复跑

- `source_receipts.json` 保存最终 18 次固定请求的时间、地址、响应和公有元数据的 SHA‑256。17 次返回 200，IPBES 项目站返回 403。两次文件级请求均为 HEAD，未请求 PDF 正文。
- `review.json` 保存结构化身份、版本、文件分发、权利和关卡状态。`verification.json` 保存 9 组检查结果，其中包含把概念 DOI 换成 v5、把全文的文件名 `V2` 当正式发行、错误字节数和虚构文件摘要的四个负例。
- `collect.py` 只对地址清单中的发布元数据执行 GET，对精确文件路由执行 HEAD，可用于重新获取回执。`verify.py` 离线检查固定快照中的主张。

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch20/verify.py | cmp - 11_validation/audit_reports/g2_asset_identity_batch20/verification.json
```
