# 14.05 果园用地与森林范围同级复核

固定基线为 `e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef`，候选版本为 `m1-draft.1`。定点核对 A08.02 与 A08.08、E04.02 与 E04.03 的同级范围，重点是树木覆盖、主要土地用途与统计结果之间的关系。此轮保留第 163、171 条历史条件，局部结果也供 14.01 科学覆盖复审。[候选节点](../../../02_taxonomy/m1/candidate_nodes.json) · [范围证据和案例](review.json)

FAO FRA 2025 的《Terms and Definitions》原件 PDF 第 9 页说明森林排除以农业用途为主的土地，明列农业生产体系中的果树栽培地。第 15 页在自身定义条件下将此类树木列入「Other land with tree cover」范围。相同树冠和树种可以出现在不同用途土地。面积统计先按该发布的土地口径定位，用途字段和统计产出再按项目范围审查。[FAO 术语原件 PDF](https://openknowledge.fao.org/server/api/core/bitstreams/a6e225da-4a31-4e06-818d-ca3aeadfd635/content)

| 两份实际发布 | 局部可证的角色 |
| --- | --- |
| **USDA 2022 Census of Agriculture，Volume 1 Chapter 1，Table 37** | 全国卷原目录的表题为 *Specified Fruits and Nuts by Acres: 2022 and 2017*，直接描述指定果品和坚果的农业面积。该目录可支持对应的园艺发现范围，未从表名认定每个作物都是果树，也没有把面积当作森林测量。[USDA 官方卷及表题](https://www.nass.usda.gov/publications/agcensus/2022/full-report/volume-1-chapter-1-us) |
| **FAO Global Forest Resources Assessment 2025，cd6709en** | 正式数字报告的森林范围与变化部分将森林面积与其他具有树木覆盖的土地分别列出。这一发布可定位森林清查统计范围，尚未对土地用途逐项解读。面积、林木产量及自然生态结果应各用独立证据。[FAO 正式数字报告](https://openknowledge.fao.org/server/api/core/bitstreams/2dee6e93-1988-4659-aa89-30dd20b43b15/content/cd6709en.html) |

这项证据支持区分以园艺利用为主的面积与林地统计的局部边界，避免只按树木对象把研究放进同一个分类。园艺与林木生产是否可独立归属，仍须核实际主要结果及固定发行；两个实质主要结果并列且未证明可按组件分开时保留竞争。FAO 的土地分类与项目的研究主题分类各自保留，未提交整组等价或正式归类。[影子案例和限制](review.json)

## 执行与复跑

三个主证来源返回 HTTP 200，两个 FAO 公共页面入口返回 403。原术语及数字报告的可用镜像与此前登记的 SHA-256 一致。保留语句和报告目录的精确网址、PDF 页码和哈希。2 个实际发布范围与 10 个合成反例经离线复跑，未下载表值、科学文件或精细地理信息。14.05 保持部分完成，G2 开放。[原始回执](source_receipts.json) · [定点获取程序](capture_scope.py) · [复跑输出](verification.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/discipline_sibling_scope_next/verify.py \
  | cmp - 11_validation/audit_reports/discipline_sibling_scope_next/verification.json
```
