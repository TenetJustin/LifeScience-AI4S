# A07 / E03 医学与健康一级边界复核

基线为 07cb124ce765d277cece1598f916a35cef514774。A07 与 E03 的定义和排除此前逐字重复，本次分别提出收录及排除字段，共四项候选修订。以直接科学成果判断适用范围，分别保留患者结局、医疗服务事件和人群指标。预览并列保存目前前值和同位早期草案，后者的动物诊疗、药物性质和无医学主题工业制造边界在本次修订中继续体现。 [原范围审计](../linked_scope_reconciliation_next/README.md) · [候选字段及历史前值](preview.json) · [逐项证据](review.json)

| 观察或产物 | 适用边界 |
| --- | --- |
| 生殖专科结果、人群不孕估计 | 临床研究中的活动和健康结果可进入医学专科。WHO 发行的主要成果是人群患病估计，用于人群路径核对。年龄与患病标签可作背景，归属仍依主要科学问题。 [原临床范围复核](../g2_batch37/README.md) · [WHO 发布](https://www.who.int/publications/i/item/978920068315) |
| 住院事件、死亡统计 | 服务利用、接受服务的人数及登记死亡有不同统计单位。入院事件不能换算为患者人数或疗效，人口死亡统计需要自身分母。 [原服务统计范围复核](../g2_batch35/README.md) |
| 健康受试者自然静息观察 | PhysioNet v1.0.0 的实际交付是正常静息心肺记录与年龄比较的研究材料。按一般生理目的分别审 A04 和 E01，具体研究仍要核验其主要成果。 [固定观测发行](https://physionet.org/content/fantasia/1.0.0/) |
| 治疗物质、影像基准 | 治疗物质成果依 A13 或 E03.04 的候选范围。WHO ATC 是活性物质的分类背景。MedMNIST v2 的评测资产按方法成果审查，独立发行的临床影像和具体临床结果需要自己的身份和主要科学目的。 [WHO ATC](https://www.who.int/tools/atc-ddd-toolkit/atc-classification) · [MedMNIST v2 原文](https://www.nature.com/articles/s41597-022-01721-8) |
| 自然环境与人群暴露 | 纯生态观察走相应生态路径。人群健康指标与实际环境资料的联结要核验共同对象、空间与时间窗口及结果。来源主题接近或同行引用用于定位，仍缺实际关联时保留待证。 [自然过程与观测边界](../g2_batch39/README.md) |

已独立复查四份官方页面、五个继承证据定位和五项外部分类代码。外部分类联系仅作为范围参照。10 个假设用例保留两个无法确定主要成果的情形，另有三个拒绝试例。材料核对到资产身份、资料用途或公开统计级别。基础医学、完整药学与医疗专科仍需逐分支评审。G2 开放，无正式变更或自动转译。 [原始页面回执](source_receipts.json) · [独立验证结果](verification.json)

在仓库根目录复跑。使用本次的缓存追加 --source-cache，可核对响应字节与原文锚点。出版网页的临时查询参数只保存字段名。

    set -o pipefail
    p=02_taxonomy/science_review/health_top_level_boundaries_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
    python -B "$p/verify.py" --preview | cmp - "$p/preview.json"
