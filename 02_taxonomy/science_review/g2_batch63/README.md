# DREQ-0190 的直接繁殖物候状态与派生时点

固定基线 `0bc80a715e31709b5e26daa6e50b83fb62ab3d00`。新增证据足以将「已定义个体或斑块在实际观察日的繁殖阶段状态」这一限定范围送独立科学审查。开始、峰值、结束和该发行的缺值编码仍待证，正式类型准入保持原状态。 [前轮准入预核](../../../11_validation/audit_reports/g2_macro_type_admission_screen_next/README.md) · [逐项判定](review.json)

| 固定发行或正式说明 | 本批核定的范围 |
| --- | --- |
| NEON `DP1.10055.001`，RELEASE-2026，`10.48443/p75s-7p48` | 固定 DOI 描述原位繁殖物候，明确按实际观察日、物候阶段及个体或斑块记录状态和强度。登记发行日为 2026 年 1 月 22 日，产品 API 另列 2026 年 1 月 23 日 UTC 的生成时刻，分别保留。 [固定发行](https://api.datacite.org/dois/10.48443/p75s-7p48) · [产品文档目录](https://data.neonscience.org/api/v0/products/DP1.10055.001) |
| NEON 官方植物物候指南 vF、vG | 指南对直接状态、个体标识和观察序列有明确说明，并举出 `yes`、`no`、`uncertain` 状态及缺报、重复。vF 是发行前的指南，vG 是发行后修订。指南支持术语和粒度，发行记录没有绑定其专用字段字典。开放的果实及成熟果实观察选项也不能证明每个对象均覆盖这些阶段。 [vF](https://data.neonscience.org/api/v0/documents/NEON_phenology_userGuide_vF) · [vG](https://data.neonscience.org/api/v0/documents/NEON_phenology_userGuide_vG) |
| 独立长期自然繁殖物候发布 `10.5281/zenodo.13892251` | DOI 登记为数据集，明列长期自然开花与结果的重复观测，`IsVersionOf` 另指集合 DOI。目录未证其逐条状态语义、确切出版日或版号。Zenodo 页面和 API 均返回 403，使用正式登记题录。许可字段的 CC BY-SA 与说明文字中的非商业要求分别保留，未据此推断复用许可。 [独立发行](https://api.datacite.org/dois/10.5281/zenodo.13892251) |

当日明确的阴性、观察者记录的不确定、缺行和未调查需要分别保留。首次阳性只能确认该阶段在该观察日已被检测到。若另有可比的前次阴性，可审查是否支持派生区间，仍需说明重复阶段和缺测。峰值或结束的计算规则单独审查。第 52 条的 A05.01.02 与 E01.07.03.02 继续保留原方向及候选条件。 [状态与派生判断用例](review.json)

五项正式元数据与文档、八处指南原文定位和九个合成案例通过复跑。未读取任何实际物候记录或科学数据文件。G2 保持开放。 [证据回执](source_receipts.json) · [验收回执](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch63/verify.py | cmp - 02_taxonomy/science_review/g2_batch63/verification.json
```

使用 `--response-dir` 可核验原响应的哈希与指南文字，该模式依赖 `pdftotext`。
