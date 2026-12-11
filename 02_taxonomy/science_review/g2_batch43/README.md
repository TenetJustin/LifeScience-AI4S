# G2 独立科学复核 · A09 与 E05 的局部排除

固定基线 `a7c91780fdef17815ab50d9ad371e945faea3957`。A09 和 E05 的原定义与原排除各有逐字重复。本批仅提出两条局部排除措辞。反例的判据是正式发布所交付的实际科学结果。既有定义和收录范围继续待科学复核，保留前次草案。 [上一轮一级投影](../first_level_scope_third_review_next/README.md)

## 来源与实际反例

| 出版或发行对象 | 实际交付 | 科学边界 |
| --- | --- | --- |
| SciPy 1.0 论文，2020 年 2 月 3 日 | 通用科学计算工具的正式说明 | 独立归属要看实际生命科学用途。此论文提供通用工具参见，含义限已核出版物。 [原出版](https://www.nature.com/articles/s41592-019-0686-2) |
| 普通水物性参考 IAPWS R12-08 与 2009 年论文 | 普通水黏度的物性参考。IAPWS 分别记载 2008 年采纳、2012 年编辑变动及页面所列 2018 年发布日期。NIST 论文发表于 2009 年 4 月 21 日 | 物性本身按非生物参考资料审查。在研究中作为输入时，继续按输入的实际证据角色登记。 [IAPWS 发布页](https://iapws.org/technical-guidance/release/viscosity) · [NIST 原论文记录](https://www.nist.gov/publications/new-international-formulation-viscosity-h2o) |
| AnimalTrack 正式出版 | 用于比较独立动物跟踪方法 | 维持 A10/E06 方法评测候选。动物观察题材属于评测输入背景。 [正式出版](https://link.springer.com/article/10.1007/s11263-022-01711-8) · [已有核验](../g2_batch40/README.md) |
| 自由活动动物的整体现象和野鸟种群趋势 | 一份出版以整体生理为主要问题，另一份发行以野外调查导出的生态指数为主要结果 | 分别沿 A04/E01 与 A06/E02 的直接科学对象审查。 [生理原证](../g2_batch40/README.md) · [生态原证](../g2_batch41/README.md) |

旧版 NIST 单项地址返回研究所首页。实际 HTTP 响应有独立回执，缺稳定单项发布与评测结果，未计为基准案例。已有正式发表的 AnimalTrack 提供独立评测对照。

## 候选文字和复跑

A09 与 E05 的候选条文只涉及三组直接有据的输出：通用工具及独立评测、自然状态观察和普通非生物流体物性。与上述材料合发的组件先核独立身份和主要科学目的。只有背景、工具名称或应用标签的资料继续留在原用途或待证。旧草案涉及的其他边界、全部正向性能子域与两套一级完整范围仍待审。既有 17 个一级研究候选的计数保持，尚有 5 个一级节点待完整科学复核，其中 A09 与 E05 新增局部证据。

本次核验重放两个固定参考案例、三个已有对照和八项合成用例。五份正式来源响应与一份首页误返响应均检查字节及 SHA-256。查证范围限题录、公开摘要及版本历史。G2 保持开放。

| 文件 | 内容 |
| --- | --- |
| `source_receipts.json` | 正式出版来源、各日期口径、首页误返和实际响应 |
| `review.json` | 实际反例、历史对照、合成用例和未决范围 |
| `proposed_edits.json` | 两项局部排除候选、前值及早期草案 |
| `verify.py` | 固定 Git 提交与本批文件的只读复跑 |
| `verification.json` | 实际复跑回执 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch43/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch43/verification.json
```

可通过 `--response-dir` 追加核对已保存的出版页响应。本批没有下载底层数据或技术文档。
