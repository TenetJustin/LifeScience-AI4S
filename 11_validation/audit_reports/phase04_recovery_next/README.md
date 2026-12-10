# Phase 04 历史前缀与独立方法证据

已实际读取项目证据清单登记的外置材料 `GPT-PHASE04`。文件为 39,997 字节和 700 行，SHA-256 与证据注册表逐字节匹配。最后可读位置为 §7.3《科学知识关系与证据》的上下文字段表，最后完整字段为 `Confidence`，末行残留 `| Versio`。既有 API 标记 `truncated=true`，因此 §7.3 的后续正文和完整报告尾部仍待补齐。历史受控原件继续按原存储清单访问。 [历史访问记录](../../../07_evidence/phase_02/chat_access.json) · [外置存储清单](../../../07_evidence/storage_manifest.json)

已留存前缀中可以沿用的项目设计线索包括区分观测与预测、在多模态数据中保留配对、以及给知识关系记录实体、证据、上下文和来源。这些是原研究可见范围。具体模型、数据版本、研究结果和覆盖率仍按对应的原始论文及发布记录复核。 [历史继承说明](../../../12_logs/codex_execution/phase_02/source-inheritance.md)

独立获取 MLCommons《Croissant Format Specification》1.0，官方页面标示 2024-03-01 发布，本次请求返回 HTTP 200。该规范支持为已披露的数据区分发布版本及其文件、记录集合和字段、实际文件定位及哈希、已声明的用途拆分。可作为 Phase 04 模型输入与评测证据表、Phase 12 记录对齐与拆分设计的原始方法依据。模型实际输入、拆分成员和泄漏情况仍需单独验证。 [版本与摘要](https://docs.mlcommons.org/croissant/docs/croissant-spec.html#dataset-versioningcheckpoints) · [结构化记录](https://docs.mlcommons.org/croissant/docs/croissant-spec.html#recordset) · [数据拆分](https://docs.mlcommons.org/croissant/docs/croissant-spec.html#splits)

[取证记录](evidence.json)保存每项来源作用、访问时间、版本、原始内容哈希及锚点。下列命令可再次获取和定位公开规范。出版方更新页面可能改变字节哈希，届时应保存新的取证记录。外置 GPT 前缀需访问原证据存储位置再计算摘要。本次未改变正式任务状态和关卡。

```bash
croissant_snapshot=$(mktemp /tmp/phase04-croissant-source.XXXXXXXX)
curl --fail --silent --show-error --location --max-time 18 \
  --output "$croissant_snapshot" --write-out '%{http_code} %{url_effective}\n' \
  https://docs.mlcommons.org/croissant/docs/croissant-spec.html
sha256sum "$croissant_snapshot"
rg -n 'id="(dataset-versioningcheckpoints|fileobject|recordset|field|splits)"' "$croissant_snapshot"
```
