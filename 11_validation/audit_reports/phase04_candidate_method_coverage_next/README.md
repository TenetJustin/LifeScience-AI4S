# Phase 04.14 卫星云与云影掩膜的评价范围

固定基线 `a2e57102682b81c0a940c65307bc0b5bb85c890a`。核对 KappaMask L2A 在 Sentinel-2 质量标注中的原研究、外部 CloudSEN12 对照和各自的数据发行。研究问题是区分清晰像元、云与云影，以界定后续遥感分析的可用观测。建议 04.14 维持部分完成。[证据索引](evidence.json)

| 公开原证 | 可确认的结果与适用范围 |
| --- | --- |
| **KappaMask 发表论文。** | 作者报告单列产品级测试。原摘要的 total Dice 为 L2A 80%、L1C 76%，标签范围包括清晰、云影、半透明云及云。论文关联的 KappaZeta 掩膜数据为 Zenodo v1。实际测试成员、影像及逐项评测权重未核。 [原论文](https://www.mdpi.com/2072-4292/13/20/4100) · [固定掩膜发行](https://doi.org/10.5281/zenodo.5095024) |
| **CloudSEN12 对 KappaMask L2A 的发表比较。** | 论文说明比较用测试集的 975 个图块。第一种合并口径把厚云与薄云视作云，把清晰和云影视作非云；另一口径把云影列入无效观测。作者报告 L2A 的 PA high 由 65.25% 降至 57.66%。PA high 的分母是图块，统计生产者准确度超过 0.9 的图块占比。与原论文 Dice 的计量口径分别保存。 [外部论文](https://www.nature.com/articles/s41597-022-01878-2) · [对照数据 V1](https://doi.org/10.57760/sciencedb.06669) |
| **同名模型变体的归属。** | 两篇论文都标识 KappaMask L2A。外部作者描述 KappaZeta 掩膜与另一 Sentinel-2 云掩膜目录的训练来源，未提供当前能追溯到原研究的精确成员和权重。L2A 可定位预处理级别及名义变体，准确制品和同版运行待证。原论文链接的发布方比较页面本轮 404，未核到固定模型卡。 [原论文比较入口](https://kappazeta.ee/cloudcomparison) · [CloudSEN12 方法及评价](https://www.nature.com/articles/s41597-022-01878-2) |

两篇论文的 Crossref 署名归一后，原论文 14 位与外部比较 18 位无同名重合。外部论文的不同类别合并、原研究的测试集及复查所需的软件或模型版本各自留证。此次未证明权重同版、研究之间的训练交集、具体标注者独立性或同设置复现。 [KappaMask 论文登记](https://api.crossref.org/works/10.3390/rs13204100) · [CloudSEN12 论文登记](https://api.crossref.org/works/10.1038/s41597-022-01878-2)

KappaZeta 掩膜 v1 的 DataCite 权利记录为 CC BY 4.0，CloudSEN12 V1 为 CC BY-NC 4.0，CloudSEN12 论文为 CC BY 4.0。实际用途需按资产发行、组件和使用方式审核。本批没有核定转发或模型使用的授权。 [KappaZeta 数据权利](https://api.datacite.org/dois/10.5281/zenodo.5095024) · [CloudSEN12 数据权利](https://api.datacite.org/dois/10.57760/sciencedb.06669) · [论文权利](https://www.nature.com/articles/s41597-022-01878-2)

## 复跑

六份公开响应的 SHA-256 及二十六处定位、作者名单对账和十四项合成条件均通过。合成反例覆盖名义等级误作固定权重、不同指标或类别口径错配、分母不同、参考缺失、用论文许可代数据及真实运行未证。未获取代码、模型、科学载荷、位置或实际运行。 [离线回执](verification.json) · [来源字节回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_candidate_method_coverage_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

文档快照仅保留在临时缓存。重新取得的网页如发生变化，按来源版本另存回执。
