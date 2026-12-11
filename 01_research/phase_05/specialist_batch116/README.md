# Phase 05 第116批专业证据复核

固定基线为 `cdf9c8bc75c4097ffa8ed8006f4ef73cc32f549e`，选题依据第115批待证队列。本批核验 DREQ-0130，继续待证。累计限定补证维持 314/449 项，余 135 项。正式数据类型准入为零，G2 开放。

**DREQ-0130**　Cornell Lab 的两份现场观察说明确区分壳外破壳和出壳完成。原文提供叙述中的日历和观察区间。项目空白记录表把访问时间、可见状态和首次出壳日期作为独立字段。另有原作者章节验证野外宏观事件的实际观察与时段。相较第96批的整株物候近邻，本批核到真实可见阶段，但仍缺同一对象两项阶段分别具有独立日期或观察窗的可复核记录。原拟议拆分继续保留。 [公开野外观察一](https://www.allaboutbirds.org/cams/three-hatchlings-arrive-for-the-cornell-hawks-in-2025/) · [公开野外观察二](https://www.allaboutbirds.org/cams/barred-owls-hatch-two-fuzzy-owlets-in-2025/) · [观察字段](https://nestwatch.org/wp-content/uploads/2014/07/DataSheet_2014715.pdf) · [原作者章节摘要](https://digitalcommons.unl.edu/usgsnpwrc/255/)

`adjudications.psv` 保存原始 ID、观察单位、纳排和缺口。 `evidence_receipts.json` 保存固定队列、原文定位、响应字节和哈希。 `retrieval_notes.json` 保存实际访问阻塞。 `verification.json` 和 `scope_reconciliation.json` 保存批内和跨批复验。本批只核观察者公开的正文与字段说明，未获取观察影像、个体记录或位置。

从仓库根目录执行以下命令。具备本次缓存时，向第一条追加 `--source-cache /tmp/ai4s-b116` 可校验响应字节和原文锚点，此模式需 `pdftotext`。动态网页重新获取时哈希可能变化。

```sh
python -B 01_research/phase_05/specialist_batch116/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 116
```
