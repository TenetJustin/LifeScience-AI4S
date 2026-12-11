# DREQ-0234 的已发布群落矩阵与待证行轴

固定基线 `0765a5bda7bf9f3e4c4cf4e519b07991f1e30b52`。此前已有独立证据确认事件内物种计数。本批新增一份可独立定位的矩阵组件，核查其发布身份、自然观察背景及与父数据集的关系。 [第 59 批事件级复核](../g2_batch59/README.md)

Dryad 父数据集 `10.5061/dryad.nc95n` 的固定 v1 为 2016 年 9 月 27 日发布。版本清单列出一份工作簿，出版者描述为物种丰度矩阵及相关环境变量。组件另有 DOI `10.5061/dryad.nc95n/1`，登记为 DataFile，登记大类为 Other，并通过 `IsPartOf` 指向父数据集。它是已经交付且可单独定位的矩阵组件。组件没有可核的独立版本或单独数据集发布身份。论文 DOI 为 `10.1111/btp.12421`，另有 2017 年 2 月 23 日的线上登记日期。研究摘要确认蝶类群落来自自然观察。 [Dryad 固定版本](https://datadryad.org/api/v2/versions/13369) · [原始组件清单](https://datadryad.org/api/v2/versions/13369/files) · [组件 DOI 登记](https://api.datacite.org/dois/10.5061/dryad.nc95n/1) · [出版者提交摘要](https://api.crossref.org/works/10.1111/btp.12421)

可定位的矩阵交付补齐了一项出版物证据，不能据此确定行轴。现有题录未说明一行对应单次调查、跨次合并还是其他汇总单位，也未证明适用分母、重复处理或零值与缺失状态的语义。跨事件可比矩阵仍待查直接的行键和口径说明。A06.03.02／E02.02.01.02 保留候选，第 89–91 条原关系保持原值。 [证据判断与边界](review.json)

六项原始元数据和六个合成场景通过复跑。出版落地摘要页返回 403，使用出版者提交给 Crossref 的摘要。回执保存实取元数据的 SHA-256。出版者另有工作簿文件大小与 MD5 声明，未下载文件比对，所以不把这两个属性标为独立核验。DREQ-0234 尚未正式准入，G2 开放。 [来源回执](source_receipts.json) · [验证结果](verification.json)

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch60/verify.py | cmp - 02_taxonomy/science_review/g2_batch60/verification.json
```
