# 数据集真实性及来源可信度 · 11.03

以 `8a3453d` 为基线补齐 Phase 11 P11-Q05 的真实性与来源设计。逐对象核查发行、责任主体、文件一致性和主张来源。权利、科学质量、方法偏差和真实性分别记录。 [原质量研究](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

| 证据维度 | 可追溯验收规则 |
| --- | --- |
| 固定对象 | 保存原发布方、登记机构、命名空间、精确发行、时间或快照、数据和元数据的资产范围。核对发行与集合关系、不变引用以及双来源是否真相互独立。 |
| 责任主体 | 责任方需有发行、发布登记、原始文档或可追溯委托证据。出版物与聚合方提供补充信息。存储库认证用于核对治理责任和流程，不直接填补科学内容或实际发行缺证。 |
| 实际文件 | 区分发布者登记的文件身份、HEAD 观测、清单摘要与真实文件复算。使用同发行同文件的权威校验值验证一致性，冲突进入复核。 |
| 主张来源 | 将可援引主张定位到实体、生产活动、责任人及使用依据。加工摘要需要明确的来源数据、版本和变化。标签或产品说明可证明其声明的来源及范围，科学真实性另有样本级设计、观察和反例验证。 |

CoreTrustSeal 2026–2028 的 R07 要求记录数字对象来源、版本、变化与身份；R14 涉及存储和完整性。W3C PROV-O 提供归属、派生和生成事件表达。GO FAIR 的 R1.2 要求详细溯源。项目不从仓储认证、商业声誉或引用量折算总分，强项不能抵消未定位或冲突的版本、范围与来源。 [CoreTrustSeal 固定发行](https://doi.org/10.5281/zenodo.17660463) · [PROV-O](https://www.w3.org/TR/2013/REC-prov-o-20130430/) · [FAIR R1.2](https://www.go-fair.org/fair-principles/r1-2-metadata-associated-detailed-provenance/)

实际对照用 WorldCover 2021 v200 与 GHCN-Daily。WorldCover 能确认固定版 v200、确切 DOI 和上级概念 DOI。GHCN 的 DOI 登记题名为 Version 3，版本字段为空，NCEI README 本次标为 3.35，并要求注明所用的小版本和访问日期。二者的文件内容、实际研究样本、观测质量和下游使用条件各有独立验收。 [WorldCover DOI 登记](https://api.datacite.org/dois/10.5281/zenodo.7254221) · [GHCN DOI 登记](https://api.datacite.org/dois/10.7289/V5D21VHZ) · [GHCN 说明](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt)

本批六份正式文档或登记 HTTP 200，另记一处旧入口 HTTP 404 及可回查的版本化替代入口。十项合成例覆盖同大小错摘要、无样本相关证据、标题相同、认证与版本错用，以及发行证据冲突。阶段验收为标准设计和规则复跑，真实资产准入未发生。 [原证与回执](source_receipts.json) · [验证结果](verification.json)

```sh
python -B 11_validation/audit_reports/source_authenticity_next/verify.py | cmp - 11_validation/audit_reports/source_authenticity_next/verification.json
```
