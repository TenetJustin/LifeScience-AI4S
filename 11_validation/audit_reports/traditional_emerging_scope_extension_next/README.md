# 14.02 专业方向覆盖扩展

固定基线 `9d5ff69bb835a343acfa7d506a5ed16bd2fafc14`，候选版本 `m1-draft.1`。定点查 ANZSRC 的三个专业方向，并分别判断现有 A/E 节点可容纳的内容、专项发现入口及精确权威引用。三个代码已收录于 Phase 01，以下覆盖发现来自本轮对照现行 A/E 树和权威关系表。[Phase 01 规范表](../../../01_research/classification_standards/normalized/nodes.jsonl.gz) · [逐项审查](review.json)

| 官方科目及原表 | A/E 覆盖与判据 |
| --- | --- |
| **300601 饮料化学与饮料感官科学**，Table 3 C69/D69 | 原表在下一行 C70/D70 另列一般食品化学与感官。当前两轨的成分和感官叶可以按照实际饮料研究结果给出入口，未找到独立饮料节点名或别名。上轮同级审查看的是主要交付与观察单位，本次新增对象主题在标准中的显式并列。项目可后续试行限定参见，现有内容叶不直接等同于该对象科目。 |
| **300606 食品可持续性**，Table 3 C74/D74 | 该科目位于 3006 食品科学。未找到 A/E 对应专项节点名或别名。两个食品包装与储藏入口、两个农业生产系统入口仅能解释相邻环节。需要定位实际食品范围及独立全链条或特定阶段的主要结果，才能判断项目覆盖。 |
| **300207 农业系统分析与建模**，Table 3 C31/D31 | 该科目位于 3002 农业、土地和农场管理。A08.04.03 与 E04.05.02 有生产系统内容入口，目前保留的 ANZSRC 节点家族引用为 3004。两轨另有通用建模主题，后续按实际交付复核农业问题与方法性能。当前可证的是有更精确的相关科目候选，尚不能把整个 300207 判为双轨等价或替换原引用。 |

Table 4 D16/E16 给出食品科学父组描述，并将人类营养列入 3210。D12/E12 给出农业管理组的范围，自然环境公园管理、土壤科学及农业用水管理分别进入 4104、4106 和 3099。Table 3 的三个科目只列标题及代码，在本次所查原表中未取得各科目独立定义。保留父组排除范围与项目解释的区别。三个代码在所查 M1 节点引用和权威审计中均无精确匹配，尚未改写分类或新增权威映射。[ABS 官方机器工作簿](https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx) · [本轮原表回执](authority_receipt.json)

## 执行和复跑

官方工作簿的 Contents A2/A4 确认分类版本 2020 与 2025 年 10 月 24 日的工作簿发布日期。实际获取返回 HTTP 200，SHA-256 与 Phase 01 注册相同。两种回放已通过。离线模式检查固定的逐行记录、父子边和 M1 覆盖状态，联网模式重新验证工作簿的字节摘要、坐标及所选原表排除项。9 个合成例检验了相邻主题、父组排除或待证条件。没有检索或下载真实科学资产。14.02 继续部分完成，G2 保持开放。[原始来源捕获脚本](capture_authority.py) · [离线结果](verification.json) · [原表复跑结果](live_replay.json)

```bash
set -o pipefail
python -B 11_validation/audit_reports/traditional_emerging_scope_extension_next/verify.py \
  | cmp - 11_validation/audit_reports/traditional_emerging_scope_extension_next/verification.json
python -B 11_validation/audit_reports/traditional_emerging_scope_extension_next/verify.py --live-original \
  | cmp - 11_validation/audit_reports/traditional_emerging_scope_extension_next/live_replay.json
```
