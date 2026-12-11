# Phase 05 第 101 批 · 预测档案和批次元数据

按基线 `26f466fca40191530dc3278aa56ec75e5f17c841` 复核 DREQ-0634、DREQ-0684、DREQ-0686。三个需求获得明确的元数据原证，仍缺专业实证。

| 原需求 | 已核实的范围 | 剩余证据 |
| --- | --- | --- |
| DREQ-0634 | OECD 正式文件对模型报告和单个预测报告分别定义角色，明确模型版本及适用域。 | 未获取具体适用对象、发布预测及其验证记录。 |
| DREQ-0684 | GS1 EPCIS 2.0.0 区分事件时刻、观测时刻、值的单位及异常角色。已在官方 Schema 中验证独立字段。 | 仍缺有明确科学单位和实际记录的批次时点观察。 |
| DREQ-0686 | GS1 EPCIS 区分转换标识与输入输出关系，GS1 AI 10 对批号有独立定义。 | 仍缺同一真实科学批次中状态和独立质量端点的配对验证。 |

OECD 书目页显示 2023-11-21，HTML 引用字段为 2023-11-20。两者均记录在回执的版本说明中，并以 DOI 和正式报告定位。GS1 两个类别 URL 返回内容相同的通用页面，已用官方固定版本 JSON Schema 替代。获取范围为正式出版物和归档规范。[OECD 正式报告](https://doi.org/10.1787/d96118f6-en) · [GS1 EPCIS 2.0.0](https://ref.gs1.org/standards/epcis/2.0.0/) · [GS1 官方 Schema](https://ref.gs1.org/standards/epcis/2.0.0/epcis-json-schema.json) · [GS1 AI 10](https://ref.gs1.org/ai/10)

- `adjudications.psv` 原 ID、纳排、观测与评价单位、待补条件。
- `evidence_receipts.json` 四个原始来源的版次、访问状态、响应哈希与六处定位。
- `retrieval_notes.json` 两个通用页面与已实测的正式替代路径。
- `verification.json` 批内复验结果。`verify.py` 可附带校验实际取得的 GS1 Schema 的 SHA-256 和选定字段路径。

从仓库根目录运行：

```bash
python 01_research/phase_05/specialist_batch101/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 101
```

本次另用 `--schema-file` 对官方原始 Schema 的响应文件核实了回执哈希和字段路径。新增重点范围补齐 0，正式准入 0，G2 开放。
