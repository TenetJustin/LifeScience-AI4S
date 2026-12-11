# Phase 05 第 65 批临床与人群观察复核

研究基线为 `96996f798fe87b2084173d50d47d2631647c6aa2`，原 DREQ ID 和候选处置均保留。北京时间 2026 年 12 月 11 日实际读取固定发行文档和原论文正文，以报告单位、参照、分母及访问边界为准。核心裁定 2 项通过重点范围补证、1 项仍待证，正式准入 0，G2 开放。

| DREQ | 裁定与依据 |
| --- | --- |
| DREQ-0082 | 两期 CDC NHANES 原始数据字典核实尿样—已知分析物的有单位定量矩阵。一项分析物的结果列和非检出状态列联合解读，不能把代填格当作定量真值。调查周期及分样可定位，单样本实际分析运行或批次未核。 [2011–2012](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/CAFE_G.htm) · [2013–2014](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/CAFE_H.htm) |
| DREQ-0088 | 两项临床原文定位到人局部心肌实测谱信号形成的相对能量状态指标。静息观测和无量纲比值为当前研究边界，未经验证的绝对 ATP 浓度、能量通量及跨组织比较排除。 [Metabolism 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC3142285/) · [European Heart Journal 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC5201143/) |
| DREQ-0556 | 临床图像回顾性研究确证先选后审及修订后的聚合表现，图 5B 提供小批修订佐证，论文声明底层材料须合理申请。候选池及运行版本、逐案时钟和能联结选择与反馈的明细键尚未取得，保持待证。 [Radiology Advances 原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC12701807/) |

`adjudications.psv` 保存研究范围、近邻边界以及科学和评价粒度。`evidence_receipts.json` 保存实际 HTTP 回执、正文 SHA-256、发行信息及可定位引文。`retrieval_notes.json` 记录两个旧 CDC 路径返回 HTTP 200 错误页及对应现行路径。取证与补证只记录公开字典和论文元数据、定义及所需语义，未取得问卷调查数值、临床记录、人体图像、实际决策日志或其他科学载荷。脚本验证原 ID、候选状态、证据引用、跨批排重、一致性与输出确定性；科学范围由上表及证据定位逐项解释。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch65/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 65
```
