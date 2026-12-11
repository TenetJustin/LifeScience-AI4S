# E04.05 农业资源与可持续生产二级范围复核

固定基线为 `a2e57102682b81c0a940c65307bc0b5bb85c890a`，候选版本为 `m1-draft.1`。本轮沿 E04.05.01 的农业环境与资源过程，审查哪些实证属于更具体的农业水分资源结果。维持 E04.05 的二级开放边界和第 176–178 条现行关系。第 178 条农场系统优化及 A08.01／E04.02 的生产性状没有重审。[现行分类候选](../../../02_taxonomy/m1/candidate_nodes.json) · [机器范围与裁决](review.json)

| 官方可定位来源 | 实际角色与范围 |
| --- | --- |
| **USDA NASS 2023 Irrigation and Water Management Survey** | 官方固定调查目录明确列出表 7 的按来源施用水量估计。目录另列按灌溉面积统计，同系列的统计量应按各自口径交付。该题录支持把明确指向农业活动的用水估计作为 E04.05.01.01 的局部候选。2023 为调查参照期及资料名称，表同时列 2018；本轮未核确切发行日期、单条测量和附件内容。用水估计不提供生产优化或可持续性实效的结论。[USDA 目录及指定表名](https://www.nass.usda.gov/publications/agcensus/2022/online-resources/farm-and-ranch-irrigation-survey) |
| **NOAA 2023 年全球气候回顾** | 固定文章于 2024-01-12 发布，交付 2023 年陆海地表温度的全球汇总描述。该资料可供农业研究作为气候输入，来源没有确认任何农业用水、农田生态或生产响应。发布时间、覆盖期、文章类型和底层数据发布分别记录。[NOAA 官方文章](https://www.noaa.gov/news/2023-was-worlds-warmest-year-on-record-by-far) |

以实际主要科学结果判定范围。行政政策、资金方案和活动记录提供治理背景，不能从行政启动推断目标有效。未经验证的适用性说明继续待证。以通用方法性能为主的研究走方法边界。自然生态或纯气候结果即便被引用，也保留其独立角色。若同一固定发行确有多个实质主要结果且组件未能独立定位，保持竞争。以上相邻边界以合成例复核，未据此宣称有实证政策评价。[角色及影子例](review.json)

## 执行和未决

USDA 与 NOAA 两个官方入口经实际访问定位。NCEI 的备用年度入口虽返回 HTTP 200，所获公开页面未给出能核定范围的正文标记。USGS 旁证入口为 403，未证日期的 USDA 新闻路由为 404，两者均未用于科学裁决。NOAA 首次标题探针漏了标题中的定冠词，旧回执保留，修正后用发表日和地表温度说明交叉定位。只读网页题录，未下载数据、报告表值或实际科学文件。2 个公开案例和 15 个影子案例通过离线复跑。实际农业生态的响应、政策有效性、独立发行和权限仍待证。现行分类和 G2 保留原状态。[官方回执](source_receipts.json) · [初始定位回执](initial_marker_receipt.json) · [定点来源程序](capture_scope.py) · [实际验证](verification.json)

在仓库根目录运行以下命令。

```bash
set -o pipefail
python -B 11_validation/audit_reports/level_two_agricultural_systems_next/verify.py \
  | cmp - 11_validation/audit_reports/level_two_agricultural_systems_next/verification.json
```
