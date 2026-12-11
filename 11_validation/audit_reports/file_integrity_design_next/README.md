# 11.10 · 数据文件完整性检查机制

接受经独立核对的文件参考清单，明确记录资产 ID、发行版 ID、对象 ID、预期长度和 SHA-256。核验端对已经依法获准并落地的指定对象按字节流同时计数和计算摘要。核对每一项并保存机器结果。载荷清单保持每个对象唯一；派生文件的输入输出按发行版和摘要链接。 [BagIt 文件清单](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1.3) · [FIPS 180-4 原发布](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf) · [来源及获取回执](source_receipts.json)

| 状态 | 处置 |
| --- | --- |
| 字节与摘要均与清单相符 | 登记该发行及对象的实测长度和摘要，供后续复跑与引用。 |
| 同名错版、内容或长度不符 | 记录期待值和实际读数，在重新核准该对象前保持未通过。 |
| 缺发行身份、缺 SHA-256 或本地对象不可读 | 分别登记待证原因。下载文件、确立期望摘要、确认语义与使用权依各自证据开展。 |

WorldCover 的既有预检只读取版本题录和分发响应头，长度和 ETag 保留为元数据。实际文件摘要在按权限取得并读取该对象后登记。派生活动引用的源发行与摘要另由 P11-Q07 谱系检查核对。 [分发预检](../../asset_pilot_precheck/README.md) · [谱系检查](../../quality_preflight_next/README.md)

八项合成用例已通过，包括相同长度错内容、声明长度不符、缺少摘要或发行身份、非法摘要格式及对象不可读。另从 CLI 验证一个已知摘要的合成文件。读取的真实研究资产为零。 [合成复验](verification.json) · [CLI 回执](cli_smoke.json)

```bash
python -B 11_validation/audit_reports/file_integrity_design_next/verify.py
python -B 11_validation/audit_reports/file_integrity_design_next/verify.py --file FILE --manifest EXPECTED.json
```

验收 11.10 的机制设计和局部可执行校验。后续在试点逐个核对正式分发及证据，按 G3 与阶段 11 的质量标准登记真实结果。
