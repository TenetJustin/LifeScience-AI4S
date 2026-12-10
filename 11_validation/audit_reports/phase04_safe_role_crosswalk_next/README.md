# Phase 04.15 统计与生态字段的数据用途

固定基线 `a7c91780fdef17815ab50d9ad371e945faea3957`。六组公开资料中逐项核对 21 个属性或字段组，分别标记作者或发布者证明的角色、仅可发现或对照的资料、实际制品、独立标签和用途权利。建议 04.15 部分完成。[字段映射和原证](evidence.json)

| 案例与资料 | 有原证的字段用途 | 制品、标签与转换范围 |
| --- | --- | --- |
| **Salish Sea 冠层变化。** 作者报告摘要评价及 v1 归档。 | 年度冠层与床面积是统计结果变量，CoralTemp v3.1 衍生温度属于作者使用的协变量。OISST 有自己的发布，只在这里作比较候选。 | v1 归档有 CC BY 4.0 声明。底层 DNR 条款、代码许可、逐记录配对及再发布转换适用性待证。较弱统计关联没有独立评价 AI 模型。 [作者论文](https://doi.org/10.1371/journal.pone.0336574) · [归档 v1](https://doi.org/10.5281/zenodo.14537845) |
| **USGS 河流研究与 NEON。** 区分论文的输入、产出和诊断章节。 | 溶解氧浓度及水温是作者说明的模型输入。过程率是模型估计，模型诊断用于描述拟合。另版 NEON 水质记录仅有同题材候选证据。 | USGS 实际文件清单与权利待核，未证明直接过程率或独立标签。NEON 目录和发布页的 CC0 与 CC BY 4.0 声明各保留来源，实际取得副本和具体转换许可待证。 [USGS 作者 Data Records](https://www.nature.com/articles/sdata2018292#Sec13) · [NEON 固定版](https://doi.org/10.48443/03mj-t174) |
| **HRS-HCAP 人群汇总。** 公开论文与机构勘误。 | 2016 早期波次的分类及抽样权重有历史统计分析证据，公开成果为加权人群估计。后发文档和代码登记只提供版本与来源说明。 | 早期精确版本未确认。后发文件、发布日期、代码 MIT 声明均无法提供训练、独立评测或早期数据转换权利。未获取任何人群个体记录。 [论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9593315/) · [发布方勘误，第 3 页](https://hrsdata.isr.umich.edu/sites/default/files/documentation/data-descriptions/1684418934/HRS-HCAP-Summary-Cognitive-Functional-Measures-Data-Documentation%20Report.pdf) |
| **GEDI L4B v2.1。** 公开集合与粒度记录。 | 抽样观测和 L4A 模型预测进入栅格估计。L4B 的地上生物量密度与均值标准误分别记录为估计产物和不确定性。 | 粒度目录能查文件声明、大小和摘要，未按实物核哈希。标准误不提供独立测量结果。获取、转换及再使用需按实际制品查证。 [版本 DOI](https://doi.org/10.3334/ORNLDAAC/2299) · [NASA CMR 集合](https://cmr.earthdata.nasa.gov/search/collections.umm_json?doi=10.3334%2FORNLDAAC%2F2299) |
| **Forest Landscape Integrity Index。** 公开方法与数据入口。 | 原文列观测压力、估计压力与森林连通性损失作为合成输入。完整性指数是衍生的景观结构结果。 | 作者发行未绑定原始栅格版本，只核到公开论文、地图服务和访问表单。没有提交表单。解释指数不能代证独立生态过程标签和使用权限。 [方法原文](https://www.nature.com/articles/s41467-020-19493-3) · [发布方访问说明](https://www.forestlandscapeintegrity.com/download-data) |
| **TreeSatAI 模型比较。** 论文与公开发行。 | 航空、雷达、光学林分图块是作者说明的模型输入，按林分及标签年份建立监督与基准参考。树种类别和比较指标保留各自的模型产出角色。 | v1.0.1 证明发布身份。具体训练和测试成员、训练交集、独立标签以及变换后的分发权仍待证。 [论文](https://essd.copernicus.org/articles/15/681/2023/) · [固定发行](https://doi.org/10.5281/zenodo.6780578) |

这六例支持沿用传统观察、统计汇总和派生结果的学科类型。需要补足的证据集中在同版字段与实际用途、转换后制品是否同一、统计与独立标签的采样范围，以及权利是否覆盖对应来源、版本、组件、行为和派生分发。没有据本批改写 A/E 分类或建立正式数据类型。拟合或统计关联只按论文所述用途解释，研究发布元数据与实际运行分别计数。

## 复跑

十二条固定回执、二十七处定位及两条既有访问阻塞复跑通过。本轮定点取得两份公开论文，均 HTTP 200，通过字节数、SHA-256 和八处内容核验。另有二十二条合成用例通过，覆盖近邻变量被当作实入、许可沿代码仓库向数据转移、模型诊断或标准误误认成独立标签，以及只有目录条目时不能确认实际制品。实际数据、训练和评测载荷未获取，未批准用途及关卡。[离线回执](verification.json) · [当次文档回执](source_snapshot_replay.json) · [执行日志](EXECUTION.md)

```sh
set -o pipefail
audit=11_validation/audit_reports/phase04_safe_role_crosswalk_next
python -B "$audit/verify.py" | cmp - "$audit/verification.json"
python -B "$audit/verify.py" --source-cache /tmp | cmp - "$audit/source_snapshot_replay.json"
```

首条命令需要固定 Git 提交及 Python；第二条需要留存的两份公开文档快照。临时快照不随成果发布，来源、哈希及取得时点见证据索引。
