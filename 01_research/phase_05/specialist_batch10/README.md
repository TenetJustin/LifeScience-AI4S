# A06 生态与分类观测专业证据复核

以 `631d8306ee64780125f63ae0546843b194df472c` 为依据。本批九项均来自原 A06 注册表，未重复第 2–9 批。逐项保存观测层次、必要语境、纳排条件、独立参考及 AI 评测分组。15 份公开原证支持 30 个定位，另有 8 次未用作直接证据的访问保留回执。 [逐项裁决](adjudications.psv) · [来源和证据](evidence_receipts.json) · [访问限制](retrieval_notes.json)

| 需求 ID | 已补证的边界 |
| --- | --- |
| 0211、0218、0231 | 标本图像借标本和鉴定事件标识追查，分类名称相同不足以建立图像配对。区域名录与具有抽样分母的多样性指数分存。NEON 点计数明确记录数量及距离，种群密度与探测率估计另需模型和不确定性。 [TDWG Audiovisual Core](https://tdwg.github.io/ac/termlist/) · [Darwin Core](https://dwc.tdwg.org/terms/) · [NEON 点计数](https://data.neonscience.org/api/v0/products/DP1.10003.001) |
| 0240、0241、0242 | 生态交换通量、碳氮储量、时间填补和生产力须保留不同量纲与派生链。NEON DP4.00067.001 属通量捆绑发布的一部分。GEDI 的地上生物量密度是附误差的模型预测，FLUXNET 的最终时序含带标志的缺口填补。 [NEON CO₂ 通量元数据](https://data.neonscience.org/api/v0/products/DP4.00067.001) · [NASA GEDI 说明](https://daac.ornl.gov/GEDI/guides/GEDI_L4A_AGB_Density_V2.html) · [FLUXNET 原论文](https://doi.org/10.1038/s41597-020-0534-3) |
| 0243、0249、0255 | 环境站点测量经空间时间关系联系具体生态调查。WorldCover 地表覆盖及图层算法差异与现场植被群落判读分别记录。SDG 15.3.1 的复合代理指标及主管部门验证支持特定统计判定，生态研究保留场地基线及直接状态实测。 [NOAA 日值规范](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) · [WorldCover 产品手册](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf) · [JNCC 植被分类](https://jncc.gov.uk/our-work/nvc/) · [SDG 15.3.1 统计元数据](https://unstats.un.org/sdgs/metadata/files/Metadata-15-03-01.pdf) |

建议拆分 0240 的交换与生产量、0249 的地表覆盖预测与生境观察、0255 的直接状态观察与退化判定。本批核验边界和实际产品元数据，来源数据文件下载量 0，正式准入 0 项。项目仍需按具体发行确认观测单位、数据值和评测参考，G2 保持开放。

从仓库根目录运行 `python -B 01_research/phase_05/specialist_batch10/verify.py`。校验 698 项原注册表哈希、历史批次 ID 去重、可回查的证据索引、逐项范围和评测字段，输出须与存档报告一致。程序不重新请求来源。 [复跑结果](verification.json)
