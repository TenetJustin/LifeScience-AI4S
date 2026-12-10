# Phase 03｜A/E 双轨生命科学学科分类树 V1.0

## 交接版本与来源

本文件是依据当前对话中 Phase 03 V1.0 研究报告正文重新整理的机器可读交接说明与完整目录，不是逐字复制的原始报告，也不是此前内部运行结果的原始文件。CSV/JSON 的完整节点及226条末端映射是按原报告明确列出的节点、顺序、展开规则、合并及拆分关系重建。原报告后置的10项边界修订予以保留；原表名称保存在 original_name_zh/en 字段。新增或继承定义标注来源与状态。没有重新进行外部文献及数据核验，不得宣称已完成逐节点专家审核。

## 1. G1 决策与研究范围

A 和 E 为两套独立研究对象，不提前淘汰任一方案；共享数据资产、科学概念、证据与数据字典。每一体系中每项资产只应有一个主归属。A 以传统专业学科为主干，E 以宏观科学知识领域为主干。广义生命科学包含基础生物学、医学健康、农业林牧渔兽医、食品、生物工程、与生命科学直接相关的科研方法与计算；不纳入无直接生命科学研究价值的通用行政或商业数据。

## 2. 一级分类调整及理由

- A：由原10个一级科学领域扩展为14个；免疫学、微生物学与病毒学、药学与治疗科学、食品科学分别独立；生物分类与系统学转入演化生态；综合辅助类单列。
- E：保留6个一级科学领域及综合辅助类。E01 容纳自然生命机制及基础免疫、微生物；E02 容纳演化、分类、微生物群落及生态；E03 人类医学健康与药学；E04 农业、非人类动物健康及食品；E05 通用人工生物系统及工程；E06 方法、工具、数据治理与科研智能系统本身。
- A 保持专业直达；E 通过宏观领域和更深的层级组织科学内容。E01 是否需要进一步拆分应依据实际资产归属和检索结果，而非节点数量均衡。

## 3. 层级与归类规范

L0 科学门类；L1 科学领域；L2 专业学科或学科群；L3 分支学科或研究主题群；L4 具体研究主题。允许 L3 即为末端主题。Phase 05 才建设具体数据类型；Phase 06 才制定正式分类编码。当前编号是研究定位编号，不是最终索书号或永不变更的节点标识。

停止细分：科学问题明确、同级边界可解释、能独立研究数据需求并制定检索策略；继续细分主要涉及具体数据内容、测量条件及数据类型。

归类：先确定资产实际边界和直接科学主题；基础与疾病、基础与农业、通用工程与专项应用、科学事实与方法研究、物种特有机制与一般生命规律分别判断。AI用途、文件格式、测量技术、物种本身不直接决定主归属；其余信息通过属性和参见关系表达。证据不足不强制编目。具有中心科学主题的复合资产归该主题；同领域复合资源可以暂定位最具体共同上级；确实跨一级领域且不可合理拆分才进入综合辅助类。

## 4. 数据文件解释

- `taxonomy_a_nodes.csv/json`、`taxonomy_e_nodes.csv/json`：全量平面节点表，含父级、层级、名称、路径、原表名称、来源、边界修订及权威参考。CSV 使用 UTF-8 BOM，JSON 使用 UTF-8。
- `a_to_e_crosswalk.csv/json`、`e_to_a_crosswalk.csv`：226条末端映射及反向关系；同范围是报告预设，不是独立语义认证。
- `boundary_revisions.csv`：报告第9.1节10条后置修订。
- `stress_cases_29.csv`：原报告29组资源的归属模拟，不作为已验收数据集标注。
- `authority_reference_detail.csv`：原报告第8章重点细粒度参考。节点表中的权威参考包含直接列示和上位继承，不能作为精确等价映射。
- `validation.json`：本次重建真实执行的结构与计数检查。
- `rebuild_phase03.py`：可重建所有交接文件的 Python 3 标准库脚本。

节点表中的 `definition_status` 明确指出原报告明示定义与本次按名称和父级边界补充的定义。节点范围还需要科学审查；E 展开节点保留 A 侧边界文字作为来源，其中的 A 分类参照尚未全量转换为 E 编号。不要将这些占位性定义视作权威学科定义。

## 5. 权威资料（原报告列示的链接）

| 体系 | 入口 | 用途 |
|---|---|---|
| GB/T 13745—2009 | https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=4C13F521FD6ECB6E5EC026FCD779986E | 学科范围及层级、唯一正式编码与交叉引用 |
| NSFC 2026 | https://www.nsfc.gov.cn/p1/2931/3971/4002/gjzrkxjjsqdm2026.html | 国内科研方向覆盖 |
| 教育部研究生教育学科专业目录 | https://www.moe.gov.cn/srcsite/A22/moe_833/202209/W020220914572994461110.pdf | 国内高校学科范围 |
| ANZSRC 2020 | https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/latest-release | 领域定义与层级 |
| OECD FORD | https://doi.org/10.1787/9789264239012-en | 国际科研领域宏观兼容 |
| EDAM | https://edamontology.org/ | Topic、Operation、Data、Format 区分 |
| NCBI Taxonomy | https://www.ncbi.nlm.nih.gov/datasets/taxonomy/ | 物种标准化 |
| NSFC 2027 重大项目立项建议征集 | https://www.nsfc.gov.cn/p1/3381/2822/143172.html | AI与生命科学研究方向 |

原报告提及 GB/T 两份修改单尚未合并核验、ANZSRC 修订工作簿尚未全量解析；本次导出不改变这些状态。

## 6. 完整目录

以下为本次实际重建的 A/E 全节点目录；每行列出研究定位编号、中英文名称。详细定义、边界、权威参考及来源状态见节点表。


### 方案 A

- `A-ROOT` 生命科学 / Life Sciences
  - `A01` 遗传学与基因组学 / Genetics and Genomics
    - `A01.01` 基因组学 / Genomics
      - `A01.01.01` 参考基因组与组装结构 / Reference genomes and assembly
      - `A01.01.02` 泛基因组与基因组多样性 / Pangenomes and genomic diversity
      - `A01.01.03` 染色体及细胞器基因组 / Chromosomal and organellar genomes
    - `A01.02` 遗传变异学 / Genetic Variation
      - `A01.02.01` 单核苷酸及小片段变异 / Small variants
      - `A01.02.02` 结构及拷贝数变异 / Structural and copy-number variation
      - `A01.02.03` 单倍型与变异分布 / Haplotypes and variant distribution
    - `A01.03` 遗传学 / Genetics
      - `A01.03.01` 遗传传递与孟德尔遗传 / Inheritance
      - `A01.03.02` 数量遗传与性状关联 / Quantitative genetics
      - `A01.03.03` 基因功能与变异效应 / Gene function and variant effects
    - `A01.04` 基因调控与表观遗传学 / Gene Regulation and Epigenetics
      - `A01.04.01` 顺式、反式调控与调控网络 / Gene regulatory systems
      - `A01.04.02` 染色质结构与基因组空间组织 / Chromatin organization
      - `A01.04.03` DNA及组蛋白表观修饰 / Epigenetic modifications
  - `A02` 分子生物学、生物化学与生物物理学 / Molecular Biology, Biochemistry and Biophysics
    - `A02.01` 核酸与RNA生物学 / Nucleic Acid and RNA Biology
      - `A02.01.01` 核酸分子性质与RNA结构 / Nucleic acid properties and RNA structure
      - `A02.01.02` RNA加工、修饰与稳定性 / RNA processing and modification
      - `A02.01.03` 转录产物与转录组状态 / Transcriptomics
    - `A02.02` 蛋白质生物学 / Protein Biology
      - `A02.02.01` 蛋白质序列与分子功能 / Protein sequence and function
      - `A02.02.02` 蛋白质表达与丰度 / Proteome abundance
      - `A02.02.03` 翻译后修饰与蛋白质降解 / Post-translational modification and degradation
    - `A02.03` 结构生物学与分子生物物理 / Structural Biology and Molecular Biophysics
      - `A02.03.01` 生物大分子三维结构 / Macromolecular structures
      - `A02.03.02` 生物分子复合物与空间结合 / Macromolecular complexes
      - `A02.03.03` 分子动力学与构象变化 / Molecular dynamics and conformational changes
    - `A02.04` 生物化学与代谢 / Biochemistry and Metabolism
      - `A02.04.01` 酶催化与生化反应 / Enzymology
      - `A02.04.02` 代谢物、脂质与糖类 / Metabolites, lipids and glycans
      - `A02.04.03` 代谢通路与代谢流 / Metabolic pathways and flux
      - `A02.04.04` 生物能量学与氧化还原 / Bioenergetics and redox biology
    - `A02.05` 化学生物学 / Chemical Biology
      - `A02.05.01` 生物相关小分子与化学性质 / Bioactive molecular properties
      - `A02.05.02` 化学探针与分子作用机制 / Chemical probes and interactions
  - `A03` 细胞、发育与组织生物学 / Cell, Developmental and Tissue Biology
    - `A03.01` 细胞结构与状态 / Cell Structure and State
      - `A03.01.01` 亚细胞结构与细胞器 / Subcellular structures
      - `A03.01.02` 细胞类型与状态图谱 / Cell types and states
      - `A03.01.03` 细胞形态与细胞功能 / Cell morphology and function
    - `A03.02` 细胞过程与调控 / Cellular Processes and Regulation
      - `A03.02.01` 细胞周期、衰老与死亡 / Cell cycle, senescence and death
      - `A03.02.02` 细胞信号、通信与调控 / Cell signaling and communication
      - `A03.02.03` 细胞扰动与响应 / Cellular perturbation responses
    - `A03.03` 发育与生殖生物学 / Developmental and Reproductive Biology
      - `A03.03.01` 干细胞与细胞命运 / Stem cells and cell fate
      - `A03.03.02` 胚胎发育与形态发生 / Embryogenesis and morphogenesis
      - `A03.03.03` 生殖细胞与受精 / Gametogenesis and fertilization
      - `A03.03.04` 器官发生与发育调控 / Organogenesis
    - `A03.04` 组织与系统生物学 / Tissue and Systems Biology
      - `A03.04.01` 组织空间组织与微环境 / Tissue spatial organization
      - `A03.04.02` 多细胞协作与组织稳态 / Multicellular coordination
      - `A03.04.03` 多组学整合与细胞系统动态 / Integrated omics and cellular dynamics
  - `A04` 生理学、神经科学与行为科学 / Physiology, Neuroscience and Behavioural Biology
    - `A04.01` 生理学 / Physiology
      - `A04.01.01` 循环与呼吸生理 / Cardiovascular and respiratory physiology
      - `A04.01.02` 消化、营养与代谢生理 / Digestive and metabolic physiology
      - `A04.01.03` 内分泌与稳态 / Endocrine regulation and homeostasis
      - `A04.01.04` 运动、排泄及器官功能 / Motor, renal and organ physiology
    - `A04.02` 神经科学 / Neuroscience
      - `A04.02.01` 神经细胞与突触 / Neural cells and synapses
      - `A04.02.02` 神经环路与脑活动 / Neural circuits and brain activity
      - `A04.02.03` 神经计算与认知机制 / Neural computation and cognition
    - `A04.03` 行为生物学 / Behavioural Biology
      - `A04.03.01` 运动与动作模式 / Locomotion and action patterns
      - `A04.03.02` 学习、记忆与决策行为 / Learning and decision behaviour
      - `A04.03.03` 社会行为与交流 / Social behaviour and communication
    - `A04.04` 整合生理与生命周期 / Integrative Physiology and Life Course
      - `A04.04.01` 整体衰老与生命周期 / Whole-organism ageing
      - `A04.04.02` 生物节律、应激与系统适应 / Biological rhythms and stress
  - `A05` 生物体与比较生物学 / Organismal and Comparative Biology
    - `A05.01` 植物与大型藻类生物学 / Plant and Macroalgal Biology
      - `A05.01.01` 光合作用与植物特有生理 / Photosynthesis and plant physiology
      - `A05.01.02` 植物特有发育与繁殖 / Plant development and reproduction
      - `A05.01.03` 植物自然防御与环境响应 / Plant defence and environmental responses
    - `A05.02` 动物生物学 / Zoology
      - `A05.02.01` 脊椎动物整体生物学 / Vertebrate biology
      - `A05.02.02` 无脊椎动物整体生物学 / Invertebrate biology
      - `A05.02.03` 跨动物类群综合生物学 / Cross-animal-group integrated biology
    - `A05.03` 比较与整合生物学 / Comparative and Integrative Biology
      - `A05.03.01` 比较解剖与功能形态 / Comparative anatomy and morphology
      - `A05.03.02` 比较生命周期及整体生物功能 / Comparative life histories and function
  - `A06` 演化、生态与环境生物学 / Evolution, Ecology and Environmental Biology
    - `A06.01` 生物分类与系统学 / Taxonomy and Systematics
      - `A06.01.01` 物种鉴定与分类 / Species identification and taxonomy
      - `A06.01.02` 系统发育与亲缘关系 / Phylogenetic relationships
      - `A06.01.03` 生物多样性清查与物种特征 / Biodiversity inventories and species traits
    - `A06.02` 进化生物学 / Evolutionary Biology
      - `A06.02.01` 生命起源与古生物学 / Origins of life and palaeobiology
      - `A06.02.02` 分子与比较进化 / Molecular and comparative evolution
      - `A06.02.03` 群体遗传与进化动力 / Population genetics and evolution
      - `A06.02.04` 自然选择与适应性进化 / Selection and adaptation
    - `A06.03` 种群与群落生态学 / Population and Community Ecology
      - `A06.03.01` 种群动态 / Population dynamics
      - `A06.03.02` 群落结构、物种互作及食物网 / Community interactions and food webs
      - `A06.03.03` 生物地理与物种分布 / Biogeography and species distribution
    - `A06.04` 生态系统与环境生物学 / Ecosystem and Environmental Biology
      - `A06.04.01` 生态系统功能与生物地球化学 / Ecosystem function and biogeochemistry
      - `A06.04.02` 生物—环境交互与环境变化 / Organism–environment interactions
      - `A06.04.03` 生态毒理学 / Ecotoxicology
      - `A06.04.04` 景观与空间生态学 / Landscape and spatial ecology
    - `A06.05` 保护与恢复生态学 / Conservation and Restoration Ecology
      - `A06.05.01` 生物多样性保护 / Conservation biology
      - `A06.05.02` 生态恢复与退化评估 / Ecological restoration
      - `A06.05.03` 生物入侵及生态风险 / Biological invasions and ecological risk
  - `A07` 医学与健康科学 / Medicine and Health Sciences
    - `A07.01` 基础医学与疾病机制 / Basic Medicine and Disease Mechanisms
      - `A07.01.01` 通用病理与疾病机制 / General pathophysiology
      - `A07.01.02` 遗传病、罕见病与医学遗传 / Medical genetics and rare diseases
      - `A07.01.03` 跨疾病生物标志物与疾病模型 / Cross-disease biomarkers and models
    - `A07.02` 肿瘤科学 / Oncology
      - `A07.02.01` 肿瘤发生与分子机制 / Tumour biology
      - `A07.02.02` 肿瘤微环境与异质性 / Tumour microenvironment
      - `A07.02.03` 肿瘤诊疗与预后 / Cancer diagnosis, treatment and prognosis
    - `A07.03` 感染性疾病 / Infectious Diseases
      - `A07.03.01` 人类感染及疾病机制 / Human infection and pathogenesis
      - `A07.03.02` 临床感染与疾病诊断 / Clinical infectious disease
      - `A07.03.03` 感染治疗、预防及疾病结局 / Infection outcomes and interventions
    - `A07.04` 内科与器官系统疾病 / Internal Medicine and Organ-system Disorders
      - `A07.04.01` 心血管疾病 / Cardiovascular diseases
      - `A07.04.02` 呼吸系统疾病 / Respiratory diseases
      - `A07.04.03` 消化与肝胆疾病 / Gastroenterology and hepatology
      - `A07.04.04` 肾脏与泌尿系统疾病 / Renal and urinary disorders
      - `A07.04.05` 内分泌与代谢疾病 / Endocrine and metabolic diseases
      - `A07.04.06` 风湿、肌肉骨骼及结缔组织疾病 / Rheumatic and musculoskeletal diseases
      - `A07.04.07` 非肿瘤性血液疾病 / Non-malignant haematology
    - `A07.05` 神经与精神医学 / Neurology and Psychiatry
      - `A07.05.01` 神经系统疾病 / Neurological disorders
      - `A07.05.02` 精神与心理健康疾病 / Psychiatric disorders
      - `A07.05.03` 神经退行性疾病及临床认知障碍 / Neurodegeneration and cognitive disorders
    - `A07.06` 妇幼、生殖与老年医学 / Maternal, Paediatric and Geriatric Medicine
      - `A07.06.01` 生殖健康及妇产医学 / Reproductive and maternal health
      - `A07.06.02` 儿童及新生儿医学 / Paediatrics
      - `A07.06.03` 老年综合征及老年医学 / Geriatric medicine
    - `A07.07` 外科、急诊与重症医学 / Surgery, Emergency and Critical Care
      - `A07.07.01` 手术及临床操作研究 / Surgical procedures and outcomes
      - `A07.07.02` 急诊与重症监护 / Emergency and critical care
      - `A07.07.03` 麻醉与围术期医学 / Anaesthesia and perioperative medicine
    - `A07.08` 医学诊断与综合临床数据研究 / Diagnostics and Clinical Data Science
      - `A07.08.01` 跨疾病医学影像与诊断 / Clinical imaging and diagnostics
      - `A07.08.02` 检验、病理及分子诊断 / Laboratory and pathological diagnosis
      - `A07.08.03` 综合电子病历与临床表型 / Longitudinal clinical records and phenotypes
    - `A07.09` 公共卫生与流行病学 / Public Health and Epidemiology
      - `A07.09.01` 人群疾病分布及流行规律 / Population epidemiology
      - `A07.09.02` 疾病监测与传播研究 / Disease surveillance
      - `A07.09.03` 环境、行为及职业暴露与健康 / Health exposures
      - `A07.09.04` 预防医学与公共卫生干预 / Preventive and public health interventions
    - `A07.10` 康复、护理与健康服务研究 / Rehabilitation, Nursing and Health Services
      - `A07.10.01` 康复与功能恢复 / Rehabilitation
      - `A07.10.02` 护理及患者照护 / Nursing and care
      - `A07.10.03` 医疗服务与健康结局 / Health services and outcomes
    - `A07.11` 其他独立临床专科 / Other Clinical Specialties
      - `A07.11.01` 口腔医学 / Dentistry
      - `A07.11.02` 皮肤病学 / Dermatology
      - `A07.11.03` 眼科学 / Ophthalmology
      - `A07.11.04` 耳鼻咽喉科学 / Otolaryngology
    - `A07.12` 传统与整合医学 / Traditional and Integrative Medicine
      - `A07.12.01` 传统医学临床诊疗研究 / Traditional clinical medicine
      - `A07.12.02` 中西医结合及临床疗效 / Integrative medicine outcomes
  - `A08` 农业、林牧渔业与兽医学 / Agricultural, Forestry, Animal, Fisheries and Veterinary Sciences
    - `A08.01` 作物科学 / Crop Science
      - `A08.01.01` 作物遗传育种及种质 / Crop breeding and germplasm
      - `A08.01.02` 作物生长与生产性状 / Crop growth and traits
      - `A08.01.03` 基因型—环境—表型及农艺研究 / Crop G×E×P and agronomy
    - `A08.02` 园艺科学 / Horticulture
      - `A08.02.01` 园艺种质与遗传改良 / Horticultural breeding
      - `A08.02.02` 果蔬及园艺植物生理 / Horticultural physiology
      - `A08.02.03` 园艺栽培、品质及采后生物学 / Horticultural production and postharvest
    - `A08.03` 植物保护 / Plant Protection
      - `A08.03.01` 植物病害与病原互作 / Plant diseases
      - `A08.03.02` 农业害虫及杂草 / Agricultural pests and weeds
      - `A08.03.03` 抗性、防治及生物保护 / Crop protection and resistance
    - `A08.04` 农业资源与环境 / Agricultural Resources and Environment
      - `A08.04.01` 农业土壤、营养及水分 / Agricultural soil, nutrients and water
      - `A08.04.02` 农业生态系统与环境过程 / Agroecosystems
      - `A08.04.03` 生产系统、精准农业与可持续性 / Agricultural systems and sustainability
    - `A08.05` 畜牧科学 / Animal Production
      - `A08.05.01` 动物遗传育种 / Animal breeding
      - `A08.05.02` 动物营养、饲料及代谢 / Animal nutrition
      - `A08.05.03` 繁殖、生产性能与养殖福利 / Reproduction, productivity and welfare
    - `A08.06` 兽医学与动物健康 / Veterinary Science and Animal Health
      - `A08.06.01` 动物传染病与动物源感染 / Animal infectious diseases
      - `A08.06.02` 非感染性动物疾病 / Non-infectious animal disorders
      - `A08.06.03` 动物诊疗、防疫与比较医学 / Veterinary care and comparative medicine
    - `A08.07` 水产与渔业科学 / Aquaculture and Fisheries Science
      - `A08.07.01` 水产生物遗传与育种 / Aquatic breeding
      - `A08.07.02` 水产养殖、生长及生产环境 / Aquaculture and production environment
      - `A08.07.03` 渔业资源及种群利用 / Fisheries stock and utilization
    - `A08.08` 林学与草学 / Forestry and Grassland Science
      - `A08.08.01` 林草种质及遗传改良 / Forest and grass germplasm
      - `A08.08.02` 林木生长、营养及森林生产 / Forestry biology and production
      - `A08.08.03` 草地生产力、牧草与草地管理 / Grassland production and management
  - `A09` 生物技术与生物工程 / Biotechnology and Bioengineering
    - `A09.01` 合成生物学 / Synthetic Biology
      - `A09.01.01` 遗传元件与生物设计 / Genetic parts and biological design
      - `A09.01.02` 基因线路与人工遗传系统 / Genetic circuits and engineered genetic systems
      - `A09.01.03` 人工细胞及合成生命系统 / Synthetic cellular systems
    - `A09.02` 蛋白质与分子工程 / Protein and Molecular Engineering
      - `A09.02.01` 蛋白质与功能分子设计 / Protein and molecular design
      - `A09.02.02` 分子性能工程与定向进化 / Molecular engineering and directed evolution
      - `A09.02.03` 工程化分子性能验证 / Engineered molecular validation
    - `A09.03` 代谢与菌株工程 / Metabolic and Strain Engineering
      - `A09.03.01` 代谢网络工程 / Metabolic engineering
      - `A09.03.02` 工程细胞及菌株性能 / Strain engineering
      - `A09.03.03` 生物合成与工程生产率 / Biosynthesis and engineered productivity
    - `A09.04` 细胞、组织与生物材料工程 / Cell, Tissue and Biomaterials Engineering
      - `A09.04.01` 工程化细胞系统 / Cell engineering
      - `A09.04.02` 类器官与组织工程 / Organoid and tissue engineering
      - `A09.04.03` 生物材料及生物界面 / Biomaterials and biointerfaces
    - `A09.05` 生物过程与制造科学 / Bioprocessing and Biomanufacturing
      - `A09.05.01` 发酵及细胞培养过程 / Fermentation and cell culture processes
      - `A09.05.02` 生物反应器及过程控制 / Bioreactors and process control
      - `A09.05.03` 生物产品质量与制造优化 / Bioproduct quality and manufacturing optimization
    - `A09.06` 环境生物工程 / Environmental Bioengineering
      - `A09.06.01` 生物修复及废弃物生物转化 / Bioremediation and bioconversion
      - `A09.06.02` 工程化环境生物系统 / Engineered environmental biological systems
  - `A10` 生命科学实验与计算方法 / Experimental and Computational Methods in Life Sciences
    - `A10.01` 实验技术与科学测量 / Experimental and Measurement Methods
      - `A10.01.01` 测序与组学测量技术 / Sequencing and omics assays
      - `A10.01.02` 生物成像与空间测量 / Biological imaging methods
      - `A10.01.03` 生物传感及物理化学测量 / Biosensing and biophysical measurement
      - `A10.01.04` 实验测量标准与技术验证 / Metrology and method validation
    - `A10.02` 生物信息学与生物统计 / Bioinformatics and Biostatistics
      - `A10.02.01` 序列及组学分析方法 / Sequence and omics analysis
      - `A10.02.02` 统计推断与因果分析 / Statistical and causal inference
      - `A10.02.03` 数据整合及跨模态分析 / Data integration and multimodal analysis
    - `A10.03` 科学建模与仿真方法 / Scientific Modelling and Simulation
      - `A10.03.01` 分子模拟方法 / Molecular simulation methods
      - `A10.03.02` 细胞及生理系统模拟方法 / Cellular and physiological modelling
      - `A10.03.03` 跨尺度生命系统建模 / Multiscale biological modelling
    - `A10.04` 科学人工智能 / Scientific Artificial Intelligence
      - `A10.04.01` 生命科学基础模型及学习方法 / Biological foundation models
      - `A10.04.02` 科学模型训练与能力评测 / Scientific model evaluation
      - `A10.04.03` 科学模型可解释性、可靠性及泛化 / Interpretability, reliability and generalization
    - `A10.05` 科研智能与自动化 / Scientific Intelligence and Automation
      - `A10.05.01` 科研 Agent、科学推理及假设生成 / Scientific agents and hypothesis reasoning
      - `A10.05.02` 科研工作流与自动化实验系统 / Scientific workflows and laboratory automation
      - `A10.05.03` 主动学习与实验设计方法 / Active learning and experimental design
    - `A10.06` 科学数据与知识工程 / Scientific Data and Knowledge Engineering
      - `A10.06.01` 科学本体与知识表示 / Scientific ontologies and knowledge representation
      - `A10.06.02` 数据标准、元数据及溯源方法 / Metadata and provenance standards
      - `A10.06.03` 科学数据质量、复用及治理评价 / Data quality, reuse and governance
  - `A11` 免疫学 / Immunology
    - `A11.01` 先天免疫学 / Innate Immunology
      - `A11.01.01` 先天免疫识别 / Innate immune recognition
      - `A11.01.02` 先天免疫细胞与效应机制 / Innate immune cells and effectors
      - `A11.01.03` 炎症与固有免疫信号 / Inflammatory and innate immune signalling
    - `A11.02` 适应性免疫学 / Adaptive Immunology
      - `A11.02.01` B细胞、抗体与体液免疫 / Humoral immunity
      - `A11.02.02` T细胞与细胞免疫 / Cellular immunity
      - `A11.02.03` 免疫受体、识别多样性及免疫记忆 / Immune repertoires and memory
    - `A11.03` 免疫调控与系统免疫学 / Immune Regulation and Systems Immunology
      - `A11.03.01` 免疫稳态与耐受 / Immune homeostasis and tolerance
      - `A11.03.02` 组织免疫及免疫微环境 / Tissue immunity
      - `A11.03.03` 系统免疫、免疫互作与动态响应 / Systems immunology
  - `A12` 微生物学与病毒学 / Microbiology and Virology
    - `A12.01` 细菌与古菌生物学 / Bacteriology and Archaeal Biology
      - `A12.01.01` 细菌及古菌特有结构与生理 / Bacterial and archaeal physiology
      - `A12.01.02` 微生物生长与代谢特征 / Microbial growth and metabolism
      - `A12.01.03` 微生物适应及遗传特性 / Microbial adaptation and genetics
    - `A12.02` 真菌与微型真核生物 / Mycology and Microbial Eukaryotes
      - `A12.02.01` 真菌生物学 / Fungal biology
      - `A12.02.02` 原生生物、微藻及其他微型真核生物 / Microbial eukaryote biology
    - `A12.03` 病毒学 / Virology
      - `A12.03.01` 病毒结构、基因组及生物学特性 / Viral biology
      - `A12.03.02` 病毒复制及生命周期 / Viral life cycles
      - `A12.03.03` 病毒—宿主互作与自然感染机制 / Virus–host interactions
    - `A12.04` 微生物组与微生物群落 / Microbiomes and Microbial Communities
      - `A12.04.01` 微生物群落组成与多样性 / Microbiome composition
      - `A12.04.02` 群落功能、互作及动态 / Microbial community function and dynamics
      - `A12.04.03` 宿主及环境关联微生物组 / Host- and environment-associated microbiomes
  - `A13` 药学与治疗科学 / Pharmaceutical and Therapeutic Sciences
    - `A13.01` 药物发现与分子设计 / Drug Discovery and Molecular Design
      - `A13.01.01` 治疗靶点与靶点验证 / Therapeutic targets
      - `A13.01.02` 化合物筛选与药物活性 / Drug screening and activity
      - `A13.01.03` 治疗性分子设计 / Therapeutic molecular design
    - `A13.02` 药理学 / Pharmacology
      - `A13.02.01` 药效学与作用机制 / Pharmacodynamics
      - `A13.02.02` 药物—靶点相互作用 / Drug–target interactions
      - `A13.02.03` 药物响应、选择性及耐药机制 / Drug response and resistance
    - `A13.03` 药代动力学与安全性 / Pharmacokinetics and Safety
      - `A13.03.01` 吸收、分布、代谢与排泄 / ADME
      - `A13.03.02` 药物毒理与安全性 / Drug toxicology and safety
      - `A13.03.03` 药物基因组学与个体药物响应 / Pharmacogenomics
    - `A13.04` 药剂学与药用资源 / Pharmaceutics and Medicinal Resources
      - `A13.04.01` 药物制剂、递送及释放 / Formulation and delivery
      - `A13.04.02` 药品制造、质量及稳定性 / Pharmaceutical quality and stability
      - `A13.04.03` 天然药物与传统药用物质 / Natural and traditional medicinal substances
  - `A14` 食品科学 / Food Science
    - `A14.01` 食品组成与品质 / Food Composition and Quality
      - `A14.01.01` 食品成分及营养组成 / Food composition and nutrients
      - `A14.01.02` 食品理化与感官性质 / Physicochemical and sensory properties
      - `A14.01.03` 食品生物活性与营养属性 / Food bioactivity and nutritional properties
    - `A14.02` 食品安全 / Food Safety
      - `A14.02.01` 食品微生物及生物污染 / Food microbiology and contamination
      - `A14.02.02` 化学污染与食品安全风险 / Chemical contamination and safety
      - `A14.02.03` 食品真实性与科学溯源 / Food authenticity and traceability
    - `A14.03` 食品加工与保藏 / Food Processing and Preservation
      - `A14.03.01` 食品加工过程与品质变化 / Processing and quality changes
      - `A14.03.02` 食品发酵及生物加工 / Food fermentation and bioprocessing
      - `A14.03.03` 食品包装、储藏及保藏 / Food storage and preservation
  - `A00` 跨领域综合资源 / Cross-domain Integrated Resources
    - `A00.01` 综合生命科学资源 / Integrated Life Science Resources
      - `A00.01.01` 跨领域综合科学图谱 / Integrated scientific atlases
      - `A00.01.02` 综合生命科学文献语料 / Cross-domain scientific corpora
      - `A00.01.03` 综合科学知识资源 / Integrated scientific knowledge resources

### 方案 E

- `E-ROOT` 生命科学 / Life Sciences
  - `E01` 生命组成、机制与功能科学 / Science of Biological Composition, Mechanisms and Function
    - `E01.01` 遗传信息与传递 / Genetic Information and Inheritance
      - `E01.01.01` 基因组组织 / Genomic organization
        - `E01.01.01.01` 参考基因组与组装结构 / Reference genomes and assembly
        - `E01.01.01.02` 泛基因组与基因组多样性 / Pangenomes and genomic diversity
        - `E01.01.01.03` 染色体及细胞器基因组 / Chromosomal and organellar genomes
      - `E01.01.02` 遗传变异 / Genetic variation
        - `E01.01.02.01` 单核苷酸及小片段变异 / Small variants
        - `E01.01.02.02` 结构及拷贝数变异 / Structural and copy-number variation
        - `E01.01.02.03` 单倍型与变异分布 / Haplotypes and variant distribution
      - `E01.01.03` 遗传传递与性状机制 / Inheritance and genetic traits
        - `E01.01.03.01` 遗传传递与孟德尔遗传 / Inheritance
        - `E01.01.03.02` 数量遗传与性状关联 / Quantitative genetics
        - `E01.01.03.03` 基因功能与变异效应 / Gene function and variant effects
    - `E01.02` 信息表达与调控 / Biological Information Expression and Regulation
      - `E01.02.01` 基因及表观遗传调控 / Gene and epigenetic regulation
        - `E01.02.01.01` 顺式调控元件 / Cis-regulatory elements
        - `E01.02.01.02` 反式调控因子 / Trans-regulatory factors
        - `E01.02.01.03` 联合调控与基因调控网络 / Integrated gene regulatory networks
        - `E01.02.01.04` 染色质及基因组空间组织 / Chromatin and genome organization
        - `E01.02.01.05` 表观遗传修饰 / Epigenetic modifications
      - `E01.02.02` 核酸功能与转录产物 / Nucleic acid function and transcripts
        - `E01.02.02.01` 核酸分子性质与RNA结构 / Nucleic acid properties and RNA structure
        - `E01.02.02.02` RNA加工、修饰与稳定性 / RNA processing and modification
        - `E01.02.02.03` 转录产物与转录组状态 / Transcriptomics
    - `E01.03` 生物分子组成与功能 / Molecular Composition and Function
      - `E01.03.01` 蛋白质组成及功能 / Protein composition and function
        - `E01.03.01.01` 蛋白质序列与分子功能 / Protein sequence and function
        - `E01.03.01.02` 蛋白质表达与丰度 / Proteome abundance
        - `E01.03.01.03` 翻译后修饰与蛋白质降解 / Post-translational modification and degradation
      - `E01.03.02` 生化与代谢过程 / Biochemical and metabolic processes
        - `E01.03.02.01` 酶催化与生化反应 / Enzymology
        - `E01.03.02.02` 代谢物、脂质与糖类 / Metabolites, lipids and glycans
        - `E01.03.02.03` 代谢通路与代谢流 / Metabolic pathways and flux
        - `E01.03.02.04` 生物能量学与氧化还原 / Bioenergetics and redox biology
      - `E01.03.03` 小分子化学性质与分子互作 / Molecular properties and interactions
    - `E01.04` 生物分子结构与动力学 / Biomolecular Structure and Dynamics
      - `E01.04.01` 生物大分子结构及复合物 / Biomolecular structures and complexes
        - `E01.04.01.01` 生物大分子三维结构 / Macromolecular structures
        - `E01.04.01.02` 生物分子复合物与空间结合 / Macromolecular complexes
      - `E01.04.02` 分子动力学与构象变化 / Molecular dynamics
    - `E01.05` 细胞状态与动态调控 / Cellular State and Dynamics
      - `E01.05.01` 细胞组成、结构与状态 / Cell composition and state
        - `E01.05.01.01` 亚细胞结构与细胞器 / Subcellular structures
        - `E01.05.01.02` 细胞类型与状态图谱 / Cell types and states
        - `E01.05.01.03` 细胞形态与细胞功能 / Cell morphology and function
      - `E01.05.02` 细胞调控、状态转移及扰动 / Cellular regulation and perturbation
        - `E01.05.02.01` 细胞周期、衰老与死亡 / Cell cycle, senescence and death
        - `E01.05.02.02` 细胞信号、通信与调控 / Cell signalling and communication
        - `E01.05.02.03` 遗传扰动与细胞响应 / Genetic perturbation responses
        - `E01.05.02.04` 非遗传扰动与细胞响应 / Non-genetic perturbation responses
        - `E01.05.02.05` 联合扰动与综合状态转移 / Combined perturbations and state transitions
    - `E01.06` 发育、生殖及多细胞组织 / Development, Reproduction and Multicellular Organization
      - `E01.06.01` 生命发育与生殖 / Development and reproduction
        - `E01.06.01.01` 干细胞与细胞命运 / Stem cells and cell fate
        - `E01.06.01.02` 胚胎发育与形态发生 / Embryogenesis and morphogenesis
        - `E01.06.01.03` 生殖细胞与受精 / Gametogenesis and fertilization
        - `E01.06.01.04` 器官发生与发育调控 / Organogenesis
      - `E01.06.02` 组织形成与多细胞系统 / Multicellular organization
        - `E01.06.02.01` 组织空间组织与微环境 / Tissue spatial organization
        - `E01.06.02.02` 多细胞协作与组织稳态 / Multicellular coordination
        - `E01.06.02.03` 多组学整合与细胞系统动态 / Integrated omics and cellular dynamics
    - `E01.07` 整体生理与生物体功能 / Organismal Physiology and Function
      - `E01.07.01` 器官系统生理 / Organ-system physiology
        - `E01.07.01.01` 循环与呼吸生理 / Cardiovascular and respiratory physiology
        - `E01.07.01.02` 消化、营养与代谢生理 / Digestive and metabolic physiology
        - `E01.07.01.03` 内分泌与稳态 / Endocrine regulation and homeostasis
        - `E01.07.01.04` 运动、排泄及器官功能 / Motor, renal and organ physiology
      - `E01.07.02` 整合生理与生命周期 / Integrative physiology
        - `E01.07.02.01` 整体衰老与生命周期 / Whole-organism ageing
        - `E01.07.02.02` 生物节律、应激与系统适应 / Biological rhythms and stress
      - `E01.07.03` 植物及大型藻类生命功能 / Plant and macroalgal function
        - `E01.07.03.01` 光合作用与植物特有生理 / Photosynthesis and plant physiology
        - `E01.07.03.02` 植物特有发育与繁殖 / Plant development and reproduction
        - `E01.07.03.03` 植物自然防御与环境响应 / Plant defence and environmental responses
      - `E01.07.04` 动物生命功能 / Animal biology
        - `E01.07.04.01` 脊椎动物整体生物学 / Vertebrate biology
        - `E01.07.04.02` 无脊椎动物整体生物学 / Invertebrate biology
        - `E01.07.04.03` 跨动物类群综合生物学 / Cross-animal-group integrated biology
      - `E01.07.05` 比较生物体组织与功能 / Comparative organismal biology
        - `E01.07.05.01` 比较解剖与功能形态 / Comparative anatomy and morphology
        - `E01.07.05.02` 比较生命周期及整体生物功能 / Comparative life histories and function
    - `E01.08` 神经活动、认知与行为 / Neural Activity, Cognition and Behaviour
      - `E01.08.01` 神经系统与认知机制 / Neural and cognitive mechanisms
        - `E01.08.01.01` 神经细胞与突触 / Neural cells and synapses
        - `E01.08.01.02` 神经环路与脑活动 / Neural circuits and brain activity
        - `E01.08.01.03` 神经计算与认知机制 / Neural computation and cognition
      - `E01.08.02` 生物行为与行为调控 / Biological behaviour
        - `E01.08.02.01` 运动与动作模式 / Locomotion and action patterns
        - `E01.08.02.02` 学习、记忆与决策行为 / Learning and decision behaviour
        - `E01.08.02.03` 社会行为与交流 / Social behaviour and communication
    - `E01.09` 免疫系统与生物防御 / Immune Systems and Biological Defence
      - `E01.09.01` 先天免疫 / Innate immunity
        - `E01.09.01.01` 先天免疫识别 / Innate immune recognition
        - `E01.09.01.02` 先天免疫细胞与效应机制 / Innate immune cells and effectors
        - `E01.09.01.03` 炎症与固有免疫信号 / Inflammatory and innate immune signalling
      - `E01.09.02` 适应性免疫 / Adaptive immunity
        - `E01.09.02.01` B细胞、抗体与体液免疫 / Humoral immunity
        - `E01.09.02.02` T细胞与细胞免疫 / Cellular immunity
        - `E01.09.02.03` 免疫受体、识别多样性及免疫记忆 / Immune repertoires and memory
      - `E01.09.03` 免疫调控与系统免疫 / Immune regulation
        - `E01.09.03.01` 免疫稳态与耐受 / Immune homeostasis and tolerance
        - `E01.09.03.02` 组织免疫及免疫微环境 / Tissue immunity
        - `E01.09.03.03` 系统免疫、免疫互作与动态响应 / Systems immunology
    - `E01.10` 微生物与病毒生命机制 / Microbial and Viral Mechanisms
      - `E01.10.01` 细菌与古菌 / Bacteria and archaea
        - `E01.10.01.01` 细菌及古菌特有结构与生理 / Bacterial and archaeal physiology
        - `E01.10.01.02` 微生物生长与代谢特征 / Microbial growth and metabolism
        - `E01.10.01.03` 微生物适应及遗传特性 / Microbial adaptation and genetics
      - `E01.10.02` 真菌与微型真核生物 / Fungi and microbial eukaryotes
        - `E01.10.02.01` 真菌生物学 / Fungal biology
        - `E01.10.02.02` 原生生物、微藻及其他微型真核生物 / Microbial eukaryote biology
      - `E01.10.03` 病毒生物学 / Viral biology
        - `E01.10.03.01` 病毒结构、基因组及生物学特性 / Viral biology
        - `E01.10.03.02` 病毒复制及生命周期 / Viral life cycles
        - `E01.10.03.03` 病毒—宿主互作与自然感染机制 / Virus–host interactions
  - `E02` 演化、生态与生物多样性科学 / Evolution, Ecology and Biodiversity Sciences
    - `E02.01` 生命演化与生物分类 / Evolution and Systematics
      - `E02.01.01` 分类、系统发育与生物多样性 / Taxonomy and systematics
        - `E02.01.01.01` 物种鉴定与分类 / Species identification and taxonomy
        - `E02.01.01.02` 系统发育与亲缘关系 / Phylogenetic relationships
        - `E02.01.01.03` 生物多样性清查与物种特征 / Biodiversity inventories and species traits
      - `E02.01.02` 生命历史与演化机制 / Evolutionary mechanisms
        - `E02.01.02.01` 生命起源与古生物学 / Origins of life and palaeobiology
        - `E02.01.02.02` 分子与比较进化 / Molecular and comparative evolution
        - `E02.01.02.03` 群体遗传与进化动力 / Population genetics and evolution
        - `E02.01.02.04` 自然选择与适应性进化 / Selection and adaptation
    - `E02.02` 种群、群落与生物互作 / Populations, Communities and Biotic Interactions
      - `E02.02.01` 种群、物种分布及群落过程 / Population and community processes
        - `E02.02.01.01` 种群动态 / Population dynamics
        - `E02.02.01.02` 群落结构、物种互作及食物网 / Community interactions and food webs
        - `E02.02.01.03` 生物地理与物种分布 / Biogeography and species distribution
      - `E02.02.02` 微生物组与微生物群落 / Microbiome ecology
        - `E02.02.02.01` 微生物群落组成与多样性 / Microbiome composition
        - `E02.02.02.02` 群落功能、互作及动态 / Microbial community function and dynamics
        - `E02.02.02.03` 宿主及环境关联微生物组 / Host- and environment-associated microbiomes
    - `E02.03` 生态系统、环境响应与保护 / Ecosystems, Environmental Responses and Conservation
      - `E02.03.01` 生态系统与环境过程 / Ecosystem and environmental processes
        - `E02.03.01.01` 生态系统功能与生物地球化学 / Ecosystem function and biogeochemistry
        - `E02.03.01.02` 生物—环境交互与环境变化 / Organism–environment interactions
        - `E02.03.01.03` 生态毒理学 / Ecotoxicology
        - `E02.03.01.04` 景观与空间生态学 / Landscape and spatial ecology
      - `E02.03.02` 保护、恢复及生态风险 / Conservation and restoration
        - `E02.03.02.01` 生物多样性保护 / Conservation biology
        - `E02.03.02.02` 生态恢复与退化评估 / Ecological restoration
        - `E02.03.02.03` 生物入侵及生态风险 / Biological invasions and ecological risk
  - `E03` 医学、药学与人类健康科学 / Medicine, Pharmaceutical and Human Health Sciences
    - `E03.01` 疾病机制与重大疾病科学 / Disease Mechanisms and Major Diseases
      - `E03.01.01` 基础医学与通用疾病机制 / General disease mechanisms
        - `E03.01.01.01` 通用病理与疾病机制 / General pathophysiology
        - `E03.01.01.02` 遗传病、罕见病与医学遗传 / Medical genetics and rare diseases
        - `E03.01.01.03` 跨疾病生物标志物与疾病模型 / Cross-disease biomarkers and models
      - `E03.01.02` 肿瘤科学 / Oncology
        - `E03.01.02.01` 肿瘤发生与分子机制 / Tumour biology
        - `E03.01.02.02` 肿瘤微环境与异质性 / Tumour microenvironment
        - `E03.01.02.03` 肿瘤诊疗与预后 / Cancer diagnosis, treatment and prognosis
      - `E03.01.03` 人类感染性疾病 / Human infectious diseases
        - `E03.01.03.01` 人类感染及疾病机制 / Human infection and pathogenesis
        - `E03.01.03.02` 临床感染与疾病诊断 / Clinical infectious disease
        - `E03.01.03.03` 感染治疗、预防及疾病结局 / Infection outcomes and interventions
    - `E03.02` 器官系统与专科医学 / Organ-system and Specialty Medicine
      - `E03.02.01` 内科及器官系统疾病 / Organ-system diseases
        - `E03.02.01.01` 心血管疾病 / Cardiovascular diseases
        - `E03.02.01.02` 呼吸系统疾病 / Respiratory diseases
        - `E03.02.01.03` 消化与肝胆疾病 / Gastroenterology and hepatology
        - `E03.02.01.04` 肾脏与泌尿系统疾病 / Renal and urinary disorders
        - `E03.02.01.05` 内分泌与代谢疾病 / Endocrine and metabolic diseases
        - `E03.02.01.06` 风湿、肌肉骨骼及结缔组织疾病 / Rheumatic and musculoskeletal diseases
        - `E03.02.01.07` 非肿瘤性血液疾病 / Non-malignant haematology
      - `E03.02.02` 神经及精神疾病 / Neurological and psychiatric diseases
        - `E03.02.02.01` 神经系统疾病 / Neurological disorders
        - `E03.02.02.02` 精神与心理健康疾病 / Psychiatric disorders
        - `E03.02.02.03` 神经退行性疾病及临床认知障碍 / Neurodegeneration and cognitive disorders
      - `E03.02.03` 生命周期相关医学 / Life-course medicine
        - `E03.02.03.01` 生殖健康及妇产医学 / Reproductive and maternal health
        - `E03.02.03.02` 儿童及新生儿医学 / Paediatrics
        - `E03.02.03.03` 老年综合征及老年医学 / Geriatric medicine
      - `E03.02.04` 其他临床专科 / Other clinical specialties
        - `E03.02.04.01` 口腔医学 / Dentistry
        - `E03.02.04.02` 皮肤病学 / Dermatology
        - `E03.02.04.03` 眼科学 / Ophthalmology
        - `E03.02.04.04` 耳鼻咽喉科学 / Otolaryngology
    - `E03.03` 临床诊疗与健康干预 / Clinical Care and Health Interventions
      - `E03.03.01` 外科、急诊与重症 / Surgical and critical care
        - `E03.03.01.01` 手术及临床操作研究 / Surgical procedures and outcomes
        - `E03.03.01.02` 急诊与重症监护 / Emergency and critical care
        - `E03.03.01.03` 麻醉与围术期医学 / Anaesthesia and perioperative medicine
      - `E03.03.02` 医学诊断及综合临床记录 / Clinical diagnostics and records
        - `E03.03.02.01` 跨疾病医学影像与诊断 / Clinical imaging and diagnostics
        - `E03.03.02.02` 检验、病理及分子诊断 / Laboratory and pathological diagnosis
        - `E03.03.02.03` 综合电子病历与临床表型 / Longitudinal clinical records and phenotypes
      - `E03.03.03` 康复、护理及医疗服务 / Rehabilitation and health services
        - `E03.03.03.01` 康复与功能恢复 / Rehabilitation
        - `E03.03.03.02` 护理及患者照护 / Nursing and care
        - `E03.03.03.03` 医疗服务与健康结局 / Health services and outcomes
      - `E03.03.04` 传统及整合医学临床研究 / Traditional and integrative clinical medicine
    - `E03.04` 治疗物质与药物科学 / Therapeutic Substances and Drug Sciences
      - `E03.04.01` 治疗靶点及药物发现 / Drug discovery
        - `E03.04.01.01` 治疗靶点与靶点验证 / Therapeutic targets
        - `E03.04.01.02` 化合物筛选与药物活性 / Drug screening and activity
        - `E03.04.01.03` 治疗性分子设计 / Therapeutic molecular design
      - `E03.04.02` 药理与药物作用 / Pharmacology
        - `E03.04.02.01` 药效学与作用机制 / Pharmacodynamics
        - `E03.04.02.02` 药物—靶点相互作用 / Drug–target interactions
        - `E03.04.02.03` 药物响应、选择性及耐药机制 / Drug response and resistance
      - `E03.04.03` 药物体内过程及安全性 / Pharmacokinetics and safety
        - `E03.04.03.01` 吸收、分布、代谢与排泄 / ADME
        - `E03.04.03.02` 药物毒理与安全性 / Drug toxicology and safety
        - `E03.04.03.03` 药物基因组学与个体药物响应 / Pharmacogenomics
      - `E03.04.04` 药剂、递送与药用资源 / Pharmaceutics and medicinal resources
        - `E03.04.04.01` 药物制剂、递送及释放 / Formulation and delivery
        - `E03.04.04.02` 药品制造、质量及稳定性 / Pharmaceutical quality and stability
        - `E03.04.04.03` 天然药物与传统药用物质 / Natural and traditional medicinal substances
    - `E03.05` 人群健康与疾病预防 / Population Health and Prevention
      - `E03.05.01` 人群疾病规律与监测 / Epidemiology and surveillance
        - `E03.05.01.01` 人群疾病分布及流行规律 / Population epidemiology
        - `E03.05.01.02` 疾病监测与传播研究 / Disease surveillance
      - `E03.05.02` 健康风险与预防干预 / Health risks and prevention
        - `E03.05.02.01` 环境、行为及职业暴露与健康 / Health exposures
        - `E03.05.02.02` 预防医学与公共卫生干预 / Preventive and public health interventions
  - `E04` 农业、动物健康与食品生命科学 / Agricultural, Animal Health and Food Life Sciences
    - `E04.01` 遗传资源与育种改良 / Genetic Resources and Breeding
      - `E04.01.01` 植物、林草及园艺育种 / Plant and forestry breeding
        - `E04.01.01.01` 作物遗传育种及种质 / Crop breeding and germplasm
        - `E04.01.01.02` 园艺种质与遗传改良 / Horticultural breeding
        - `E04.01.01.03` 林草种质及遗传改良 / Forest and grass germplasm
      - `E04.01.02` 动物与水产生物育种 / Animal and aquatic breeding
        - `E04.01.02.01` 动物遗传育种 / Animal breeding
        - `E04.01.02.02` 水产生物遗传与育种 / Aquatic breeding
    - `E04.02` 植物生产、表型与保护 / Plant Production, Phenotypes and Protection
      - `E04.02.01` 作物及园艺生产性状 / Plant production and traits
        - `E04.02.01.01` 作物生长与生产性状 / Crop growth and traits
        - `E04.02.01.02` 基因型—环境—表型及农艺研究 / Crop G×E×P and agronomy
        - `E04.02.01.03` 果蔬及园艺植物生理 / Horticultural physiology
        - `E04.02.01.04` 园艺栽培、品质及采后生物学 / Horticultural production and postharvest
      - `E04.02.02` 植物健康及农业保护 / Plant health and crop protection
        - `E04.02.02.01` 植物病害与病原互作 / Plant diseases
        - `E04.02.02.02` 农业害虫及杂草 / Agricultural pests and weeds
        - `E04.02.02.03` 抗性、防治及生物保护 / Crop protection and resistance
    - `E04.03` 动物、水产及林草生产系统 / Animal, Aquatic and Forestry Production Systems
      - `E04.03.01` 动物营养与生产 / Animal production
        - `E04.03.01.01` 动物营养、饲料及代谢 / Animal nutrition
        - `E04.03.01.02` 繁殖、生产性能与养殖福利 / Reproduction, productivity and welfare
      - `E04.03.02` 水产养殖及渔业 / Aquaculture and fisheries
        - `E04.03.02.01` 水产养殖、生长及生产环境 / Aquaculture and production environment
        - `E04.03.02.02` 渔业资源及种群利用 / Fisheries stock and utilization
      - `E04.03.03` 林草生产及利用 / Forestry and grassland production
        - `E04.03.03.01` 林木生长、营养及森林生产 / Forestry biology and production
        - `E04.03.03.02` 草地生产力、牧草与草地管理 / Grassland production and management
    - `E04.04` 动物医学与健康 / Veterinary Medicine and Animal Health
      - `E04.04.01` 非人类动物疾病 / Animal diseases
        - `E04.04.01.01` 动物传染病与动物源感染 / Animal infectious diseases
        - `E04.04.01.02` 非感染性动物疾病 / Non-infectious animal disorders
      - `E04.04.02` 动物诊疗、预防及比较医学 / Veterinary interventions and comparative medicine
    - `E04.05` 农业资源与可持续生产 / Agricultural Resources and Sustainability
      - `E04.05.01` 农业环境与资源过程 / Agricultural environmental processes
        - `E04.05.01.01` 农业土壤、营养及水分 / Agricultural soil, nutrients and water
        - `E04.05.01.02` 农业生态系统与环境过程 / Agroecosystems
      - `E04.05.02` 农业生产系统优化 / Agricultural system optimization
    - `E04.06` 食品科学与生物利用 / Food Science and Biological Utilization
      - `E04.06.01` 食品组成与品质 / Food composition and quality
        - `E04.06.01.01` 食品成分及营养组成 / Food composition and nutrients
        - `E04.06.01.02` 食品理化与感官性质 / Physicochemical and sensory properties
        - `E04.06.01.03` 食品生物活性与营养属性 / Food bioactivity and nutritional properties
      - `E04.06.02` 食品安全 / Food safety
        - `E04.06.02.01` 食品微生物及生物污染 / Food microbiology and contamination
        - `E04.06.02.02` 化学污染与食品安全风险 / Chemical contamination and safety
        - `E04.06.02.03` 食品真实性与科学溯源 / Food authenticity and traceability
      - `E04.06.03` 食品加工与保藏 / Food processing and preservation
        - `E04.06.03.01` 食品加工过程与品质变化 / Processing and quality changes
        - `E04.06.03.02` 食品发酵及生物加工 / Food fermentation and bioprocessing
        - `E04.06.03.03` 食品包装、储藏及保藏 / Food storage and preservation
  - `E05` 生物设计、工程与制造科学 / Biological Design, Engineering and Manufacturing Sciences
    - `E05.01` 生物分子与遗传元件设计 / Biomolecular and Genetic-part Design
      - `E05.01.01` 分子工程设计与性能验证 / Molecular engineering design and validation
      - `E05.01.02` 遗传元件与生物设计 / Genetic-part design
    - `E05.02` 人工细胞及生物系统工程 / Engineered Cellular and Biological Systems
      - `E05.02.01` 人工遗传系统及合成细胞 / Engineered genetic and cellular systems
        - `E05.02.01.01` 基因线路与人工遗传系统 / Genetic circuits and engineered genetic systems
        - `E05.02.01.02` 人工细胞及合成生命系统 / Synthetic cellular systems
      - `E05.02.02` 代谢、菌株及生物合成工程 / Metabolic and strain engineering
        - `E05.02.02.01` 代谢网络工程 / Metabolic engineering
        - `E05.02.02.02` 工程细胞及菌株性能 / Strain engineering
        - `E05.02.02.03` 生物合成与工程生产率 / Biosynthesis and engineered productivity
    - `E05.03` 多细胞工程与生物材料 / Multicellular Engineering and Biomaterials
      - `E05.03.01` 细胞及类器官组织工程 / Cell and tissue engineering
        - `E05.03.01.01` 工程化细胞系统 / Cell engineering
        - `E05.03.01.02` 类器官与组织工程 / Organoid and tissue engineering
      - `E05.03.02` 生物材料与生物界面 / Biomaterials and interfaces
    - `E05.04` 生物过程、制造及工程应用 / Bioprocessing and Engineering Applications
      - `E05.04.01` 生物制造过程 / Biomanufacturing processes
        - `E05.04.01.01` 发酵及细胞培养过程 / Fermentation and cell culture processes
        - `E05.04.01.02` 生物反应器及过程控制 / Bioreactors and process control
        - `E05.04.01.03` 生物产品质量与制造优化 / Bioproduct quality and manufacturing optimization
      - `E05.04.02` 环境生物工程与修复 / Environmental bioengineering
  - `E06` 生命科学研究方法与计算科学 / Life Science Methodology and Computational Science
    - `E06.01` 科学观测与测量方法 / Scientific Observation and Measurement
      - `E06.01.01` 组学及空间测量技术 / Omics and spatial measurement
        - `E06.01.01.01` 测序与组学测量技术 / Sequencing and omics assays
        - `E06.01.01.02` 生物成像与空间测量 / Biological imaging methods
      - `E06.01.02` 物理化学测量及计量标准 / Biophysical measurement and metrology
        - `E06.01.02.01` 生物传感及物理化学测量 / Biosensing and biophysical measurement
        - `E06.01.02.02` 实验测量标准与技术验证 / Metrology and method validation
    - `E06.02` 科学计算与系统建模 / Scientific Computation and System Modelling
      - `E06.02.01` 数据分析、推断及整合 / Data analysis and inference
        - `E06.02.01.01` 序列及组学分析方法 / Sequence and omics analysis
        - `E06.02.01.02` 统计推断与因果分析 / Statistical and causal inference
        - `E06.02.01.03` 数据整合及跨模态分析 / Data integration and multimodal analysis
      - `E06.02.02` 仿真及多尺度建模 / Simulation and multiscale modelling
        - `E06.02.02.01` 分子模拟方法 / Molecular simulation methods
        - `E06.02.02.02` 细胞及生理系统模拟方法 / Cellular and physiological modelling
        - `E06.02.02.03` 跨尺度生命系统建模 / Multiscale biological modelling
    - `E06.03` 科学人工智能与自主科研 / Scientific AI and Autonomous Research
      - `E06.03.01` 生物科学学习模型及能力验证 / Biological AI models and evaluation
        - `E06.03.01.01` 生命科学基础模型及学习方法 / Biological foundation models
        - `E06.03.01.02` 科学模型训练与能力评测 / Scientific model evaluation
        - `E06.03.01.03` 科学模型可解释性、可靠性及泛化 / Interpretability, reliability and generalization
      - `E06.03.02` 科研智能、主动学习与自动化 / Autonomous scientific research
        - `E06.03.02.01` 科研 Agent、科学推理及假设生成 / Scientific agents and hypothesis reasoning
        - `E06.03.02.02` 科研工作流与自动化实验系统 / Scientific workflows and laboratory automation
        - `E06.03.02.03` 主动学习与实验设计方法 / Active learning and experimental design
    - `E06.04` 科学数据、知识及研究标准 / Scientific Data, Knowledge and Standards
      - `E06.04.01` 知识表示与数据标准 / Knowledge representation and data standards
        - `E06.04.01.01` 科学本体与知识表示 / Scientific ontologies and knowledge representation
        - `E06.04.01.02` 数据标准、元数据及溯源方法 / Metadata and provenance standards
      - `E06.04.02` 数据质量、治理及复用 / Data quality and reuse
  - `E00` 跨领域综合资源 / Cross-domain Integrated Resources
    - `E00.01` 综合生命科学资源 / Integrated Life Science Resources
      - `E00.01.01` 综合科学图谱 / Integrated scientific atlases
      - `E00.01.02` 综合科学文献语料 / Cross-domain scientific corpora
      - `E00.01.03` 综合科学知识资源 / Integrated scientific knowledge resources

## 7. 双向映射与结构验证

本次重新生成后的计数：

| 统计项 | A | E |
|---|---:|---:|
| 根节点 | 1 | 1 |
| L1（含辅助类） | 15 | 7 |
| L2 | 72 | 33 |
| L3 | 222 | 83 |
| L4 | 0 | 208 |
| 总节点 | 310 | 332 |
| 末端研究主题 | 222 | 221 |

映射：226条；equivalent 211、narrower_than 9、broader_than 6（方向 A→E）。E→A 反转包含方向。映射端点全部存在且均为末端节点；无重复映射对；双方均无未映射末端；父级存在且深度递减。以上结构计数与报告一致。不得将结构检查解释为科学互斥性或学科覆盖完整性证明。

重要差异：微生物群落 A12.04 → E02.02.02；药学 A13 → E03.04；食品科学 A14 → E04.06；农业育种在 E04.01 重组；E01.02.01 将 A01.04.01 拆成三类；E01.05.02 将 A03.02.03 拆成三类；E05.01.01 合并 A09.02 的三个主题。其他合并终点包括 E01.03.03、E03.03.04、E05.04.02。E00 和 A00 是综合辅助类，不是独立学科。

## 8. 边界修订与压力测试

- `A01.02.01,A01.02.02,A01.02.03`：变异位点与单倍型可能描述同一批样本。按主要表达变异位点还是单倍型及其关系区分。
- `A02.03.01,A02.03.02`：A02.03.01 限定为非复合物结构研究；A02.03.02 以复合物及结合空间关系为核心。
- `A03.02,A04.04`：细胞衰老与整体衰老按直接科学问题区分。
- `A05.02.03`：将原名称“动物类群特有生命机制”修订为“跨动物类群综合生物学”；按研究类群覆盖范围划分。
- `A06.02,A01.03`：群体遗传与一般遗传按演化过程中的遗传组成变化与遗传传递、性状机制区分。
- `A07.05.01,A07.05.03`：A07.05.01 限定非神经退行性神经系统疾病；A07.05.03 保留神经退行性疾病。
- `A07.06`：只有生命周期相关问题是研究核心时才归入生命周期医学。
- `A08.01,A05.01`：按是否以生产性状、育种及农艺研究目标为核心区分。
- `A10.04,A10.05`：通用模型能力评测归 A10.04；专门面向 Agent 工作能力的评测归 A10.05。
- `A11.02.01,A11.02.02,A11.02.03`：A11.02.03 主要收录免疫受体多样性、跨细胞类型的免疫记忆及识别关系。

以下保留原报告归属，不代表已复核数据资产身份或已验收。

| 资源 | A | E | 判断 |
|---|---|---|---|
| T2T-CHM13v2.0 | A01.01.01 | E01.01.01.01 | 参考基因组 |
| Rice Super Pangenome 组装子集 | A01.01.02 | E01.01.01.02 | 泛基因组 |
| Tara Oceans 群落功能数据 | A12.04.02 | E02.02.02.02 | 微生物群落功能 |
| GSE132465 | A07.02.02 | E03.01.02.02 | 肿瘤微环境 |
| OpenGenome2 | A01.01 | E01.01.01 | 综合基因组序列资产 |
| AlphaGenome 调控专题资源 | A01.04 | E01.02.01 | 功能基因组调控 |
| PDB 完整实验结构快照 | A02.03 | E01.04.01 | 单体及复合物结构综合资产 |
| AlphaFold 人类预测结构 | A02.03.01 | E01.04.01.01 | 非复合物预测结构 |
| RFdiffusion 实验验证记录 | A09.02.03 | E05.01.01 | 工程化分子性能验证 |
| ATLAS 分子动力学 | A02.03.03 | E01.04.02 | 分子构象动态 |
| Tahoe-100M | A03.02.03 | E01.05.02.04 | 非遗传性细胞扰动 |
| HEST-1k | A03.04.01 | E01.06.02.01 | 组织形态与空间表达 |
| 10x PBMC Multiome 技术示范 | A10.01.01 | E06.01.01.01 | 组学测量技术示范 |
| ProteinGym 蛋白质功能子集 | A02.02.01 | E01.03.01.01 | 蛋白质功能与突变效应 |
| PrimeKG | A07 | E03 | 精准医学综合知识资源 |
| G2F | A08.01.03 | E04.02.01.02 | 作物遗传—环境—表型关系 |
| TreeOfLife-10M | A06.01.01 | E02.01.01.01 | 生物分类及识别 |
| GeoLifeCLEF | A06.03.03 | E02.02.01.03 | 物种空间分布 |
| BacterAI 生长测量 | A12.01.02 | E01.10.01.02 | 微生物生长与代谢 |
| LAB-Bench | A10.04.02 | E06.03.01.02 | 科学模型能力评测 |
| 综合生命科学开放文献语料 | A00.01.02 | E00.01.02 | 跨领域文献资源 |
| MIMIC-IV v3.1 | A07.08.03 | E03.03.02.03 | 综合临床记录 |
| USDA SR Legacy | A14.01.01 | E04.06.01.01 | 食品营养成分 |
| 四腔心脏疾病虚拟队列 | A07.04.01 | E03.02.01.01 | 心血管疾病研究 |
| 小鼠原肠胚形成与早期器官发生图谱（E-MTAB-6967） | A03.03.02 | E01.06.01.02 | 胚胎发育过程中不同细胞状态及时间变化 |
| RAM Legacy Stock Assessment Database v4.66 | A08.07.03 | E04.03.02.02 | 渔业资源利用背景的种群评估 |
| TRY Plant Trait Database Version 7 | A06.01.03 | E02.01.01.03 | 跨植物类群的生物功能性状及多样性 |
| WAHIS 动物传染病专题记录 | A08.06.01 | E04.04.01.01 | 动物疾病发生及监测 |
| GenomeTrakr 食品来源病原体记录 | A14.02.01 | E04.06.02.01 | 食品安全相关病原体基因组及来源信息 |

## 9. 后续审查重点与阶段状态

- 先同步 G1 双轨决定及 Phase 02 原始矩阵；保留 Codex 独立研究结果。
- 本包不是生产标准。原报告的节点定义未全部独立撰写，权威末端映射未完成，临床、免疫、发育、农业等领域需要专业审查。A05.02.03 根据正文后置修订采用“跨动物类群综合生物学”，原名保留，英文新译名属于重建补充。
- 原报告 LAB-Bench 与 Agent 专项评测归属规则存在冲突，后续对照 A10.05.01/E06.03.02.01；四腔心脏虚拟队列 v2 尚未由 Codex 确认，不将历史试判视作正式归属。其余未重新核验的资产同样只作测试输入。
- 对所有节点进行独立定义与收录、排除、同级一致性、父子包含关系审查；逐节点核验权威标准，核对跨标准映射关系与版本；不得依据名称相似虚构等价。
- 逐条检查226条预设语义关系，允许增加部分重叠或相关关系，不以固定数量作为验收要求；一对多资产归属须独立判定。
- 复核29组压力测试并补充覆盖不足方向，保存证据和差异记录；构建基于统一 JSON 的交互分类树，支持全层级浏览、检索与双向映射。
- 工程验证后更新 MASTER_PLAN、TASK_TRACKER、DECISIONS 和证据注册表，提交独立审查结果，确认后再开展 Phase 05。不得将文件生成或本次结构检查等同于正式验收。

