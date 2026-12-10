# G2 独立科学复核 · 第 203 条生态、政策与物质统计边界

固定基线 `522949b5f52a1d10c98dbf1425697962caf42350`。第 203 条连接 A09.06.01 与 E05.04.02。历史研究基线为部分重叠，M1 现存方向为「A 较窄」候选。本批只取得安全的边界反例，建议保留两份原记录及待审状态。实际研究证据尚不足以独立确认较窄关系，因此没有提交字段改写。

| 来源 | 已核直接交付 | 支持范围 |
| --- | --- | --- |
| 树木多样性的天然更新，2022 年 11 月 14 日线上出版，2023 年 1 月 2 日卷期日期 | 作者观察天然恢复中的树木多样性并使用参照森林进行比较 | 支持第 100 条自然更新范围。恢复状态的比较是生态结果。现有题录无法证明第 203 条的独立性能。 [出版者登记原摘要](https://api.crossref.org/works/10.1098/rstb.2021.0069) |
| 2021 年美国国家湿地状态评估 | EPA 结果页定位一个调查周期，页面末次更新为 2026 年 11 月 10 日 | 状态结果应按调查目的解释。恢复过程、恢复目标达成及管理结果各需匹配证据。具体底层数据文件待核。 [EPA 原页](https://www.epa.gov/national-aquatic-resource-surveys/national-wetland-condition-assessment-2021-results) |
| EPA 以 2018 年为统计参考期的全国材料和废弃物流结果 | 公开统计说明固体材料总量及流向，工艺级绩效及独立系统单位未从该发布得到证据 | 作为物质统计对照。页面分别于 2025 年 12 月 19 日和 2026 年 1 月 22 日更新，证据中的统计基年仍是 2018 年。 [正式报告说明](https://www.epa.gov/facts-and-figures-about-materials-waste-and-recycling/advancing-sustainable-materials-management) · [全国统计概览](https://www.epa.gov/facts-and-figures-about-materials-waste-and-recycling/national-overview-facts-and-figures-materials) |
| 昆明—蒙特利尔全球生物多样性框架目标 2 | 公约正式发布的恢复目标与指标框架，挂接 COP15 第 15/4 号决定 | 可供研究目标和政策参见。实施、生态结果与目标达成都需要独立测量。 [正式目标](https://www.cbd.int/gbf/targets/2) · [框架说明](https://www.cbd.int/gbf) |

第 100 条的自然恢复交付与第 203 条的工程效果候选构成两个不同研究对象。第 204 条与第 203 条指向同一 E 叶，说明 E 的组合范围需要逐项复判。第 43 批的 A09、E05 局部排除继续作为候选参照。两条线索仍需独立资产证据才能核实包含关系。

四种抽象集合回放分别示范严格包含、相同、部分重叠和不相交均可能满足相同的排除观测。需要安全、固定发行的共同正例、E 侧额外边界证据及对 A 侧反例的检查，才可推进范围改判。项目保持 G2 开放。

## 执行与复跑

复跑 4 个实证边界、7 个合成用例及 4 种抽象集合对照。保存 6 份成功原证响应。Royal Society 的原出版入口返回 403，使用正常公开的出版注册及作者摘要进行同 DOI 取证。研究数据文件、地点、个体及工程方法材料均未获取。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 实际获取状态、原文定位、版本和 SHA-256 |
| `review.json` | 四个实证、固定候选关系、合成回放及待证项 |
| `proposed_edits.json` | 持续待证关系及空补丁决策 |
| `verify.py` | 固定 Git 提交和本批证据离线复跑 |
| `verification.json` | 实际运行回执 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch47/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch47/verification.json
```

核验过程中另用 `--response-dir` 对照已取得响应的字节与哈希。
