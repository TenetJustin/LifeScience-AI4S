# Phase 05 第32批 · 包装品质对照与历史筛查档案

固定基线为 `03da6c549369b3819bb3fb577b391750a90ea8ac`。本批复核第30批仍待证的两项需求，保留历史记录、原始 DREQ、类型处置和候选身份。新增一项重点范围证据，一项继续待证。

| 候选 | 原证和可核范围 |
| --- | --- |
| **DREQ-0689，A14 包装、储藏与品质配对** | **取得限定范围证据。** 同一普通西葫芦花原研究的分组、感官评价与结果图直接支持包装组、已观察时窗和感官品质之间的组级关联。图4和图6报告分组结果，支持真实观测范围，单包装轨迹、连续现场储藏记录和逐评审结果仍未核实。作者说明研究数据可另行索取。 [出版方全文 §2.1、§2.3、图4、图6](https://www.mdpi.com/2077-0472/12/11/1818) |
| **DREQ-0556，A10 文献选择与反馈历史** | **继续待证。** Zenodo 真实发布一份非模拟文献审核项目文件，公共 API 确认文件名、字节数和仓储声明校验值。现行工具的字段字典区分反馈标签、决定时点与按状态分段的导出顺序。未取得旧档版本内字段字典和同一运行的逐事件选择—反馈对照。 [Zenodo 出版说明](https://zenodo.org/records/16895430) · [对象与文件索引](https://zenodo.org/api/records/16895430) · [导出字段说明](https://asreview.readthedocs.io/en/latest/lab/progress.html) · [项目说明](https://asreview.readthedocs.io/en/latest/lab/manage.html) |

## 执行与复验

- [逐项表](adjudications.psv) 保存观测和评价单位、上下文、收录和排除、实际资产程度和未证范围。[证据回执](evidence_receipts.json) 包含 5 份实读来源、10 处定位，及精确的 Zenodo 文件级发布信息。文件校验值是仓储声明。各回执中的 SHA-256 校验的是读取到的网页或 API 响应。
- [访问日志](retrieval_notes.json) 保存 21 次替代或未采信请求，包括 HTTP 429、404、超时、无命中和另一个受限发布。未请求受限资料，未访问审计原文件。
- 在仓库根目录运行 `python -B 01_research/phase_05/specialist_batch32/verify.py` 复验 [独立结果](verification.json)。各来源的原始响应按 `SOURCE_ID.fetch` 保存后可加 `--source-cache 原文件目录` 核验哈希。运行 `python -B 09_scripts/phase05/verify_scope_batches.py --through 32` 可复算 [跨批结果](scope_reconciliation.json)，累计补证 207 项，尚缺 242 项。
- 本批只依据已经公开的分组结果、发布说明、字段字典及文件索引。未保存食品制备、储藏控制的可操作参数，未下载科研载荷或执行筛查工具。正式准入零项，G2 待审。
