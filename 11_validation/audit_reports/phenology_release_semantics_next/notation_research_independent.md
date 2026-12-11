# 06.01 编码对照研究的独立判读

固定项目基线 `50dc4f49e8ec053f9e45ff0ea03edc714ec0faa7`。2026-12-11（北京时间）独立检查主计划及原对照研究。06.01 的任务范围是研究图书分类号和生物分类编码的设计逻辑，任务追踪表没有给本条列前置任务。已有研究对照了中图法简表、国会图书馆分类与索书号、NCBI Taxonomy 标识和显式父边，并复跑六条固定父边。工程回执逐字节比对通过。在这个限定范围内建议验收 06.01。 [已复核研究](../classification_notation_research_next/README.md) · [主计划](../../../MASTER_PLAN.md)

| 官方原证 | 本次补核的设计要点 |
| --- | --- |
| [MARC 21 Classification 084](https://www.loc.gov/marc/classification/cd084.html) | `$a` 为体系码，`$c` 为版次，`$d` 保存来源版次。脱离体系及版次的同一字面编码不足以定位相同概念。 |
| [MARC 21 Classification 153](https://www.loc.gov/marc/classification/cd153.html) | `$a/$c` 与 `$e/$f` 分别记录本号范围与分类层级范围。显式层级可供验证，不能仅从字符串前缀推定。 |
| [MARC 21 Classification 685](https://www.loc.gov/marc/classification/cd685.html) | 历史注记明确区分号码曾空置后复用、同码含义完全改变以及含义局部变化，旧码与当前概念关联需要版本和变更记录。 |
| [NCBI Taxonomy 工件格式](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump_readme.txt) | `nodes.dmp` 分开节点标识和父标识。 `merged.dmp` 与 `delnodes.dmp` 分开记录合并和删除，分类谱系及迁移各有证据角色。 |

四个官方文档实际返回 HTTP 200，访问时间、摘要和定位锚点保存在 [来源回执](notation_source_receipts.json)。原对照研究保留其历史基线和目录覆盖限制。此次验收建议只涵盖比较研究。正式 Phase 06 的命名空间、层级继承规则、编码生成、发布注册和验证仍依赖 Phase 03、05 与 G2 的正式基线，本次未变更注册表、追踪表、正式分类及关卡。 [现行关卡依赖](../../../08_governance/DELIVERY_ROADMAP.md) · [正式发布注册表](../../../04_standards/m1/formal_classification_registry.json)

复跑已继承的对照研究回执。

```bash
set -o pipefail
scope=11_validation/audit_reports/classification_notation_research_next
python -B "$scope/verify.py" | cmp - "$scope/verification.json"
```
