# G2 复判 · 全胚图谱与独立器官发育

固定基线 `763ad1a7f47398a0f6e035f47cd6ad86e6fc9dd7`。S10 和第 39、41 条会因全胚存在器官标注而产生竞争路径。本批用非干预解剖和影像发布说明检查实际交付边界。9 项字段的旧值和拟议值待主线核查。 [拟议修订](proposed_edits.json) · [逐项裁决](review.json)

| 公开原证 | 候选判断 |
| --- | --- |
| 3D Atlas of Human Embryology | 作者项目和论文登记描述多个胚体及其内部器官空间关系，候选为 A03.03.02 / E01.06.01.02。公开内容页按形态阶段呈现标注。阶段及胚体来源不支持同一个体重复追踪。 [作者项目](https://www.3dembryoatlas.com/copy-of-the-3d-atlas-project) · [论文 DOI](https://doi.org/10.1126/science.aag0053) · [阶段定义](https://embryology.med.unsw.edu.au/embryology/index.php/Carnegie_Stages) |
| 整胚标签和模型 | 作者内容页单列标签呈现，但整版按胚体阶段组织。器官结构可作组内参见，具体的独立器官数据身份留空。作者页标注 CC BY-NC-ND 4.0，具体三维原件未获取。 [作者内容页](https://www.3dembryoatlas.com/blank) |
| 人胎脑 CRL MRI 图谱 | Figure 4 及相应文字描述不同胎龄的胎脑平均形态。直接科学范围走 A03.03.04 / E01.06.01.04。论文所指的图谱入口实际返回 503，无法核实独立文件和版本。 [原始论文](https://www.nature.com/articles/s41598-017-00525-w) |
| ONPRC 胎恒河猴脑图谱 | NITRC 和 DataCite 确认独立 Dataset DOI `10.25790/bml0cm.177`。标题含 2.0，机器版本字段空。输入观测含纵向及横截面，交付是按年龄组织的群体模板，候选仍为器官发育。 [NITRC 登记](https://www.nitrc.org/doi/landing_page.php?table=groups&id=1700&doi=10.25790/bml0cm.177) · [DataCite](https://api.datacite.org/dois/10.25790/bml0cm.177) |

第 39、41 条保留条件同范围。未绑定的器官选区和仅报图像分析分数的案例继续按实际身份和主输出核实。发布日期、门户更新时间、标题版字和文件版本各自登记。未下载载荷，G2 开放。

从仓库根目录执行 `python -B 02_taxonomy/science_review/g2_batch13/verify.py | cmp - 02_taxonomy/science_review/g2_batch13/verification.json`。复跑核对四项原证、两个合成反例、九项前后值及原映射状态。 [来源回执](source_receipts.json) · [实际复验](verification.json)
