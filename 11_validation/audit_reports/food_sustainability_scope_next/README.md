# 食品可持续性缺口的定点复核

固定基线 `db01baf63706ad4f15d064243b1edd306586d7ed`，候选版本 `m1-draft.1`。ANZSRC 300606 在食品科学组下单列 Food sustainability。原表没有给出该科目的独立定义。本轮查证其中一个可定位子方向，提出「食品损失与浪费」双轨发现候选。该入口供检索和科学复审，两轨现行节点及映射保留。[上一轮原表回执](../traditional_emerging_scope_extension_next/authority_receipt.json) · [本次候选与逐项范围](review.json)

## 两个官方指标的适用范围

| 指标 | 官方文件直接支持的边界 |
| --- | --- |
| **12.3.1(a) Food Loss Index**，FAO，元数据更新 **2025-11-04** | 第 1 页列出指数系列，并区分计算所用损失百分比。第 2 页明确国际口径从生产地采后阶段到零售前，采前损失排除。国家指数可另纳收获损失，需要记录其国家口径。第 3 页明确基期 100 的指数性质，不能用指数作为食品质量、产量或人均浪费量。[UNSD 官方定义](https://unstats.un.org/sdgs/metadata/files/Metadata-12-03-01A.pdf) |
| **12.3.1(b) Food Waste Index**，UNEP，元数据更新 **2024-07-29** | 第 1 页列出人均浪费量系列，范围是零售、餐饮服务及住户的食品和相关不可食部分。第 2 页明确包装不计入相关不可食部分。第 5 页表明指数与基期人均浪费量相关，不能直接将已发布人均量作指数。分部门估计与指数各保留阶段、分母及发布语境。[UNSD 官方定义](https://unstats.un.org/sdgs/metadata/files/Metadata-12-03-01B.pdf) |

## 现行父级及相邻入口

A14 的食品科学可以涵盖部分直接食品损耗研究，现行定义未明确跨部门、跨阶段核算。E04.06 的食品组成、品质和保藏等范围也没有充分支撑整个食品系统评价，其原料生产排除仍需保留。A14.03.03 与 E04.06.03.03 只在实际主要交付是包装或储藏相关的具体科学结果时形成相邻发现入口。两个官方指标提供的是食品损失或浪费汇总的实证定义，可独立定位；单有食品、可持续、农场或包装主题词的材料继续按其实际交付保存。候选覆盖限于食品损失与浪费，其他可持续性议题仍需独立论证。[M1 节点基线](../../../02_taxonomy/m1/candidate_nodes.json) · [分轨覆盖记录](review.json)

## 执行记录和复验

两份 UNSD 元数据原件均返回 HTTP 200，已保存日期、PDF 页码、URL、响应 SHA-256 和 16 个限定范围锚点。尝试 FAO 指标页面和 UNEP 报告落地页均收到 HTTP 403，相关范围使用已取得的 UNSD 版本支持。没有取得统计取值、原始科学资料或任何个体记录。离线复跑包含 15 个合成案例，覆盖国家范围例外、同一门户跨指标记录、标签、未知版本身份及量纲冲突。实际汇总发行的身份、指标单位和条款仍待专门核验。14.02 保持部分完成，G2 开放。[原始获取回执](source_receipts.json) · [获取脚本](capture_indicator_scope.py) · [离线核验输出](verification.json)

在仓库根目录运行以下命令，输出应与保存记录逐字节一致。

```bash
set -o pipefail
python -B 11_validation/audit_reports/food_sustainability_scope_next/verify.py \
  | cmp - 11_validation/audit_reports/food_sustainability_scope_next/verification.json
```
