# Phase 05 候选类型边界复判

固定基线 3a14f5548af42c9dff40655c688a22359dc72e5e。独立重审五个批次的 13 项需求，重新核对 43 处继承原证定位，并获取 6 份机构原始页面或正式登记。6 项支持限定类型边界，2 项仅支持待拆子范围，5 项待证。这个分布用于复判既有研究，未计作新补证。05.13 与 05.15 继续部分完成，正式准入为零。 [逐项裁决](review.json) · [本轮官方回执](source_receipts.json) · [离线验证](verification.json)

整表裁决固定于所述 Git 基线。第 66 批的新证据继续处理 DREQ-0427、DREQ-0607 在此基线下的缺口，保留本页历史判断以便逐项对账。 [第 66 批补证](../../../01_research/phase_05/specialist_batch66/README.md)

| 比较 | 科学范围与适用条件 |
| --- | --- |
| 0604 / 0605 | 同一公开论文支持子实体部位是否发光与采后相对光信号两个观察角色。可用有无或形态描述研究直接表型，仪器强度按自身单位解释。共用论文无法确认有两份独立发行。 [第 62 批原证](../../../01_research/phase_05/specialist_batch62/README.md) |
| 0601 / 0608 | 两件明确不同 DOI 的 PANGAEA 资料分别登记现代海水样本形态与阶段相关丰度。实测倍性和真实个体转换仍待证，作者估计的形态质量保留估计属性。 [现代样本附档](https://doi.org/10.1594/PANGAEA.767576) · [阶段丰度附档](https://doi.org/10.1594/PANGAEA.922933) |
| 0607 / 0622 | 群落光生理比值支持群落层的限定类型边界。类群计数与混合群落信号同时存在，仍缺可验证的同一类群直接功能读数。 [群落正式发行](https://doi.org/10.5281/zenodo.6989253) · [类群归属复核](../../../01_research/phase_05/specialist_batch60/README.md) |
| 0578 / 0587 / 0592 | 卷期原摘要支持同组健康产妇的重复血清观察。实际个人基线和恢复配对、同人的两种组织各自的动态观察仍分别待证。 [1998 正式论文](https://doi.org/10.1111/j.1600-0897.1998.tb00389.x) · [医学复核](../../../01_research/phase_05/specialist_batch63/README.md) |
| 0082 / 0088 | CDC 两个官方周期字典均列体积浓度单位和独立的非检出标志。把代填值纳入真值会改变定义。静息心肌测量的相对比值使用无量纲量，须保留量种、出处和派生依据。 [CDC 旧周期](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/CAFE_G.htm) · [CDC 后续周期](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/CAFE_H.htm) · [心肌证据](../../../01_research/phase_05/specialist_batch65/README.md) |

本轮回取 6 个官方端点并检查原文字段。数据载荷、样本级关联、个人记录与实际分析批次都未获取。登记的 43 个继承定位可通过固定 Git 版本复查。验证脚本检查证据和候选状态的一致性，并用三项合成负例检出将待证项升为类型、将子范围升为整项、移除适用限制。保留每项原需求号和既有处置。 [验证程序](verify.py)

    set -o pipefail
    path=11_validation/audit_reports/phase05_scope_adjudication_next
    python -B "$path/verify.py" | cmp - "$path/verification.json"

在留有同一取证缓存的工作环境追加 --source-cache，脚本还会逐份重核响应字节、摘要与标明的字段。
