# Phase 04.15 LoveDA 空间划分、外推与发行资格

固定基线 `a7e434fe8f1184a7651a98f993ca2a2826a3c628`。核对 LoveDA 的正式 NeurIPS 论文、作者预印本 v6 和具体数据发布，区分论文声明的空间划分、实际测试档案、跨域比较和使用权。建议 04.15 部分完成。[结构化证据](evidence.json)

| 项目 | 已证与待证范围 |
| --- | --- |
| 空间划分 | 两份论文第 4 页均说明，语义分割训练、验证和测试按空间区域划分，其中八个区域用于训练，各集合覆盖城乡。本轮只验证作者对划分规则的描述，未比对实际成员、相邻图块、重复、共同场景或标签。 [正式论文](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/4e732ced3463d06de0ca9a15b6153677-Abstract-round2.html) · [预印本固定 v6](https://arxiv.org/abs/2110.08733v6) |
| 城乡域适应与指标 | 论文分列城市到乡村及反向设置。Oracle 属同域参考上限，Source only 属仅用源域基线，数据和标签可见范围须分别记录。依据两份 PDF 的表 6，两组按原文顺序的 mIoU 是 Oracle 46.79、Source only 31.27，以及 Oracle 45.67、Source only 31.74。mIoU 按类别平均，无法直接解释全新地域或新观测条件的效果。 [正式 PDF 第 4、6、8 页](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/4e732ced3463d06de0ca9a15b6153677-Paper-round2.pdf) · [作者 v6 PDF](https://arxiv.org/pdf/2110.08733v6) |
| 数据发行与测试档案 | 精确发布 DOI `10.5281/zenodo.5706578` 与概念 DOI `10.5281/zenodo.5706577` 均可定位，结构化版本字段为空。作者论文的 arXiv DOI 另存。精确发布的外层清单列 `Train.zip`、`Val.zip`、`Test.zip`，测试包登记 3,126,023,212 字节。未获取测试图像、标签、实际成员或文件内容。 [精确发布](https://doi.org/10.5281/zenodo.5706578) · [外层清单](https://zenodo.org/api/records/5706578) |
| 发行许可表述冲突 | Zenodo 同一记录的结构化 `license` 及 DataCite 权利登记均写 CC BY 4.0。发布人向该记录写入的描述限制学术用途，明确禁止商业用途，括注 CC BY-NC-SA 4.0，并指出上游影像条款。并列登记，具体用途保持待审。 [Zenodo 原记录](https://zenodo.org/records/5706578) · [DataCite 原登记](https://api.datacite.org/dois/10.5281/zenodo.5706578) |

空间验证应绑定实际发行、集合成员、场景和图块的邻近与重叠、目标域使用的具体标签及评价时点。比较域适应时，保留训练可见范围、对照模型的标签角色、实际测试分母与同一指标口径。发布档案身份可支持下一步定位，测试标签的实际获取、外推到其他数据分布及许可冲突仍需额外证据。本轮未执行真实训练、评测或用途批准。

## 复跑

六份核心出版与发行文件均 HTTP 200，实际字节摘要、三十七处原证定位通过。四条辅助定位记录含一次 Crossref 查询未找到匹配的正式出处，后由会议官方目录精确定位。十七个合成用例覆盖空间泄漏、标签角色差异、错误发行、缺实际标签、跨域指标错配及矛盾授权。 [离线回执](verification.json) · [公开文档字节复跑](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_spatial_split_evidence_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

第二条复跑需要 `pdftotext` 和已获取的公开文档快照。未下载任何图像、掩膜、数据压缩包、模型或代码。快照为临时文件，版本、来源、取得时间与摘要见证据索引。
