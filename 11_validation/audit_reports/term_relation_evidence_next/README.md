# 03.08 公共术语与 A/E 名称关系补证

项目基线固定为 `6a01d284fbcc287932370aaa5b96f341f60da774`。定点核对四组自然生态和化石史相关术语。两个中英术语关系可在同一公约内确认，另两组分别说明双轨英文同名和科学记录与学科领域的关联。03.08 仍建议部分完成，G2 保持开放。[逐项裁定](term_relations.json) · [访问记录](source_receipts.json) · [原页核验回执](source_capture_verification.json)

| 样本 | 文献能证明的关系 | A/E 使用边界 |
| --- | --- | --- |
| 生物多样性 / `biological diversity` | 《生物多样性公约》第 2 条的中英文术语定义覆盖种内、种间和生态系统多样性。第 42 条确认两种文本均为作准文本。英文第 8 PDF 页、中文第 3 PDF 页可定位术语。 | `A06.01.03` / `E02.01.01.03` 讨论清查与物种特征。公约双语词形可用作核心对象的主题检索。英文短式 `biodiversity` 与整个节点的词条关系仍按各自证据审查。 [英文公约](https://www.cbd.int/doc/legal/cbd-en.pdf) · [中文公约](https://www.cbd.int/doc/legal/cbd-zh.pdf) |
| 生态系统 / `ecosystem` | 同一公约第 2 条分别定义由生物群落与其非生物环境相互作用形成的功能单位；英文第 8 PDF 页和中文第 4 PDF 页可回查。 | `A06.04` / `E02.03.01` 的首选名涉及环境生物学或环境过程。公约给出研究对象的同概念词形，节点含有进一步的科学角色和纳排边界。 [英文公约](https://www.cbd.int/doc/legal/cbd-en.pdf) · [中文公约](https://www.cbd.int/doc/legal/cbd-zh.pdf) |
| `Landscape and spatial ecology` | 固定提交内 `A06.04.04` / `E02.03.01.04` 使用同一英文首选名。IALE 的正式学科说明涉及景观内部和景观之间的变异、时空尺度及景观异质性的成因和后果。 | `landscape ecology` 可帮助定位相关科学内容。现有证据未确认 IALE 术语和项目两个节点具有完全相同外延。两轨检索均保留；第 98 条独立复核的局部条件继续适用。 [IALE 定义](https://www.landscape-ecology.org/About-IALE) · [第 98 条复核](../../../02_taxonomy/science_review/g2_batch21/README.md) |
| `fossil occurrence` / `paleobiology` | PBDB Data Service v1.2 给定化石出现的记录级对象。Smithsonian 的公开说明覆盖多类群古生物研究。化石出现记录可以作为该领域的证据。 | `A06.02.01` / `E02.01.02.01` 还包括生命起源，出现记录仅支持地质时间中的生物历史部分。本轮记录相关关系，不增加同义词或正式主分类。 [PBDB 文档](https://paleobiodb.org/data1.2/occs/list_doc.html) · [Smithsonian 研究范围](https://naturalhistory.si.edu/research/paleobiology) · [第 85 条复核](../../../02_taxonomy/science_review/g2_batch29/README.md) |

9 次定点页面请求有 6 次 HTTP 200、2 次 403 和 1 次 404。成功结果中，5 个来源提供了 9 处术语或作准文本摘句，IALE 首页用于定位 About 页面。原回执保存版本或版本未说明的状态、访问 UTC 时间、URL、字节数、SHA-256 和出处。两处 403 和一处 404 保留为实际访问结果，未用于术语裁定。公约 PDF、教学网页和科学数据载荷均未复制到仓库。[来源证据和阻塞](source_receipts.json)

已用原始响应实际核实全部 6 份成功响应的字节与 SHA-256，逐处匹配 9 条摘句的原 PDF 页或网页正文。审查将公约范围内的中英词形、项目首选名同形和相关科学证据分开。新增等价术语只限上述公约语言对照，没有新增 A/E 树同义关系。03.08 仍缺全量候选词条级来源与范围裁决。[先前全量别名审查](../taxonomy_alias_acceptance_next/README.md)

## 复跑

从仓库根目录使用 Python 3 和固定 Git 提交执行离线检查。该检查复核回执摘句摘要、术语关系和固定候选节点。可另用原响应回放核查原件字节及出处，原件回放需 `pdftotext`。

```bash
set -o pipefail
audit_dir=11_validation/audit_reports/term_relation_evidence_next
python -B "$audit_dir/verify.py" | cmp "$audit_dir/verification.json" -
python -B "$audit_dir/verify.py" --capture-dir "$captured_responses" \
  | cmp "$audit_dir/source_capture_verification.json" -
```

原响应文件名为 `source_receipts.json` 的 `id` 加 `.body`。本轮原响应仅在临时执行空间读取。若日后根据官方链接重新取证，应先核对摘要，响应有变化时以新获取回执登记。[脚本](verify.py) · [离线回执](verification.json)
