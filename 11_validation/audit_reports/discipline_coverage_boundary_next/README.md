# 14.01 整体动物与农业科学覆盖预核

固定基线为 `26f466fca40191530dc3278aa56ec75e5f17c841`，候选版本为 `m1-draft.1`。依「检查生命科学学科覆盖完整性」的原任务，定点查三个安全专业科目。复核现有双轨候选父子路径、已查实际交付和仍需验证的科学范围。14.02 既有专项研究保持原状态。本轮不代替全域覆盖或科学验收。[原计划](../../../MASTER_PLAN.md) · [逐项机器审查](review.json)

| 官方科目 | 可定位的 A/E 路径及缺口 |
| --- | --- |
| **310901 动物行为**，ANZSRC Table 3 C207/D207 | 群体飞行 v6 的原登记和先前研究复核支持现行 A04.03 → A04.03.01 和 E01.08.02 → E01.08.02.01 的局部运动主题。3109 父组另明确将初级生产目的的动物研究纳入 3003。一个自然群体运动档案不足以验证整个动物行为科目或两轨等价。[固定 DOI 登记](https://api.datacite.org/dois/10.5281/zenodo.17691992) · [既有档案复核](../../../02_taxonomy/science_review/g2_batch34/review.json) |
| **300306 动物福利**，ANZSRC Table 3 C42/D42 | A08.05.03 与 E04.03.01.02 均在组合生产主题中明确包含福利。对象层覆盖有入口，尚缺能独立定位的实际福利结果。英国动物福利委员会官方职责提供咨询活动的真实反例。具有福利主题的咨询资料，无从证明存在已观测的动物状态。[委员会职责](https://www.gov.uk/government/groups/animal-welfare-committee-awc) |
| **300307 动物生产中的环境研究**，ANZSRC Table 3 C43/D43 | A08.04.02 与 E04.05.01.02 定义明确指向农田环境过程，两轨均另有动物生产父路径。USGS 公页支持畜牧用水为单独的资源统计角色，尚不能证实实际环境响应或强行进入农田过程叶。所查路径仍缺可落实的动物生产环境过程范围；邻接节点可用于发现后续证据。[USGS 畜牧用水说明](https://www.usgs.gov/water-science-school/science/livestock-water-use) |

Phase 01 已记录以上三科目。此次实际回查 ABS 工作簿，同版 SHA-256 与既有登记一致，取 Table 3 的坐标和 Table 4 E30 的部分范围原文。原表不提供三个末级科目的独立定义。现行节点内引用和权威审计均未见这三个准确端点。已有路径、范围或代码遗漏与正式等价分别登记。当前证据不要求合并两套分类、不新建节点。[ABS 原表](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [读表和来源回执](source_receipts.json)

## 实际执行与待核

四个已定位的官方回执分别为标准原表、固定出版登记、公共职责和农业资源说明。Eurobarometer 备用地址返回 200，但没取到能确认主题的正文；WOAH 备用地址返回 403。两者均不充当福利结果正例。离线复跑核对三个科目、相关父子路径、九个范围案例及获取状态。只读元数据和标准表格，未获取科学数据文件、实际记录或地点信息。14.01 仅获得局部预验收，动物福利和动物生产环境的真实科学范围仍待证，G2 开放。[定点取证程序](capture_scoped_evidence.py) · [复跑输出](verification.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/discipline_coverage_boundary_next/verify.py \
  | cmp - 11_validation/audit_reports/discipline_coverage_boundary_next/verification.json
```
