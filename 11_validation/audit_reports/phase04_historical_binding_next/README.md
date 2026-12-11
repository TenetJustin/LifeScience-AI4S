# Phase 04.14 · Fink 论文历史 BBS 输入的发行核查

固定基线 259425eca2ebca0a92549eccad01e071161d861f。前轮发现 Fink 等的 BBS 比较窗口与引文覆盖期不同。本轮从正式登记确认有覆盖 2016 年的原始点计数发行，并核对前后分析制品。现有原证仍不足以将论文使用的历史结果绑定到确切发行或原表。Phase 04.14 建议维持部分完成。 [既有比较范围](../phase04_independent_observation_next/README.md) · [原论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/)

| 证据 | 已证和待证 |
| --- | --- |
| 论文不同处的日期与引用 | 正文报告 2007–2016 的比较，参考文献列 1966–2015、版本 2.07.2017。正文脚注给的是旧版在线服务入口。致谢明确 John Sauer 提供 BBS 结果，未标注其交付表的归档编号、过滤口径或文件版次。供稿使另有结果来源成为可能，不能据此判定是哪一项。 [原论文正文、引文及致谢](https://pmc.ncbi.nlm.nih.gov/articles/PMC7187145/) |
| 确有 2016 年原计数发行 | USGS DOI 10.5066/F7W0944J 的标题标注 2016.0，Collected 字段为 1966/2016，2017 年发行。DataCite 独立 version 字段为空，标题中的版次照录。该登记对象是调查原始点计数，能覆盖论文的年份；未发现原论文明示使用这项 DOI 或它的逐成员记录。 [2016 点计数正式登记](https://api.datacite.org/dois/10.5066/F7W0944J) |
| 2015 与 2017 分析发行边界 | 公开登记 10.5066/F7C24TNP 是截至 2015 年的分析，题名版本 12.23.2015，与论文参考条目的版本文字不同。10.5066/P9A4OAEH 是截至 2017 年的分析，正式登记明确关联覆盖至 2017 年的点计数 DOI 10.5066/F76972V8。前者不能补上 2016 年，后者的明确关系仅证该发行的来源。 [2015 分析登记](https://api.datacite.org/dois/10.5066/F7C24TNP) · [2017 分析登记](https://api.datacite.org/dois/10.5066/P9A4OAEH) · [2017 点计数登记](https://api.datacite.org/dois/10.5066/F76972V8) |
| 不同登记与国别假设 | 2015.1 点计数 DOI 和另一登记的 1966–2015 点计数标题相近；后者标注 USGS 研究中心为发布方，且描述涵盖美国和加拿大。两登记未提供逐样本等价关系，也未提供某一国别追加 2016 年而被这篇论文采用的证据。1966–2025 的较新分析在 2026 年登记发行，另作为独立对象保存。 [2015.1 点计数登记](https://api.datacite.org/dois/10.5066/F7C53HZN) · [另一 2015 期登记](https://api.datacite.org/dois/10.48689/acb6983f-1ba5-455b-a55b-ab439ce77bf7) · [较新分析登记](https://api.datacite.org/dois/10.5066/P1OSNSFC) |

## 有范围的替代查证

DataCite 的公开分析题名查询返回 10 项，包含终年 2015 和 2017 的分析，当次结果未含终年 2016 的同类题名。这条限定查询不能证明所有旧发行或未单独登记的提交不存在。旧版在线入口和 2016 ScienceBase 元数据接口均返回 HTTP 403。Internet Archive 查到 2017-07-11 和 2018-12-12 的旧页快照索引，读取两个正文均返回 HTTP 503。快照索引中保存的历史状态是档案元数据，不能充当本次正文的读取结果。 [2017 快照索引](https://archive.org/wayback/available?url=https%3A%2F%2Fwww.mbr-pwrc.usgs.gov%2Fbbs%2Fbbs.html&timestamp=20170831) · [2018 快照索引](https://archive.org/wayback/available?url=https%3A%2F%2Fwww.mbr-pwrc.usgs.gov%2Fbbs%2Fbbs.html&timestamp=20180930)

## 复跑

evidence.json 保存 15 份回执，含继承的原论文字节哈希；其中 11 项可访问，4 项获取受阻。fixtures.json 保存 15 项版本、绑定与回档范围断言。source_snapshot_replay.json 保存 15 份哈希和 23 项文档断言。复跑不会读取观测点、逐条计数、原分析表或数据载荷。

    python 11_validation/audit_reports/phase04_historical_binding_next/verify.py

添加 --source-cache /tmp 可用与证据哈希一致的文档缓存重放。
