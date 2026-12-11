# M1-SCI-03 · 繁殖鸟类调查分析产品的发行日期与输入边界

基于 `6860dccbf508e705a2187e552bc996d23d164296`，复核原 G2 第 54 批已登记的分析产品 `USGS_SPECIES_RESULT_SCOPE`。上一轮确认 DOI、分析范围和登记年份，发行日期与修订号仍空。本轮取得 USGS 发布页标注的实际日期，另行登记 DOI 注册、原观测输入和产品使用权利。 [前轮科学审查](../../../02_taxonomy/science_review/g2_batch54/README.md) · [本轮裁定](review.json)

## 时间、对象和权利

- USGS 正式发布页标注 **2025-12-08**，数据覆盖 1966–2024，引用年份和 DataCite 发行年均为 2025。DataCite DOI `10.5066/P13NU2PR` 的注册时间为 2026-02-03 15:00:11 UTC。该注册记录的独立日期列表和修订版本字段为空。三个时点分别对应覆盖截止、发行和注册，修订号仍待证。 [USGS 发布日期](https://www.usgs.gov/data/north-american-breeding-bird-survey-analysis-results-1966-2024) · [DataCite 登记](https://api.datacite.org/dois/10.5066/p13nu2pr)
- 分析产品的直接交付为分物种的种群变化和丰度估计。USGS 明确指向调查观测输入 `10.5066/P14SNUV4`。DataCite 保留从分析产品指向该输入标识的原登记类型 `IsCitedBy`。科学来源角色以发布方对产品的明确描述为证，登记的引证关系照原值保留。A06.03.01 / E02.02.01.01 仍为候选；群落共存、空间分布和观测值各需独立证据。 [发布方分析说明](https://www.usgs.gov/data/north-american-breeding-bird-survey-analysis-results-1966-2024) · [已有观测输入证据](../../../02_taxonomy/science_review/g2_batch23/source_receipts.json)
- DataCite 对此分析产品登记 CC0 1.0，并列出 XML 和 CSV 作为格式字段。DOI HEAD 返回 302 指向 ScienceBase，对该入口发 HEAD 及其公开元数据查询均返回 403。实际文件清单、文件级权利、载荷字节与摘要都未核。此处的 CC0 仅关联已登记的分析产品。 [登记权利与格式](https://api.datacite.org/dois/10.5066/p13nu2pr) · [精确分发回执](source_receipts.json)

## 实际执行与复跑

2026-12-11 北京时间，固定取证 5 次，成功获取 2 份公开题录，1 个 HEAD 返回 302，ScienceBase 的 2 次访问均返回 403。未获取数据文件、记录位置或分析方法细节，没有接触账户或申请。G2 与 G3 均开放。 [取证回执](source_receipts.json) · [验证结果](verification.json)

以下命令从仓库根目录运行。第一条用于重查同一组公开题录，在线状态与哈希可能发生变化。其余命令离线回放固定记录。 [公开题录取证](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch53/collect.py > /tmp/bbs_analysis_batch53_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch53/verify.py > /tmp/bbs_analysis_batch53_verify.json
cmp /tmp/bbs_analysis_batch53_verify.json 11_validation/audit_reports/g2_asset_identity_batch53/verification.json
```
