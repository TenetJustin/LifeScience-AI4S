# A12.04 二级编目边界的局部复核

固定基线为 `ba93acc0241adab029fa39d63a191a3f1f374402`，候选版本为 `m1-draft.1`。现行定义及排除字段只在原节点核对并保留。既有节点审计标独立科学评审待签核，S12 仍为候选边界处理。原来的三个权威锚点及第 92–94 条映射只核标识与历史条件，不从相关主题引用推导专业验收。[原节点](../../../02_taxonomy/m1/candidate_nodes.json) · [S12 记录](../../../02_taxonomy/m1/conflict_review.json) · [局部判定](review.json)

| 官方可定位交付 | 已核的编目边界 |
| --- | --- |
| NEON 陆鸟点计数 RELEASE-2025 | 公共 DOI 登记确认特定发行，内容是野外陆鸟点计数观察。该交付可沿既有宏观生态观察入口查找，群落研究用途或 E 轨的相近主题位置不足以把该发行推入 A12.04。本轮不能核定其未检事件、未抽查观察范围或其他主题。 [官方 DOI 登记](https://api.datacite.org/dois/10.48443/3nka-yg96) · [既有观察范围复核](../../../02_taxonomy/science_review/g2_batch23/review.json) |
| USDA NASS 2024 作物产量年报 | 官方目录定位 2025-01-10 期次，系列说明包含收获面积、单产和生产等统计。其已核主要对象是直接农业生产汇总。共同出现的环境或生产背景不能替代其他科学观察，维持现有生产统计入口。 [固定期次](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) · [官方系列说明](https://esmis.nal.usda.gov/publication/crop-production-annual-summary) |

两项实证只支撑拒绝把已确认外域资产误编进 A12.04。单凭同一主题词、场景或相邻节点也不能推断跨轨分类应当等价。引用背景、已知混合主要结果、未定位资产和无法确认交付角色分别保留。关于 A12.04 的正面科学范围、真实独立发行及交叉映射仍待，未申请关卡接受。[候选映射](../../../02_taxonomy/m1/crosswalk.json) · [证据及影子反例](review.json)

## 复跑

直接访问三个已知公开元数据入口，均返回 200，保存响应时间及 SHA-256。2 个公开对照及 10 个影子案例通过离线复跑。未读取科学载荷或专门操作资料，正面资产范围、正式映射及 G2 均继续待审。[来源回执](source_receipts.json) · [获取程序](capture_scope.py) · [核验输出](verification.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/level_two_a12_04_next/verify.py \
  | cmp - 11_validation/audit_reports/level_two_a12_04_next/verification.json
```
