# 生命科学 AI 关键数据集建设方案

面向我国从事科学智能研究的高校、院所与科研机构

研究以数据能回答的科学问题和可核验的发行边界组织目录。推荐一套 E 标签体系。E 用科学内容确定主路径，用数据类型和事实字段补充检索。报告分别说明分类标准、数据来源与真实发行标注。

正文按 20 类列出 40 个具体发行，实证覆盖 E 的六个科学一级类。完整 E 字典和发行标注见随附工作簿。

## 一、E 分类的定义与判据

| 一级类 | 定义 | 归类例与边界 |
| --- | --- | --- |
| E01 · 生命组成、机制与功能科学 | 主要交付回答自然生命系统由什么构成、如何组织、运行和变化。 | 参考基因组、组织表达、器官生理、发育状态；人类疾病或农业生产是主终点时进入对应应用类。 |
| E02 · 演化、生态与生物多样性科学 | 主要交付描述亲缘历史、种群或群落、栖息地及生物与环境关系。 | 分类名录、系统发育、群落调查；作物单位面积产量按农业生产主题。 |
| E03 · 医学、药学与人类健康科学 | 主要交付围绕人群健康、疾病机制、诊断、治疗物质、疗效或安全性。 | 肺癌 CT 随肿瘤队列归类；通用分割方法的独立评测另判断。 |
| E04 · 农业、动物健康与食品生命科学 | 主要交付围绕农业、林牧渔生产、动物健康或食品组成、品质与利用。 | 作物收获面积和产量、兽医监测、食物成分；通用参考坐标可归 E01。 |
| E05 · 生物设计、工程与制造科学 | 主要交付验证人为设计的生物相关产品、材料或过程的性能。 | 以材料耐久性、界面性能、工程产出等作为目标；只记录自然材料性状时回看实际科学主题。 |
| E06 · 生命科学研究方法与计算科学 | 主要交付是测量或计算方法、独立验证与评分、科学本体或数据标准。 | 用医学影像构成的独立方法评测可归 E06；病例成像只是使用了某种成像方法时仍循科学主题。 |
| E00 · 跨领域综合资源（辅助） | 仅用于跨多个一级领域、发行边界整体且按内容拆分会破坏科学完整性的资产。 | 多个主题、有不同格式或证据不足，均需继续判断具体范围。 |

### 遇到交叉资产，如何判主类

1. **确定资产范围**　以 DOI、登录号和发行或可单独引用的组件为最小可追溯边界。先读发布说明、文件清单与必要的专业文档。
2. **读出主问题**　按数据的主要研究问题、观测对象、交付内容和使用上下文，依上表选择一级类。格式、平台、物种和模型用途作为标签字段。
3. **区分内容与方法**　若可引用资产专门交付评分、对照或标准，并以方法为评价对象，归 E06。普通观测数据可用来评估模型，观测数据仍按其科学主归。
4. **处理混合边界**　若一个发行含可独立定位的病例影像、评测参考和派生结果，可为组件分别编目。只能整体编目时按主要交付归一条主路径。
5. **保持可审查**　记录实际证据和可疑替代路径，选择有证据支持的最深节点。解释不了子类时先保留父级，发布后允许迁移和保留旧号。

例如，同属胸部 CT，LIDC-IDRI 以肺结节阅片与诊断证据为主，归跨疾病医学影像与诊断。NSCLC-Radiomics 以明确的肺癌队列、治疗前影像与结局背景为主，归肿瘤诊疗与预后。CT 类型标签保持可横向检索。

## 二、应收录的数据类型和获取来源

本稿在分子、组织、个体、人群、生产、群落和研究方法尺度组织 20 个有实际发行证据的编目类型。每类给出两个可独立定位的发布示范，共 40 项。类型以主要交付物和观测单位界定。同一类型可出现在不同 E 分支。

| E 科学类 | 本版有实际发行支持的数据类型 |
| --- | --- |
| E01 · 生命组成、机制与功能科学 | 参考基因组组装、实验测定的大分子三维结构、基因表达测量、植物物候与发育过程复测、蛋白丰度定量、代谢物剖面测量、生物体形态与影像表型 |
| E02 · 演化、生态与生物多样性科学 | 野外生物群落观测、生态过程模型与格网估计、分类名录与物种名称骨架 |
| E03 · 医学、药学与人类健康科学 | 带人工标注的胸部 CT、带参考标注的临床心电波形、人群健康调查与监测、上市后药物不良事件报告、临床试验聚合结果 |
| E04 · 农业、动物健康与食品生命科学 | 作物生产与产量统计、食品成分与营养测量 |
| E05 · 生物设计、工程与制造科学 | 齿科生物材料及器件性能 |
| E06 · 生命科学研究方法与计算科学 | 生物科学本体与受控术语、独立生物医学影像基准 |

研究中的 698 项需求保留候选身份。用于检查覆盖的观测形式包括表示、测量、影像或信号、纵向变化、配对观测、临床事件、预测模拟、注释、证据与文献、集合、质量与阴性结果、治理、基准评测。候选需求、证据角色和正式类型分别记录。

| 数据类型 | 收录与获取对象 | 代表性入口 | 具体获取 |
| --- | --- | --- | --- |
| 参考基因组组装 | 可定位的参考组装及对应注释发行，记录组装与注释各自版本。 | [NCBI Datasets Genome](https://www.ncbi.nlm.nih.gov/datasets/genome/)、[国家基因组科学数据中心 GWH](https://ngdc.cncb.ac.cn/gwh/) | [REF-01](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/)、[REF-02](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) |
| 实验测定的大分子三维结构 | 有实验测定依据并发布坐标的结构记录。示范限独立 PDB 结构条目。 | [RCSB PDB](https://www.rcsb.org/) | [STR-01](https://files.rcsb.org/download/1MBO.cif)、[STR-02](https://files.rcsb.org/download/2CBA.cif) |
| 基因表达测量 | 有物种、组织或细胞背景及测定平台的实测表达矩阵。 | [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/)、[10x Genomics 公开数据集](https://www.10xgenomics.com/datasets)、[国家基因组科学数据中心 GSA](https://ngdc.cncb.ac.cn/gsa/) | [EXP-01](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/GSE5630_series_matrix.txt.gz)、[EXP-02](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz) |
| 带人工标注的胸部 CT | 与胸部 CT 配对的放射科医师或放疗医师标注。示范分别覆盖肺结节与肺癌。 | [The Cancer Imaging Archive](https://www.cancerimagingarchive.net/browse-collections/) | [IMG-01](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia)、[IMG-02](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia) |
| 带参考标注的临床心电波形 | 临床 ECG 波形和可对应的参考标注，记录导联或通道、采样率和时长。 | [PhysioNet](https://physionet.org/) | [ECG-01](https://physionet.org/content/ptb-xl/1.0.3/#files-panel)、[ECG-02](https://physionet.org/content/mitdb/1.0.0/#files-panel) |
| 野外生物群落观测 | 按调查规程获取的物种或群落测量，有地点、时间和明确的观察尺度。 | [NEON 数据产品目录](https://data.neonscience.org/data-products/explore) | [ECO-01](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026)、[ECO-02](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) |
| 生物科学本体与受控术语 | 可独立分发的生物学术语体系及语义关系，用以组织和识别科学对象。 | [OBO Foundry](https://obofoundry.org/)、[EMBL-EBI OLS](https://www.ebi.ac.uk/ols4/) | [ONT-01](https://purl.obolibrary.org/obo/uberon/releases/2026-11-05/uberon.owl)、[ONT-02](https://purl.obolibrary.org/obo/po/releases/2026-01-09/po.owl) |
| 作物生产与产量统计 | 汇总面积、单位面积产量、总产量及所处统计范围。 | [USDA NASS / ESMIS](https://esmis.nal.usda.gov/publication/crop-production-annual-summary)、[Statistics Canada 农业](https://www.statcan.gc.ca/en/subjects-start/agriculture_and_food) | [CRP-01](https://esmis.nal.usda.gov/sites/default/release-files/k3569432s/nk324887m/4j03ft278/cropan25.zip)、[CRP-02](https://www150.statcan.gc.ca/n1/tbl/csv/32100359-eng.zip) |
| 食品成分与营养测量 | 固定食品成分表，含食物身份、营养成分或矿物质数值。 | [USDA FoodData Central](https://fdc.nal.usda.gov/download-datasets/)、[英国政府 CoFID](https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid) | [FCP-01](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip)、[FCP-02](https://assets.publishing.service.gov.uk/media/60538b91e90e07527df82ae4/McCance_Widdowsons_Composition_of_Foods_Integrated_Dataset_2021..xlsx) |
| 植物物候与发育过程复测 | 直接记录花芽、开花及其他发育阶段的状态或比例，保留实际观察时间。 | [NEON 数据产品目录](https://data.neonscience.org/data-products/explore)、[Harvard Forest 数据档案](https://harvardforest.fas.harvard.edu/harvard-forest-data-archive) | [PHE-01](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026)、[PHE-02](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-hfr.3.37) |
| 蛋白丰度定量 | 带组织背景、分析单位和计量说明的蛋白定量。 | [EMBL-EBI PRIDE](https://www.ebi.ac.uk/pride/) | [PRO-01](https://www.ebi.ac.uk/pride/archive/projects/PXD013868)、[PRO-02](https://www.ebi.ac.uk/pride/archive/projects/PXD010154) |
| 代谢物剖面测量 | 样本、代谢特征及定量方式可以对应的代谢剖面。 | [NIH Metabolomics Workbench](https://www.metabolomicsworkbench.org/) | [MTB-01](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST003895)、[MTB-02](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST002060) |
| 生物体形态与影像表型 | 可追溯到个体的形态图像、点云或器官区域标注。 | [University of Bonn Pheno4D](https://www.ipb.uni-bonn.de/data/pheno4d/)、[IPPN](https://www.plant-phenotyping.org/datasets-overview) | [MOR-01](https://www.ipb.uni-bonn.de/html/projects/Pheno4D/Pheno4D.zip)、[MOR-02](https://www.plant-phenotyping.org/datasets-download) |
| 人群健康调查与监测 | 清楚定义抽样范围、测量或自报变量和调查时段的人群调查。 | [CDC NHANES](https://wwwn.cdc.gov/nchs/nhanes/)、[CDC BRFSS](https://www.cdc.gov/brfss/) | [POP-01](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BPXO_L.xpt)、[POP-02](https://www.cdc.gov/brfss/annual_data/2023/files/LLCP2023XPT.zip) |
| 上市后药物不良事件报告 | 公众和专业报告经监管部门编目后公开的不良事件或安全随访。 | [FDA openFDA](https://open.fda.gov/apis/drug/event/)、[Canada Vigilance](https://www.canada.ca/en/health-canada/services/drugs-health-products/medeffect-canada/canada-vigilance-program.html) | [ADR-01](https://download.open.fda.gov/drug/event/2024q4/drug-event-0001-of-0028.json.zip)、[ADR-02](https://www.canada.ca/content/dam/hc-sc/migration/hc-sc/dhp-mps/alt_formats/zip/medeff/databasdon/extract_extrait.zip) |
| 临床试验聚合结果 | 注册系统正式发布的干预结果，带比较组、终点和实际参与者数量。 | [ClinicalTrials.gov](https://clinicaltrials.gov/)、[ClinicalTrials.gov API](https://clinicaltrials.gov/data-api/about-api) | [CTR-01](https://clinicaltrials.gov/api/v2/studies/NCT01072500)、[CTR-02](https://clinicaltrials.gov/api/v2/studies/NCT00017953) |
| 齿科生物材料及器件性能 | 为齿科材料或植入器件进行的力学、配合、强度或硬度测试。 | [SciELO Data / Figshare](https://scielo.figshare.com/)、[Zenodo](https://zenodo.org/) | [BMT-01](https://ndownloader.figshare.com/files/27207964)、[BMT-02](https://zenodo.org/api/records/5569184/files/Flexural%20strength%20%28FS%29.xlsx/content) |
| 独立生物医学影像基准 | 有独立命名、任务边界和明确参考标签或评估设置的基准发行。 | [AWS Registry of Open Data](https://registry.opendata.aws/msd/)、[MedMNIST](https://medmnist.com/) | [BCH-01](https://msd-for-monai.s3.us-west-2.amazonaws.com/Task09_Spleen.tar)、[BCH-02](https://zenodo.org/api/records/10519652/files/retinamnist.npz/content) |
| 生态过程模型与格网估计 | 用于描述生态过程的明确模型输出、估算网格和经过声明的时间范围。 | [NASA Earthdata](https://search.earthdata.nasa.gov/)、[Dryad](https://datadryad.org/) | [SIM-01](https://search.earthdata.nasa.gov/search/granules?p=C2565791034-LPCLOUD)、[SIM-02](https://datadryad.org/api/v2/versions/197429/files) |
| 分类名录与物种名称骨架 | 有固定发布、接受名和异名关系的植物或多界分类名录。 | [World Flora Online](https://wfoplantlist.org/)、[GBIF](https://www.gbif.org/) | [TAX-01](https://zenodo.org/api/records/20782718/files/wfo_plantlist_2026-06.zip/content)、[TAX-02](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/backbone.zip) |

全域覆盖按两个维度理解。E 负责学科与科学目的，类型描述实际交付，证据状态供横向筛选。例如独立发布的成像、时序、分类名录或模型输出，均可在有相同交付粒度时跨研究领域使用同一类型标签。同一研究中若组件能独立定位，就随自己的范围编目。

对照 698 项历史需求还可识别空间与显微成像、多模态配对、细胞和个体表型、专项畜牧水产、实验条件与响应、科学证据与文献、独立质量或失败档案等细分范围。当前证据能支撑上表的逐类示范。更细类型依其独立发行、观测单位和证据分别验收。

## 三、E 标签体系与两例标注

### 检索号和标签字段

检索号为「E 轨 · 逐级短助记段 · 数据类型短码」。每段以三个字母或字母数字组合为主，同一父节点冲突时追加两位消歧号。层级边界以点标识，字典保存短码、中文释义、原节点编号和父级前缀。例如拟南芥参考组装用 `E.MEC.HER.GNO.RFG.ASM`，可从 `E.MEC.HER` 核对遗传信息分支，末段 `ASM` 表示参考组装。检索时用完整段前缀聚合，发行号或 DOI 另存。试行编号绑定 E 研究基线版本。

通用字段包括具体发布、资产边界、主分类、对象、观测单位、规模与统计分母、方法或上下文、格式、访问、权利、原始证据。字段值体现发行商声明，权利和版本缺证时保留待核，并在工作簿登记来源。

| 类型 | 观测单位 | 排除范围 | 专属数据标签 |
| --- | --- | --- | --- |
| 参考基因组组装 | 指定登录号和版本的组装发行，内含染色体或序列组件 | 原始读段、独立变异队列、以育种性状为主的研究数据。 | 物种及 TaxID、品种或生态型、assembly accession.version、组装级别、染色体数、总长度 bp、注释版本 |
| 实验测定的大分子三维结构 | 一条指定修订的 PDB 结构沉积记录 | 纯预测模型、模拟轨迹及以相互作用测定为主要交付的记录。 | 分子及来源物种、PDB ID、条目修订、测定方法、分辨率 Å、聚合物实体数、坐标格式 |
| 基因表达测量 | 基因或探针与生物样品或单细胞对应的表达测量 | 参考序列、只有基因集富集结果的工作、模型生成的未实测矩阵。 | 组织/细胞、测定方式、行列粒度、样品/细胞/供者分别计数、基因或探针索引、处理版本 |
| 带人工标注的胸部 CT | 影像病例及可回链到同一病例或影像序列的人工标注 | 只有影像目录、没有对应标注的 CT，及来源未明的模型生成标注。 | 受试者/病例、解剖部位、CT、影像格式、标注结构和来源、结节或诊断对象、使用限制 |
| 带参考标注的临床心电波形 | 一次心电记录，按记录级或逐拍参考标注 | 只有心率汇总或症状描述的资料、合成波形和缺少关联键的独立标签表。 | 导联或通道、采样率 Hz、记录时长、受试者和记录数、人工标注粒度、波形格式 |
| 野外生物群落观测 | 可定位的调查事件/样方中的物种检测、计数或盖度观测 | 无调查规程的汇总榜单、模型预测丰度及未经证明的缺报转零。 | 分类单元、站点、时间、点位/样方、计数/出现/盖度、调查规程、发行和探测条件 |
| 生物科学本体与受控术语 | 具有版本的术语节点、定义和关系 | 仅记录自然对象的观测，或只提供在线搜索接口而无版本化术语内容。 | 本体版本 IRI、类或关系标识、术语语义范围、表示格式、发布权利 |
| 作物生产与产量统计 | 作物 × 统计地理单元 × 农业年度 | 地块级原始观测、品种试验效应或未分层的价格统计。 | 作物种类、地理层级、农业年度、面积类型、产量单位、估计发布日 |
| 食品成分与营养测量 | 定义食品/样品 × 成分 × 定量基准 | 仅有膳食问卷或成分数据库主页。 | 食品编码、营养项、含量和单位、样品或基准质量、版本及估算来源 |
| 植物物候与发育过程复测 | 观察日 × 植物个体或定义斑块 × 发育阶段 | 推算的开始日、日间环境条件表或纯模型生长曲线。 | 植物个体/斑块、观察日、阶段、状态值或比例、观察规程、派生标记 |
| 蛋白丰度定量 | 蛋白或蛋白组 × 样本的信号或绝对量 | 纯氨基酸序列、单独修饰位点集合或装置验证。 | 分子标识、样品、测定平台、定量形式、相对/绝对量、定量单位 |
| 代谢物剖面测量 | 样本 × 经标识的代谢物或代谢特征 | 只提供代谢通路示意、纯预测结果或个体资料未获许可的其他组件。 | 样本、物种或群体、代谢物 ID、检测方法、相对量或绝对量、测量时间 |
| 生物体形态与影像表型 | 个体 × 图像或点云 × 日期/器官区域 | 图像采集设备说明、独立评测分数及未经测量的面积、产量等结论。 | 物种或对象、图像或点云、个体和时点、空间量纲、器官标注与范围 |
| 人群健康调查与监测 | 抽样参与者 × 测次或问卷条目 | 单中心临床病历、无抽样信息的健康指标或反复跟踪的主张无证。 | 抽样框、调查时段、主体级别、加权信息、测量/自报、缺失及排除条件 |
| 上市后药物不良事件报告 | 一次报告或其公开的版本以及相关事件 | 临床确证风险、流行率分母、仅有药品类别目录。 | 报告主体、报告日期、报告版本、事件术语、暴露来源、提交方、随访与重复状态 |
| 临床试验聚合结果 | 研究 × 干预组 × 终点 × 观察时点 | 仅有注册方案、招募期条目或无法核实的个体级数据。 | 注册号、设计、比较组、观察终点、时点、分母、统计量及汇总层级 |
| 齿科生物材料及器件性能 | 指定材料样品或器件组 × 力学性状 | 只因材料有植物来源的普通材料，患者治疗结局或未验证的产品宣称。 | 器件或材料、比较组、测试条件标识、性能项、量纲、记录层级 |
| 独立生物医学影像基准 | 基准任务 × 图像样本 × 发布方定义的参考结果和划分 | 普通观测影像、未保存原始评估边界的训练集合或论文榜单。 | 任务、成像维度、参考结果类型、采样/划分、版本、发布方的评价范围 |
| 生态过程模型与格网估计 | 具名模型变量 × 网格或时间 × 情景 | 原始遥感波段、独立实地观测、以比较模型为主的评测发行。 | 模型或产品、变量及单位、格网、时间步、情景、原证关系、计算来源 |
| 分类名录与物种名称骨架 | 学名或分类单元 × 分类地位/接受名及层级关系 | 仅有出现记录、未固化版本的入口或无术语层级的词表。 | 学名、层级、接受状态、标识、同物异名、版本、引用和纳入范围 |

### E 标签示范

#### 参考基因组组装 · ASM

**REF-01 · 拟南芥 TAIR10.1**

TAIR 提交，NCBI RefSeq 分发 · GCF_000001735.4 · TAIR10.1，组装发布 2018-03-15，注释发布 2022-10-20。

- **E 标签**　`E.MEC.HER.GNO.RFG.ASM`（E01.01.01.01），生命科学 > 生命组成、机制与功能科学 > 遗传信息与传递 > 基因组组织 > 参考基因组与组装结构。科学内容是遗传信息组织及固定坐标。
- **对象与观测单位**　Arabidopsis thaliana，Columbia，TaxID 3702。植物参考组装及该组装的序列组件。规模及分母为 5 条染色体，119,146,348 bp。
- **上下文与权利**　染色体级组装，TAIR / Araport 注释独立记录。格式 基因组 FASTA，注释 GFF。公开获取。专属许可待核，按 NCBI 政策及提交方条款判断复用。报告明确为参考组装。注释日与组装日分别记录。

公开目录，可按固定登录号取件。 [发行原页](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000001735.4/) · [获取入口](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/) · [身份、物种、长度、组装及注释版本](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCF_000001735.4/dataset_report) · [获取、格式](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/) · [权利范围](https://www.ncbi.nlm.nih.gov/home/about/policies/)

**REF-02 · 日本晴水稻 IRGSP-1.0**

NIAS 提交，NCBI GenBank 分发 · GCA_001433935.1 · IRGSP-1.0，组装发布 2015-10-10，所列注释发布 2024-04-04。

- **E 标签**　`E.MEC.HER.GNO.RFG.ASM`（E01.01.01.01），生命科学 > 生命组成、机制与功能科学 > 遗传信息与传递 > 基因组组织 > 参考基因组与组装结构。观察对象为基因组组织，资产未交付农业生产结局。
- **对象与观测单位**　Oryza sativa Japonica Group，Nipponbare，TaxID 39947。植物参考组装及该组装的序列组件。规模及分母为 12 条染色体，373,795,655 bp。
- **上下文与权利**　染色体级 GenBank 组装，配对 RefSeq 状态及组件有差异。格式 基因组 FASTA，注释 GFF。公开获取。专属许可待核，按 NCBI 政策及提交方条款判断复用。GenBank 记录登录页为 current，同名配对 RefSeq 已 suppressed，不能互换，亦不宣称是物种最新组装。

公开目录，可按固定登录号取件。 [发行原页](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001433935.1/) · [获取入口](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) · [身份、版本、物种、长度及 GenBank/RefSeq 差异](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCA_001433935.1/dataset_report) · [获取、格式](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) · [权利范围](https://www.ncbi.nlm.nih.gov/home/about/policies/)

#### 实验测定的大分子三维结构 · STR

**STR-01 · 氧合肌红蛋白结构**

wwPDB 沉积，RCSB PDB 分发 · 1MBO · 条目修订 2.3，2026-08-12。

- **E 标签**　`E.MEC.MST.MAC.M3D.STR`（E01.04.01.01），生命科学 > 生命组成、机制与功能科学 > 生物分子结构与动力学 > 生物大分子结构及复合物 > 生物大分子三维结构。科学交付是分子空间构型，配体状态作属性。
- **对象与观测单位**　肌红蛋白，Physeter macrocephalus。单条蛋白结构沉积。规模及分母为 1 个聚合物实体，1.6 Å。
- **上下文与权利**　X 射线衍射。单蛋白结构沉积。格式 PDBx/mmCIF。CC0 1.0，适用 PDB 档案坐标。条目修订和分辨率来自 RCSB 元数据。无模型训练或外部评测结果声明。

公开直链。 [发行原页](https://www.rcsb.org/structure/1MBO) · [获取入口](https://files.rcsb.org/download/1MBO.cif) · [修订、方法、分辨率、实体数、论文](https://data.rcsb.org/rest/v1/core/entry/1MBO) · [分子及来源物种](https://data.rcsb.org/rest/v1/core/polymer_entity/1MBO/1) · [权利](https://www.rcsb.org/pages/policies)

**STR-02 · 人碳酸酐酶 II 结构**

wwPDB 沉积，RCSB PDB 分发 · 2CBA · 条目修订 1.5，2024-10-23。

- **E 标签**　`E.MEC.MST.MAC.M3D.STR`（E01.04.01.01），生命科学 > 生命组成、机制与功能科学 > 生物分子结构与动力学 > 生物大分子结构及复合物 > 生物大分子三维结构。定位到实测构型，不继承论文中的其他沉积。
- **对象与观测单位**　碳酸酐酶 II，Homo sapiens。单条蛋白结构沉积。规模及分母为 1 个聚合物实体，1.54 Å。
- **上下文与权利**　X 射线衍射。2CBA 仅指单条沉积，论文还讨论其他结构。格式 PDBx/mmCIF。CC0 1.0，适用 PDB 档案坐标。规模限条目聚合物实体。论文研究范围大于该沉积。

公开直链。 [发行原页](https://www.rcsb.org/structure/2CBA) · [获取入口](https://files.rcsb.org/download/2CBA.cif) · [修订、方法、分辨率、实体数、论文](https://data.rcsb.org/rest/v1/core/entry/2CBA) · [分子及来源物种](https://data.rcsb.org/rest/v1/core/polymer_entity/2CBA/1) · [权利](https://www.rcsb.org/pages/policies)

#### 基因表达测量 · EXP

**EXP-01 · AtGenExpress 拟南芥叶片发育表达**

AtGenExpress 提交，NCBI GEO 分发 · GSE5630 · GSE5630，公开 2007-01-08，版本号未单列，证据快照见索引。

- **E 标签**　`E.MEC.XPR.RNA.TRS.EXP`（E01.02.02.03），生命科学 > 生命组成、机制与功能科学 > 信息表达与调控 > 核酸功能与转录产物 > 转录产物与转录组状态。以组织样品中的转录状态为观测对象，测量平台作属性。
- **对象与观测单位**　Arabidopsis thaliana，叶片发育系列。探针 × GEO 样品；技术和生物重复按样品元数据另查。规模及分母为 60 个 GEO 样品登记。
- **上下文与权利**　Affymetrix 表达芯片，GPL198，叶片发育系列。格式 Series Matrix TXT.gz，登记原始 CEL。公开获取。未见该系列专属许可，训练与再分发权利待核。以 n_samples 及 60 个 GSM 为准。项目总摘要使用另一统计口径，不用于该子系列计数。

公开 FTP 目录，选择 Series Matrix。 [发行原页](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE5630) · [获取入口](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/GSE5630_series_matrix.txt.gz) · [标题、平台、公开日、样品数、关联项目](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gds&id=200005630&retmode=json) · [获取和格式](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/)

**EXP-02 · 健康供者 PBMC 单细胞表达**

10x Genomics · pbmc3k · 10x 发布标识 pbmc3k，Cell Ranger 1.1.0，2016-05-26 发布。

- **E 标签**　`E.MEC.XPR.RNA.TRS.EXP`（E01.02.02.03），生命科学 > 生命组成、机制与功能科学 > 信息表达与调控 > 核酸功能与转录产物 > 转录产物与转录组状态。交付细胞表达状态，平台演示用途记为用途属性。
- **对象与观测单位**　Homo sapiens，健康供者外周血单个核细胞。基因 × 单细胞条形码。规模及分母为 检测 2,700 个细胞，1 名供者。
- **上下文与权利**　单细胞 3′ 表达矩阵，按发布者数据页的健康供者与计数口径。格式 稀疏表达矩阵，tar.gz。CC BY 4.0，保留署名。标题 3k 是数据集命名，正文及软件指标均为 2,700。单供者不能估计跨人泛化。

公开下载，选择过滤后的基因×条形码矩阵。 [发行原页](https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0) · [获取入口](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz) · [版本、供者、处理、权利和获取](https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0) · [检测细胞数](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_metrics_summary.csv)

#### 带人工标注的胸部 CT · CTI

**IMG-01 · LIDC-IDRI 肺结节影像**

The Cancer Imaging Archive (TCIA) · doi:10.7937/K9/TCIA.2015.LO9QL9SX · Version 4，2020-09-21。

- **E 标签**　`E.MED.CLN.DGN.MIM.CTI`（E03.03.02.01），生命科学 > 医学、药学与人类健康科学 > 临床诊疗与健康干预 > 医学诊断及综合临床记录 > 跨疾病医学影像与诊断。直接交付临床 CT 和阅片参考标注，诊断过程为主。
- **对象与观测单位**　人胸部 CT，肺结节诊断与标注。病例 CT 与放射科阅片标注。规模及分母为 原始说明 1,018 cases，平台表 1,010 subjects，分别登记。
- **上下文与权利**　胸部影像与两阶段阅片形成的 XML 标注。格式 DICOM CT，XML 阅片标注。CC BY 3.0，限所引用的 TCIA 原始影像与标注条目。病例、受试者及结节为不同分母；多阅片者标注存在不一致。读者意见不能替代病理真值。

公开，TCIA/NBIA Data Retriever 读清单。 [发行原页](https://www.cancerimagingarchive.net/collection/lidc-idri/) · [获取入口](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia) · [规模、版本、分发、权利及标注](https://www.cancerimagingarchive.net/collection/lidc-idri/) · [获取清单内容](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia)

**IMG-02 · NSCLC-Radiomics 肺癌影像**

The Cancer Imaging Archive (TCIA) · doi:10.7937/K9/TCIA.2015.PF0M9REI · Version 4，2020-10-22。

- **E 标签**　`E.MED.DSM.ONC.TCP.CTI`（E03.01.02.03），生命科学 > 医学、药学与人类健康科学 > 疾病机制与重大疾病科学 > 肿瘤科学 > 肿瘤诊疗与预后。疾病专队列及结局是组织数据的科学目标，CT 模态独立检索。
- **对象与观测单位**　人，已确诊非小细胞肺癌。患者治疗前 CT 与肿瘤相关标注。规模及分母为 422 名患者。
- **上下文与权利**　人工肿瘤轮廓，另有关联临床文件。资产实体使用 Lung1 版本。格式 DICOM CT，RTSTRUCT / SEG，临床 CSV 单列。原始影像条目 CC BY-NC 3.0，非商业用途限制。v4 修订关联 UID，SEG 是 RTSTRUCT 中可用标注的子集。论文所用其他队列单列。

公开，TCIA/NBIA Data Retriever 读清单。 [发行原页](https://www.cancerimagingarchive.net/collection/nsclc-radiomics/) · [获取入口](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia) · [病例、版本、标注、权利、论文](https://www.cancerimagingarchive.net/collection/nsclc-radiomics/) · [获取清单内容](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia)

#### 带参考标注的临床心电波形 · ECG

**ECG-01 · PTB-XL**

PhysioNet · doi:10.13026/kfzx-aw45 · 1.0.3。

- **E 标签**　`E.MED.ORS.INT.CVS.ECG`（E03.02.01.01），生命科学 > 医学、药学与人类健康科学 > 器官系统与专科医学 > 内科及器官系统疾病 > 心血管疾病。观测对象为心脏电活动及诊断声明，波形技术单列。
- **对象与观测单位**　人，临床 12 导联 ECG。单个 10 秒记录与记录级诊断或心电声明。规模及分母为 21,799 条记录，18,869 名患者。
- **上下文与权利**　原始 500 Hz，另提供 100 Hz 降采样。同一记录可有多个声明。格式 WFDB 波形与头文件，CSV 元数据。CC BY 4.0，保留署名。双采样率是同一记录的表示，患者和记录各自计数。人工标注适用范围按声明判断。

版本页提供文件树及下载。 [发行原页](https://physionet.org/content/ptb-xl/1.0.3/) · [获取入口](https://physionet.org/content/ptb-xl/1.0.3/#files-panel) · [版本、DOI、记录数、患者数、采样率、授权和文件](https://physionet.org/content/ptb-xl/1.0.3/)

**ECG-02 · MIT-BIH Arrhythmia Database**

PhysioNet · doi:10.13026/C2F305 · 1.0.0。

- **E 标签**　`E.MED.ORS.INT.CVS.ECG`（E03.02.01.01），生命科学 > 医学、药学与人类健康科学 > 器官系统与专科医学 > 内科及器官系统疾病 > 心血管疾病。临床心律与逐拍记录归器官系统疾病科学。
- **对象与观测单位**　人，双通道动态心电，心律失常研究。约半小时记录与心拍参考标注。规模及分母为 48 条记录，47 名受试者。
- **上下文与权利**　双通道、每通道 360 Hz，含参考心拍标注。格式 WFDB 波形、头文件和参考注释。ODC Attribution License v1.0，保留署名。记录和受试者分母不同。可作为心拍任务参考，和 PTB-XL 的记录级标签不直接合并。

版本页提供文件树及下载。 [发行原页](https://physionet.org/content/mitdb/1.0.0/) · [获取入口](https://physionet.org/content/mitdb/1.0.0/#files-panel) · [身份、版本、规模、采样率、授权、注释和获取](https://physionet.org/content/mitdb/1.0.0/)

#### 野外生物群落观测 · FLD

**ECO-01 · NEON 繁殖期陆鸟样点计数**

National Ecological Observatory Network · DP1.10003.001 / doi:10.48443/v6hs-mx57 · RELEASE-2026，2026-01-22 发布。

- **E 标签**　`E.ECO.PCM.CPE.CMS.FLD`（E02.02.01.02），生命科学 > 演化、生态与生物多样性科学 > 种群、群落与生物互作 > 种群、物种分布及群落过程 > 群落结构、物种互作及食物网。样点事件中的多物种观察支持群落分析。
- **对象与观测单位**　繁殖期陆鸟、站点和样点。六分钟样点事件中的检测，含分类鉴定、计数和观察距离。规模及分母为 2013-06-01 至 2024-07-31，208.3 MB（发行登记）。
- **上下文与权利**　原采样粒度。与天气、探测方式、观察距离配合使用。格式 CSV，多表。CC0 1.0（该 DOI 版本）。事件计数、检测记录与预测丰度分别保存。未检测与缺报按规程复核。

固定发行门户，按站点和月份选择；逐月 API 在本环境返回 HTTP 403。 [发行原页](https://doi.org/10.48443/v6hs-mx57) · [获取入口](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026) · [规程、字段和观测单元](https://data.neonscience.org/api/v0/products/DP1.10003.001) · [版本、采集期、尺寸、格式、许可](https://api.datacite.org/dois/10.48443/v6hs-mx57) · [具体获取入口](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026)

**ECO-02 · NEON 植物出现及百分比盖度**

National Ecological Observatory Network · DP1.10058.001 / doi:10.48443/9g4s-hq52 · RELEASE-2026，2026-01-22 发布。

- **E 标签**　`E.ECO.PCM.CPE.CMS.FLD`（E02.02.01.02），生命科学 > 演化、生态与生物多样性科学 > 种群、群落与生物互作 > 种群、物种分布及群落过程 > 群落结构、物种互作及食物网。数据刻画同一采样体系下群落组成与覆盖。
- **对象与观测单位**　野外植物群落、多尺度样方。样方 × 测次 × 分类单元；出现与盖度分别记录。规模及分母为 2013-06-01 至 2024-12-31，1.6 GB（发行登记）。
- **上下文与权利**　1 m² 子样方记录盖度，10 m² 和 100 m² 子样方记录出现，来自 400 m² 样地。格式 CSV，多表。CC0 1.0（该 DOI 版本）。盖度是面积比例，不能替代个体数；不可将不同尺度的出现记录简单拼接成同一量表。

固定发行门户，按站点和月份选择；逐月 API 在本环境返回 HTTP 403。 [发行原页](https://doi.org/10.48443/9g4s-hq52) · [获取入口](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) · [采样设计、尺度、版本](https://data.neonscience.org/api/v0/products/DP1.10058.001) · [版本、采集期、尺寸、格式、许可](https://api.datacite.org/dois/10.48443/9g4s-hq52) · [具体获取入口](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026)

#### 生物科学本体与受控术语 · ONT

**ONT-01 · Uberon 跨物种解剖本体**

Uberon 项目，OBO Foundry 登记 · UBERON 2026-11-05 · 2026-11-05。

- **E 标签**　`E.MET.KDS.KRS.ONT.ONT`（E06.04.01.01），生命科学 > 生命科学研究方法与计算科学 > 科学数据、知识及研究标准 > 知识表示与数据标准 > 科学本体与知识表示。资产的组织目标在于一套可重用知识表示。
- **对象与观测单位**　动物跨物种解剖结构。类、定义和可追踪的语义关系。规模及分母为 1 个版本化 OWL 发行；术语条数未单独统计。
- **上下文与权利**　解剖实体和关系，覆盖结构、功能、发育和分类群间对齐。格式 OWL。CC BY 3.0。文件响应已核对；属于知识表示资产。

通过固定版本 PURL 获取。 [发行原页](https://obofoundry.org/ontology/uberon.html) · [获取入口](https://purl.obolibrary.org/obo/uberon/releases/2026-11-05/uberon.owl) · [具体版本与对象](https://www.ebi.ac.uk/ols4/api/ontologies/uberon) · [发行者及许可](https://obofoundry.org/ontology/uberon.html) · [固定获取链接](https://purl.obolibrary.org/obo/uberon/releases/2026-11-05/uberon.owl)

**ONT-02 · Plant Ontology 植物本体**

Planteome，OBO Foundry 登记 · PO 2026-01-09 · 2026-01-09。

- **E 标签**　`E.MET.KDS.KRS.ONT.ONT`（E06.04.01.01），生命科学 > 生命科学研究方法与计算科学 > 科学数据、知识及研究标准 > 知识表示与数据标准 > 科学本体与知识表示。资产的组织目标在于一套可重用知识表示。
- **对象与观测单位**　植物解剖、形态和生长发育阶段。类、定义和可追踪的语义关系。规模及分母为 1 个版本化 OWL 发行；术语条数未单独统计。
- **上下文与权利**　植物结构与发育阶段的标准术语及关系。格式 OWL。CC BY 4.0。文件响应已核对；属于知识表示资产。

通过固定版本 PURL 获取。 [发行原页](https://obofoundry.org/ontology/po.html) · [获取入口](https://purl.obolibrary.org/obo/po/releases/2026-01-09/po.owl) · [具体版本与对象](https://www.ebi.ac.uk/ols4/api/ontologies/po) · [发行者及许可](https://obofoundry.org/ontology/po.html) · [固定获取链接](https://purl.obolibrary.org/obo/po/releases/2026-01-09/po.owl)

#### 作物生产与产量统计 · CRP

**CRP-01 · Crop Production 2024 Summary**

USDA National Agricultural Statistics Service (NASS), archived by USDA National Agricultural Library ESMIS · Crop Production 2024 Summary · 2025-01-10 · 2025-01-10。

- **E 标签**　`E.AGR.PLP.PLP.CRG.CRP`（E04.02.01.01），生命科学 > 农业、动物健康与食品生命科学 > 植物生产、表型与保护 > 作物及园艺生产性状 > 作物生长与生产性状。生产率和产量统计支撑作物生产结果候选。与品种育种试验、农艺因果和实验地点级性状分别记录。
- **对象与观测单位**　作物生产 / 统计区域。作物 × 报告统计区 × 农业年度汇总估计。规模及分母为 正式记录条数未复算。
- **上下文与权利**　实际生产统计，区分面积、单位面积产量和总产量。NASS 公告举玉米以 bushels per acre 发布产量率。不是地块级田间原始观测。格式 发布文件见获取链接，按发行文档读取。美国政府作品一般不受美国著作权保护，依据 17 USC §105。该目录未见针对 ZIP 特定许可。第三方内容或国外权利不作推定。分母与观测粒度以官方发行说明为准。

2025 年 1 月 10 日期次专项公开 ZIP。 [发行原页](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) · [获取入口](https://esmis.nal.usda.gov/sites/default/release-files/k3569432s/nk324887m/4j03ft278/cropan25.zip) · [发行、获取或权利条件](https://esmis.nal.usda.gov/publication/crop-production-annual-summary/2025-01-10) · [发行、获取或权利条件](https://www.nass.usda.gov/newsroom/archive/2025/01-10-2025) · [发行、获取或权利条件](https://esmis.nal.usda.gov/sites/default/release-files/k3569432s/nk324887m/4j03ft278/cropan25.zip) · [发行、获取或权利条件](https://www.govinfo.gov/content/pkg/USCODE-2023-title17/html/USCODE-2023-title17-chap1-sec105.htm)

**CRP-02 · Estimated areas, yield, production, average farm price and total farm value of principal field crops, in metric and imperial units**

Statistics Canada · StatCan 32-10-0359-01 · 2026-12-04。

- **E 标签**　`E.AGR.PLP.PLP.CRG.CRP`（E04.02.01.01），生命科学 > 农业、动物健康与食品生命科学 > 植物生产、表型与保护 > 作物及园艺生产性状 > 作物生长与生产性状。以作物实际产出、面积和产量率说明生产功能。保留统计口径与度量单位，不能将区域汇总认定为田间地块实验。
- **对象与观测单位**　作物生产 / 统计区域。作物 × 年 × 地理统计汇总单位 × 指标。规模及分母为 正式记录条数未复算。
- **上下文与权利**　播种/收获面积、产量率和产量；生产指标同时有公制与英制列，如 metric tonnes。价格和产值单作经济指标，不与生产测量等同。格式 发布文件见获取链接，按发行文档读取。Statistics Canada Open Licence 要求保留其指定的来源致谢。按具体用途审查通用许可和第三方权利限制。表页和 ZIP 在本次公开检查时点对应同一 2026-12-04 发布显示。该下载路由为持续更新入口，不能作为长期不可变同版快照。

同一表号的公众完整 CSV ZIP，严格 HEAD 读取头部。 [发行原页](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210035901) · [获取入口](https://www150.statcan.gc.ca/n1/tbl/csv/32100359-eng.zip) · [发行、获取或权利条件](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=3210035901) · [发行、获取或权利条件](https://www150.statcan.gc.ca/n1/tbl/csv/32100359-eng.zip) · [发行、获取或权利条件](https://www.statcan.gc.ca/en/terms-conditions/open-licence)

#### 食品成分与营养测量 · FCP

**FCP-01 · FoodData Central Standard Reference Legacy Foods**

U.S. Department of Agriculture (USDA), Agricultural Research Service · FoodData Central SR Legacy 2018-04 · SR Legacy final 2018-04。

- **E 标签**　`E.AGR.FDS.FCQ.FOC.FCP`（E04.06.01.01），生命科学 > 农业、动物健康与食品生命科学 > 食品科学与生物利用 > 食品组成与品质 > 食品成分及营养组成。发布目的为定量食品营养属性。测量、计算、缺失与插补应作为数据来源/质量属性，不能从成分推疗效。
- **对象与观测单位**　食品样品及成分。食品描述标识 × 营养素标识。规模及分母为 正式记录条数未复算。
- **上下文与权利**　食物营养成分参考值；组合了分析、计算、插补或出版来源。原 SR Legacy 数据字典的每 100 g 可食部口径在既有固定版审查有记录；需要按食品及营养素单位判断。格式 发布文件见获取链接，按发行文档读取。FoodData Central 说明来源署名为请求，CC0 适用于其发布数据。分母与观测粒度以官方发行说明为准。

固定月份 CSV ZIP，公开响应头。 [发行原页](https://fdc.nal.usda.gov/download-datasets/) · [获取入口](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip) · [发行、获取或权利条件](https://fdc.nal.usda.gov/download-datasets/) · [发行、获取或权利条件](https://fdc.nal.usda.gov/data-documentation/) · [发行、获取或权利条件](https://fdc.nal.usda.gov/api-guide/) · [发行、获取或权利条件](https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip)

**FCP-02 · McCance and Widdowson’s Composition of Foods Integrated Dataset (CoFID) 2021**

Public Health England, GOV.UK publication archive · UK CoFID 2021 · 2021 workbook。

- **E 标签**　`E.AGR.FDS.FCQ.FOC.FCP`（E04.06.01.01），生命科学 > 农业、动物健康与食品生命科学 > 食品科学与生物利用 > 食品组成与品质 > 食品成分及营养组成。直接交付是食品及营养成分的应用参考资源。食品准备状态、食物代码、测量来源和单位应随实际复用核验。
- **对象与观测单位**　食品样品及成分。食品 × 已报告的营养成分；文件内精确计量基准尚未在本轮核实。规模及分母为 正式记录条数未复算。
- **上下文与权利**　面向英国食品的国家食物营养组成汇编。2021 年版与另列 old foods 工作簿的范围分别管理。无营养干预、膳食调查或疾病结局。格式 发布文件见获取链接，按发行文档读取。官方网页页脚标 OGL v3.0 及明示例外。附件自身的特别标记未查，不能将网页默认许可强行指定为文件许可。分母与观测粒度以官方发行说明为准。

具政府资产标识的 2021 专用工作簿，匿名 HEAD。 [发行原页](https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid) · [获取入口](https://assets.publishing.service.gov.uk/media/60538b91e90e07527df82ae4/McCance_Widdowsons_Composition_of_Foods_Integrated_Dataset_2021..xlsx) · [发行、获取或权利条件](https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid) · [发行、获取或权利条件](https://assets.publishing.service.gov.uk/media/60538b91e90e07527df82ae4/McCance_Widdowsons_Composition_of_Foods_Integrated_Dataset_2021..xlsx)

#### 植物物候与发育过程复测 · PHE

**PHE-01 · Plant phenology observations (DP1.10055.001)**

National Ecological Observatory Network (NEON) · doi:10.48443/p75s-7p48 · RELEASE-2026。

- **E 标签**　`E.MEC.ORP.PLM.PLD.PHE`（E01.07.03.02），生命科学 > 生命组成、机制与功能科学 > 整体生理与生物体功能 > 植物及大型藻类生命功能 > 植物特有发育与繁殖。主记录能定位完整植株时，可审查整体植物发育与繁殖生理。聚合斑块若不能分辨整株，另核实际科学对象。
- **对象与观测单位**　活体植物的发育和繁殖阶段。实际观察日 × 植物个体/明确斑块 × 阶段。规模及分母为 2013-08-01 至 2024-12-31。
- **上下文与权利**　原位观察的繁殖物候阶段状态和强度。在实际观察日按物候阶段及已定义个体或斑块交付。 本示例归入具名整株观测。斑块范围按实际指向另验。格式 CSV 及元数据。DOI 元数据 CC0 1.0，发行页面 CC BY 4.0。渠道声明不同，取得副本时复核。直接的实际观察日阶段状态；首次观察日与推断起始日分开；发行专属缺报编码未核。

固定数据发行可定位；门户响应 200；未访问数据文件。 [发行原页](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026) · [获取入口](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026) · [版本、获取或观察字段](https://api.datacite.org/dois/10.48443/p75s-7p48) · [版本、获取或观察字段](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026) · [版本、获取或观察字段](https://data.neonscience.org/api/v0/releases/RELEASE-2026/products/DP1.10055.001)

**PHE-02 · Phenology of Woody Species at Harvard Forest since 1990**

Harvard Forest / Environmental Data Initiative · doi:10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91 · v37。

- **E 标签**　`E.MEC.ORP.PLM.PLD.PHE`（E01.07.03.02），生命科学 > 生命组成、机制与功能科学 > 整体生理与生物体功能 > 植物及大型藻类生命功能 > 植物特有发育与繁殖。按整株界定的阶段与开放花芽百分比支持整体植物发育与繁殖生理的局部候选。仅器官结构或环境变量另审。
- **对象与观测单位**　活体植物的发育和繁殖阶段。实际观察日 × 植物个体/明确斑块 × 阶段。规模及分母为 固定包中抽核春、秋 2 张直接观测表的字段，未计算记录数。
- **上下文与权利**　通过 date/doy 与 tree_id 定位的活体木本植物阶段观察，实际记录如整株花芽开放百分比。 只采用 v37 春秋两张直接观察表及已注明观察条件的整株状态。格式 CSV 及元数据。CC0 1.0，发布方要求适当注明来源，并请告知计划用途。；DataCite 未单列许可，EDI 包内权限未核。限春季/秋季直接观测表的日期、主体与阶段状态。排除 daily conditions 环境日况，以及平均值和观测之间推算的日期。

发布者 EML 确认 v37，具体自然观察组件如列。Harvard 春季组件 HEAD 302 后 200；端点不带版号，未获取字节或验证同版包的匿名档案访问。 [发行原页](https://doi.org/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91) · [获取入口](https://portal.edirepository.org/nis/mapbrowse?packageid=knb-lter-hfr.3.37) · [版本、获取或观察字段](https://api.datacite.org/dois/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91) · [版本、获取或观察字段](https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003) · [版本、获取或观察字段](https://harvardforest1.fas.harvard.edu/data/eml/hf003.xml)

#### 蛋白丰度定量 · PRO

**PRO-01 · Arabidopsis proteomic tissue atlas**

EMBL-EBI PRIDE / ProteomeXchange · PXD013868 · 2020-01-10，独立发行以登录号定位。

- **E 标签**　`E.MEC.MOC.PRC.PRA.PRO`（E01.03.01.02），生命科学 > 生命组成、机制与功能科学 > 生物分子组成与功能 > 蛋白质组成及功能 > 蛋白质表达与丰度。主要观察属性是蛋白丰度，植物及组织标签是样本上下文，选定部件不包含修饰位点结果。
- **对象与观测单位**　组织蛋白及相应定量信号。组织样本中的蛋白丰度信号，以发布方的标签自由 MS1 强度和论文的 iBAQ 强度标示，未核绝对浓度单位。规模及分母为 原论文覆盖模式植物 30 类组织。该数字是论文组织范围，所选丰度部件的文件或记录数未逐件核验。
- **上下文与权利**　仅普通组织的定量蛋白丰度。所选部件由论文数据可用性及 Fig. 1f 的 iBAQ 强度定位。保留父发行号，文件级部件名、哈希和独立分发号待证。不得把父发行所有文件认定为此类型。格式 官方归档的质谱与定量结果。PRIDE license 字段为 Creative Commons Public Domain (CC0)。记录仅适用于该登记；被引用的其他档案不继承。多部件拟南芥研究。论文同时包括广义蛋白谱、翻译后修饰及若干专门情境，部分不同模态由其他档案分发。

官方 API 可公开读取。论文说明原始质谱和结果文件经 PRIDE 归档。未下载或验证具体部件文件权限。 [发行原页](https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD013868) · [获取入口](https://www.ebi.ac.uk/pride/archive/projects/PXD013868) · [发行、许可或测量范围](https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD013868) · [发行、许可或测量范围](https://www.nature.com/articles/s41586-020-2094-2)

**PRO-02 · A deep proteome and transcriptome abundance atlas of 29 healthy human tissues**

EMBL-EBI PRIDE / ProteomeXchange · PXD010154 · 2019-07-10，独立发行以登录号定位。

- **E 标签**　`E.MEC.MOC.PRC.PRA.PRO`（E01.03.01.02），生命科学 > 生命组成、机制与功能科学 > 生物分子组成与功能 > 蛋白质组成及功能 > 蛋白质表达与丰度。所选蛋白质组数量和信号回答组织样本蛋白表达与丰度，转录组是另一发布部件。
- **对象与观测单位**　组织蛋白及相应定量信号。组织样本 × 蛋白组的质谱 iBAQ 强度；iBAQ 为作者命名的丰度度量，不将其当作摩尔浓度。规模及分母为 论文为 29 类配对健康人体组织；报告蛋白丰度分析共 15,210 个 protein groups，这不是志愿者数或样本数。
- **上下文与权利**　只取 PRIDE 的健康组织蛋白质丰度证据，原文数据可用性将质谱及结果文件指向该 accession。未读取个人级资料或科学数据。格式 官方归档的质谱与定量结果。PRIDE license 字段为 Creative Commons Public Domain (CC0)。具体文件未下载核验。论文同时报告蛋白丰度和 RNA 表达，作者把转录组数据另存档。

官方 PRIDE API 与论文公开存档可访问，载荷可用性和逐文件哈希待证。 [发行原页](https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD010154) · [获取入口](https://www.ebi.ac.uk/pride/archive/projects/PXD010154) · [发行、许可或测量范围](https://www.ebi.ac.uk/pride/ws/archive/v2/projects/PXD010154) · [发行、许可或测量范围](https://pmc.ncbi.nlm.nih.gov/articles/PMC6379049/)

#### 代谢物剖面测量 · MTB

**MTB-01 · Postprandial Plasma Metabolomic Changes in 24 Metabolically Healthy Individuals Following Ingestion of Four Different Isocaloric Macronutrients**

NIH Common Fund National Metabolomics Data Repository / UCSD Metabolomics Workbench；提交机构 Nanjing Medical University · ST003895 · 2025-07-30，独立发行以登录号定位。

- **E 标签**　`E.MEC.MOC.BIM.MEL.MTB`（E01.03.02.02），生命科学 > 生命组成、机制与功能科学 > 生物分子组成与功能 > 生化与代谢过程 > 代谢物、脂质与糖类。选中交付为特定样本中代谢物相对丰度。若按整项研究的餐后生理主旨，可竞争 按相应传统学科判定的候选/E01.07.01.02。
- **对象与观测单位**　样本及登记代谢物或代谢特征。人血浆样本 × 代谢物的 normalized counts。并非绝对浓度、效果量或临床终点。规模及分母为 登记 24 名代谢健康成年人、480 条样本登记；归档分析摘要列 423 个代谢物。样本数与参与人数分列。
- **上下文与权利**　只选 ST003895 人血浆代谢物剖面。脂质组、其他组学、个人记录和研究过程均未纳入。格式 代谢测量数据。官方 summary 登记 CC BY-NC-ND 4.0。公开链接不授权改编或商业再传播，具体用途需按许可与档案条款核对。PR002438 包含餐后多组学研究的不同分析对象。

公开真实 study summary 和落地页均 HTTP 200，页面列获取入口，未取个人级记录、原始数据或载荷。 [发行原页](https://www.metabolomicsworkbench.org/rest/study/study_id/ST003895/summary) · [获取入口](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST003895) · [发行、许可或测量范围](https://www.metabolomicsworkbench.org/rest/study/study_id/ST003895/summary) · [发行、许可或测量范围](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST003895) · [发行、许可或测量范围](https://api.datacite.org/dois/10.21228/M8H53D) · [发行、许可或测量范围](https://api.crossref.org/works/10.1016/j.clnu.2026.106607) · [发行、许可或测量范围](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=41825203&retmode=xml)

**MTB-02 · Pollen metabolomics using Arabidopsis thaliana: Comparison of pollen at mature, hydration and germination stage**

NIH Common Fund National Metabolomics Data Repository / UCSD Metabolomics Workbench；提交机构 University of Illinois Urbana-Champaign · ST002060 · 2022-02-07，独立发行以登录号定位。

- **E 标签**　`E.MEC.MOC.BIM.MEL.MTB`（E01.03.02.02），生命科学 > 生命组成、机制与功能科学 > 生物分子组成与功能 > 生化与代谢过程 > 代谢物、脂质与糖类。所选部件是代谢特征，不是独立验证的发育事件标签。整个研究的阶段生理可竞争 按相应传统学科判定的候选/E01.07.03.02。
- **对象与观测单位**　样本及登记代谢物或代谢特征。花粉样本 × LC-MS 代谢特征。公开元数据未核得丰度是何种归一化尺度。规模及分母为 普通拟南芥花粉的成熟、水合和萌发三阶段。API 列 72 条样本登记；落地页列 12 subjects，两口径分别保存。
- **上下文与权利**　选定各阶段样本的代谢特征，不取实验条件、记录或载荷。格式 代谢测量数据。官方 summary 登记 CC BY-NC-ND 4.0，具体用途按许可与档案条款处理。PR001304 发育阶段的代谢组研究。

公开 study summary 和落地页 HTTP 200，页面列原始数据与分析下载入口，未取载荷。 [发行原页](https://www.metabolomicsworkbench.org/rest/study/study_id/ST002060/summary) · [获取入口](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST002060) · [发行、许可或测量范围](https://www.metabolomicsworkbench.org/rest/study/study_id/ST002060/summary) · [发行、许可或测量范围](https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID=ST002060) · [发行、许可或测量范围](https://api.datacite.org/dois/10.21228/M8570V) · [发行、许可或测量范围](https://pmc.ncbi.nlm.nih.gov/articles/PMC9158543/)

#### 生物体形态与影像表型 · MOR

**MOR-01 · Pheno4D (2020 archive; 2021 paper)**

University of Bonn Photogrammetry and Robotics Lab · University of Bonn Pheno4D / Pheno4D.zip · Pheno4D ZIP，源未单列修订，关联论文于 2021 发表。

- **E 标签**　`E.MEC.ORP.PLM.PLD.MOR`（E01.07.03.02），生命科学 > 生命组成、机制与功能科学 > 整体生理与生物体功能 > 植物及大型藻类生命功能 > 植物特有发育与繁殖。归类对象为发行中可定位的普通植物形态图像或点云与标注。独立评测作为不同交付另判。
- **对象与观测单位**　普通植物的整体及器官形态。单株 × 观测日的三维整株点云，标签区分叶、茎等形态部件。派生可用性不等同于所有直接测量值已在本轮核对。规模及分母为 官方说明 7 株玉米 84 个点云（49 个有标签），7 株番茄 140 个点云（77 个有标签）。论文报约 2.60 亿标注点。
- **上下文与权利**　植物正常形态与生长结构的点云及标注层。机器方法训练、代码、未测量性状和研究实施细节均未读取。格式 2D 图片或 3D 点云及相应区域标注。公开 PLOS 论文为 CC BY；Bonn 发行页提供公开 ZIP。未在档案说明查到单独写出的数据载荷许可；不得将文章许可充作 ZIP 再利用许可。发行包含形态数据及机器视觉应用说明。选中限定为时间序列中的植物器官形态记录，不当作已经核验的育种或生产性状。

Bonn ZIP 匿名 HEAD 返回 HTTP 200、application/zip、Content-Length 12686113819、Last-Modified Thu, 29 Oct 2026 11:29:09 GMT。不把服务器更新时间认作新科学版，不取实体载荷。 [发行原页](https://www.ipb.uni-bonn.de/data/pheno4d/) · [获取入口](https://www.ipb.uni-bonn.de/html/projects/Pheno4D/Pheno4D.zip) · [发行、许可或测量范围](https://www.ipb.uni-bonn.de/data/pheno4d/) · [发行、许可或测量范围](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0256340) · [发行、许可或测量范围](https://www.ipb.uni-bonn.de/html/projects/Pheno4D/Pheno4D.zip)

**MOR-02 · CVPPP 2014 Leaf Segmentation Challenge – annotated rosette image release**

International Plant Phenotyping Network (IPPN) / dataset authors and challenge organizers · CVPPP2014 LSC 训练图像及标注（IPPN legacy publisher identity） · CVPPP 2014 旧发布身份，现分发版次待核。

- **E 标签**　`E.MEC.ORP.PLM.PLD.MOR`（E01.07.03.02），生命科学 > 生命组成、机制与功能科学 > 整体生理与生物体功能 > 植物及大型藻类生命功能 > 植物特有发育与繁殖。归类对象为发行中可定位的普通植物形态图像或点云与标注。独立评测作为不同交付另判。
- **对象与观测单位**　普通植物的整体及器官形态。莲座植株的俯视数字图像和叶片区域人工标注；属于器官形态的图像观察，不把像素标注当作厘米面积。规模及分母为 旧发布页标示 2014 训练档约 260 MB，未核产业目录中的实际图像数量和当前发送修订。公开概要覆盖拟南芥和烟草；叶片标注与旧测试仅图像组分分开。
- **上下文与权利**　只表示普通植株的图像和叶片区域标注作为形态表型记录。挑战评分、测试标签和其他研究情境不纳入。格式 2D 图片或 3D 点云及相应区域标注。IPPN 条款明确限制商业使用和再分发，出版用小型示意摘录有条件例外。没有查到通用开放许可。IPPN 综合发布若干挑战及后续更新，按原期的标注训练图像识别，具体当前表单交付是否与旧版完全同一待证。

旧的 260 MB 直链在发行页明示不再可用。现行官方领取须填写联系及机构信息的表单，未提交并未验证具体载荷。 [发行原页](https://www.plant-phenotyping.org/CVPPP2014-dataset) · [获取入口](https://www.plant-phenotyping.org/datasets-download) · [发行、许可或测量范围](https://www.plant-phenotyping.org/CVPPP2014-dataset) · [发行、许可或测量范围](https://www.plant-phenotyping.org/datasets-overview) · [发行、许可或测量范围](https://www.plant-phenotyping.org/datasets-download) · [发行、许可或测量范围](https://www.plant-phenotyping.org/datasets-terms-and-conditions) · [发行、许可或测量范围](https://api.crossref.org/works/10.1016/j.patrec.2015.10.013)

#### 人群健康调查与监测 · POP

**POP-01 · NHANES August 2021–August 2023: Blood Pressure – Oscillometric (BPXO_L)**

CDC National Center for Health Statistics (NCHS) · NHANES 2021–2023 / BPXO_L · 2024-09（组件说明 First Published，仅月）。调查窗 2021-08 至 2023-08；组件说明 Last Revised: NA。

- **E 标签**　`E.MED.POH.EPS.POE.POP`（E03.05.01.01），生命科学 > 医学、药学与人类健康科学 > 人群健康与疾病预防 > 人群疾病规律与监测 > 人群疾病分布及流行规律。主判按调查的人群健康主体及抽样背景归人群监测，未把血压组件视为独立基础生理实验。
- **对象与观测单位**　抽样覆盖的人群与人群健康指标。公开横断人群调查的检查参与者；同一参与者有多次收缩压/舒张压（mmHg）与脉搏字段。规模及分母为 组件 7,801 条；BPXOSY1 首次收缩压观测 7,517 条非缺失、284 条缺失（官方代码簿，不是从数据复算）。
- **上下文与权利**　BPXO_L 单一检查组件及其公开 XPT。仅核官方代码簿及文件入口。格式 按官方版发布的 XPT 或 ZIP。CDC 通用权利页说明联邦机构公开材料通常为公共领域并列出例外；未核此 XPT 的独立许可。可公开访问。NHANES 全国人群横断调查的公开体检组件；组件说明规定符合条件的参与者年龄为 8 岁及以上。

发布目录明确链接 XPT；文件 HEAD 200。未下载 XPT、未核个体记录或文件哈希。 [发行原页](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BPXO_L.htm) · [获取入口](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BPXO_L.xpt) · [发行、记录或权利](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BPXO_L.htm) · [发行、记录或权利](https://wwwn.cdc.gov/nchs/nhanes/Search/DataPage.aspx?Component=Examination&Cycle=2021-2023) · [发行、记录或权利](https://www.cdc.gov/other/agencymaterials.html)

**POP-02 · 2023 BRFSS Survey Data and Documentation — Combined Landline and Cell Phone Annual Data**

CDC National Center for Chronic Disease Prevention and Health Promotion / BRFSS · BRFSS 2023 / LLCP2023XPT.zip · None。2023 年调查，发布页说明 September update，XPT HEAD Last-Modified 为 2024-09-10；发布页 Last Reviewed 为 2025-05-05，未独立核首次发布日期。

- **E 标签**　`E.MED.POH.HER.HEE.POP`（E03.05.02.01），生命科学 > 医学、药学与人类健康科学 > 人群健康与疾病预防 > 健康风险与预防干预 > 环境、行为及职业暴露与健康。归人群健康中的暴露与结局支线。公开调查中的多种主题不构成专门疾病试验。
- **对象与观测单位**　抽样覆盖的人群与人群健康指标。一份固定电话或手机调查答卷记录，记录自报行为风险和健康信息；主要是抽样问卷单位。规模及分母为 发布页的 2023 年合并记录数 433,323。没有核组合文件内的逐行数值或子组实际分母。
- **上下文与权利**　2023 Combined Landline and Cell Phone 年度数据的 SAS Transport 文件。格式 按官方版发布的 XPT 或 ZIP。CDC 通用公开重用说明是公共领域默认政策并列有例外；该 ZIP 发布页未见单独许可文本。CDC 与参与辖区公布的年度 Behavioural Risk Factor Surveillance System 调查。

官方年度页链接 ZIP，HEAD 200。页面标示大小与响应头不同，未拉取文件核对；内容哈希和逐行总数未复算。 [发行原页](https://www.cdc.gov/brfss/annual_data/annual_2023.html) · [获取入口](https://www.cdc.gov/brfss/annual_data/2023/files/LLCP2023XPT.zip) · [发行、记录或权利](https://www.cdc.gov/brfss/annual_data/annual_2023.html) · [发行、记录或权利](https://www.cdc.gov/other/agencymaterials.html)

#### 上市后药物不良事件报告 · ADR

**ADR-01 · openFDA Drug Adverse Event Reports: 2024 Q4**

U.S. Food and Drug Administration / openFDA · openFDA drug/event 2024 Q4 / 28 partitions · None。报告分区标记 2024 Q4；所核 openFDA drug/event 全量清单 export_date 2026-12-07，manifest meta.last_updated 2026-12-09。回溯导出日期不得当作原季度发布日期。

- **E 标签**　`E.MED.THS.PHS.DRT.ADR`（E03.04.03.02），生命科学 > 医学、药学与人类健康科学 > 治疗物质与药物科学 > 药物体内过程及安全性 > 药物毒理与安全性。主判以临床用药物质安全过程为主，保留药物安全层。
- **对象与观测单位**　公开药物安全个案及不良事件。一份报告记录，涵盖所报不良事件、用药错误等。报告条目不等于经证实的独立受害人数、因果关系或发生率分母。规模及分母为 该发布清单 28 个分片、合计 335,569 记录。给出的精确下载为第 1 分片，清单列为 12,000 记录。
- **上下文与权利**　选 2024 Q4 及其第 1 个可直接核的公开 ZIP 分片；完整季度的文件清单由 download.json 给出。格式 发布方 JSON 或压缩打包文本。openFDA 官方 License 页面声明经 openFDA 提供的数据为公共领域、CC0 1.0 dedication，并列出特定第三方内容例外；此处仅引用药品不良事件导出。FAERS 来源的 openFDA Drug Adverse Event API 导出。已定位季度范围并可从清单复核子文件。

官方 manifest 与产品说明读取 HTTP 200；第 1 个 ZIP 分片 HEAD 200，未下载。 [发行原页](https://open.fda.gov/apis/drug/event/) · [获取入口](https://download.open.fda.gov/drug/event/2024q4/drug-event-0001-of-0028.json.zip) · [发行、记录或权利](https://open.fda.gov/apis/drug/event/) · [发行、记录或权利](https://api.fda.gov/download.json) · [发行、记录或权利](https://open.fda.gov/license/)

**ADR-02 · Canada Vigilance Adverse Reaction Online Database — Data Extract**

Health Canada / Canada Vigilance Program · Health Canada extract through 2026-08-31; Open Government collection 9cbaef00-b52c-4a70-9fed-d9aa8263ab74 · None。官网生产者下载发布说明为月度更新，当前覆盖 1965 至 2026-08-31；该不是下载页发布日期。

- **E 标签**　`E.MED.THS.PHS.DRT.ADR`（E03.04.03.02），生命科学 > 医学、药学与人类健康科学 > 治疗物质与药物科学 > 药物体内过程及安全性 > 药物毒理与安全性。按治疗物质的上市后安全证据归安全性子类，不把疑似报告作为因果或临床诊断。
- **对象与观测单位**　公开药物安全个案及不良事件。一份疑似不良反应报告及其关联记录；原发布者将层级分开，不能按关联表行数统计独立案例。规模及分母为 正式下载页说明覆盖 1965 至 2026-08-31、以压缩 ASCII 文本文件发布。未见该快照记录数，不估算。
- **上下文与权利**　Health Canada 官网当前月度提取 ZIP，独立记录开放政府目录登记和当前直链。格式 发布方 JSON 或压缩打包文本。Open Government Canada 同名数据目录标注 Open Government Licence – Canada；当前生产者下载未单独绑定许可证或散列。使用同时遵循发布者资料解释与隐私告示。加拿大上市健康产品的疑似不良反应报告及相关字段；公开数据提供药物警戒信息。

Health Canada 当前发布者直链 HEAD 200；Open Government 登记的另一资源传输路径 HEAD 被访问层阻断，未判定两文件相同。无压缩包下载。 [发行原页](https://www.canada.ca/en/health-canada/services/drugs-health-products/medeffect-canada/adverse-reaction-database/canada-vigilance-online-database-data-extract.html) · [获取入口](https://www.canada.ca/content/dam/hc-sc/migration/hc-sc/dhp-mps/alt_formats/zip/medeff/databasdon/extract_extrait.zip) · [发行、记录或权利](https://www.canada.ca/en/health-canada/services/drugs-health-products/medeffect-canada/adverse-reaction-database/canada-vigilance-online-database-data-extract.html) · [发行、记录或权利](https://www.canada.ca/en/health-canada/services/drugs-health-products/medeffect-canada/adverse-reaction-database/medeffect-canada-caveat-privacy-statement-interpretation-data-search-canada-vigilance-adverse-reaction-online-database.html) · [发行、记录或权利](https://open.canada.ca/data/api/3/action/package_show?id=9cbaef00-b52c-4a70-9fed-d9aa8263ab74)

#### 临床试验聚合结果 · CTR

**CTR-01 · The LIFE Study – Lifestyle Interventions and Independence for Elders**

ClinicalTrials.gov / U.S. National Library of Medicine，登记结果由 University of Florida 提交 · NCT01072500 · 2016-04-18。Results First Posted: ESTIMATED；最近记录更新 2018-05-07（ACTUAL）。

- **E 标签**　`E.MED.POH.HER.PRP.CTR`（E03.05.02.02），生命科学 > 医学、药学与人类健康科学 > 人群健康与疾病预防 > 健康风险与预防干预 > 预防医学与公共卫生干预。A 以防止老年活动能力障碍的研究目标归预防医学。E 以人群风险预防及健康干预的功能结局归人群健康分支；试验招募对象不是住院康复数据库。
- **对象与观测单位**　临床登记研究的汇总干预结果。随机试验的参加者聚合结局。主要结局 Major Mobility Disability, Defined as Incapacity to Walk 400 Meters，官方单位 participants；观察范围 Median 2.7 years/Average 2.6 years。规模及分母为 实际纳入 1,635 人；主要终点评价分母按组为 818 与 817 人。未取得个体级分组记录。
- **上下文与权利**　已发布主要结局为活动能力障碍发生情况的试验组别聚合结果。格式 ClinicalTrials.gov API JSON。公开注册记录和官方 API JSON 可读；本轮未确认登记内容的独立再分发许可证。公开注册结果中的临床研究聚合数据。研究注册时窗 2010-02 至 2014-12。

官方 API GET 200，hasResults=true 且实际 resultsSection 有主要结局单位和分母；同一 JSON HEAD 200。未获取个体数据或协议文件。 [发行原页](https://clinicaltrials.gov/study/NCT01072500?tab=results) · [获取入口](https://clinicaltrials.gov/api/v2/studies/NCT01072500) · [发行、记录或权利](https://clinicaltrials.gov/api/v2/studies/NCT01072500)

**CTR-02 · Look AHEAD: Action for Health in Diabetes**

ClinicalTrials.gov / U.S. National Library of Medicine，登记结果由 Wake Forest University Health Sciences 提交 · NCT00017953 · 2023-08-02。Results First Posted: ACTUAL；最近记录更新 2023-08-02（ACTUAL）。

- **E 标签**　`E.MED.ORS.INT.CVS.CTR`（E03.02.01.01），生命科学 > 医学、药学与人类健康科学 > 器官系统与专科医学 > 内科及器官系统疾病 > 心血管疾病。以慢病临床实际结局在同主题独立归属。糖尿病是研究人群背景，可供关联检索，不因生活方式介入将整个记录归药物科学。
- **对象与观测单位**　临床登记研究的汇总干预结果。随机试验的参加者聚合结局。主要结局 First Occurrence of a Severe Cardiovascular Event，官方单位 Participants；观察范围 up to 11 years。规模及分母为 实际纳入 5,145 人；主要终点评价分母按组为 2570 与 2575 人。未取得个体级分组记录。
- **上下文与权利**　已发布主要结局为严重心血管事件的试验组别聚合结果。格式 ClinicalTrials.gov API JSON。公开注册记录和官方 API JSON 可读；本轮未确认登记内容的独立再分发许可证。公开注册结果中的临床研究聚合数据。研究注册时窗 2001-06 至 2020-06-30。

官方 API GET 200，hasResults=true 且实际 resultsSection 有主要结局单位和分母；同一 JSON HEAD 200。未获取个体数据或协议文件。 [发行原页](https://clinicaltrials.gov/study/NCT00017953?tab=results) · [获取入口](https://clinicaltrials.gov/api/v2/studies/NCT00017953) · [发行、记录或权利](https://clinicaltrials.gov/api/v2/studies/NCT00017953)

#### 齿科生物材料及器件性能 · BMT

**BMT-01 · 窄直径牙种植体–基台组件的配合与断裂强度**

Ruschel 等，SciELO Figshare 发布 · doi:10.6084/m9.figshare.14304784.v1 · v1，2021-03-25。

- **E 标签**　`E.ENG.BMT.BIF.BMT`（E05.03.02），生命科学 > 生物设计、工程与制造科学 > 多细胞工程与生物材料 > 生物材料与生物界面。人体牙科用途和材料/器件性能问题同时明确。
- **对象与观测单位**　牙种植体与基台组件、金属冠配合。器件组 × 配合或断裂力学指标。规模及分母为 研究说明 64 件组件，分 4 组；发布包括 4 张 XLS 和 4 个图文件。
- **上下文与权利**　组件界面配合与断裂性能，比较组见发布说明。格式 XLS 及 PNG/JPG 图。CC BY 4.0。样例获取链接定位 Table_1.xls；仍可从项目页获取同版其他表，研究总数不等于所有表的行数。

固定发行提供具名文件链接，以发布文件清单为准。 [发行原页](https://scielo.figshare.com/articles/dataset/Internal_and_Marginal_Fit_and_Fracture_Strength_of_Narrow_Diameter_Dental_Implant-Abutment_Assembly/14304784/1) · [获取入口](https://ndownloader.figshare.com/files/27207964) · [版本、观测对象、许可与文件](https://api.figshare.com/v2/articles/14304784/versions/1)

**BMT-02 · 牙科复合材料的机械性能比较**

Domarecka 等，Zenodo 发布 · doi:10.5281/zenodo.5569184 · 2021-10-17 固定发行。

- **E 标签**　`E.ENG.BMT.BIF.BMT`（E05.03.02），生命科学 > 生物设计、工程与制造科学 > 多细胞工程与生物材料 > 生物材料与生物界面。共同交付是已设计临床用途材料的性能比较。
- **对象与观测单位**　牙科修复用复合材料。具名材料/样片 × 力学参数与测量状态。规模及分母为 发布研究涉及 9 种材料，档案列 6 张量化工作簿及 1 份说明。
- **上下文与权利**　弯曲强度、弹性模量、拉伸强度、硬度或收缩应力。格式 XLSX 和 TXT。CC BY 4.0。获取示例为弯曲强度分量，材料数量来自编制者摘要，文件行数未复算。

固定发行提供公开工作簿。 [发行原页](https://zenodo.org/records/5569184) · [获取入口](https://zenodo.org/api/records/5569184/files/Flexural%20strength%20%28FS%29.xlsx/content) · [指标、规模、许可与文件](https://zenodo.org/api/records/5569184)

#### 独立生物医学影像基准 · BCH

**BCH-01 · Medical Segmentation Decathlon**

Registry of Open Data on AWS；挑战原作者团队 · doi:10.60489/roda.926z9l · AWS 登记 1.0；2020 年登记。

- **E 标签**　`E.MET.SCA.BIM.SCM.BCH`（E06.03.01.02），生命科学 > 生命科学研究方法与计算科学 > 科学人工智能与自主科研 > 生物科学学习模型及能力验证 > 科学模型训练与能力评测。当编目对象为十项独立分割任务组成的评测发行时，主对象为模型评测。底层影像临床主题可供发现，单独发行另判。
- **对象与观测单位**　用独立任务定义组织的多种医学体影像。三维影像及其任务定义与分割参考标签。规模及分母为 发布论文报告 2,633 组图像、10 个分割任务。
- **上下文与权利**　基准统一组织多个任务和训练/测试角色，既有影像可另按科学内容编目。格式 任务包 TAR 内分发影像及标注。AWS 版面显示 CC-BY-SA 4.0，链接指 CC BY 4.0；使用时待确认适用权利。下载链接指向 Task09 示例任务，完整任务列表见官方注册桶。

官方 S3 公开桶，指定任务包 HEAD 200。 [发行原页](https://registry.opendata.aws/msd/) · [获取入口](https://msd-for-monai.s3.us-west-2.amazonaws.com/Task09_Spleen.tar) · [基准身份、任务、规模或取数](https://api.datacite.org/dois/10.60489/roda.926z9l) · [基准身份、任务、规模或取数](https://registry.opendata.aws/msd/) · [基准身份、任务、规模或取数](https://www.nature.com/articles/s41467-022-30695-9) · [基准身份、任务、规模或取数](https://msd-for-monai.s3.us-west-2.amazonaws.com/Task09_Spleen.tar)

**BCH-02 · MedMNIST+ 生物医学影像分类基准**

MedMNIST 项目组，Zenodo 分发 · doi:10.5281/zenodo.10519652 · 3.0，2024-01-16。

- **E 标签**　`E.MET.SCA.BIM.SCM.BCH`（E06.03.01.02），生命科学 > 生命科学研究方法与计算科学 > 科学人工智能与自主科研 > 生物科学学习模型及能力验证 > 科学模型训练与能力评测。交付对象是标准化任务、样本标签和划分，供比较模型。
- **对象与观测单位**　2D 与 3D 医学影像分类任务。带分类标签和发布划分的标准化影像样本，按任务分包。规模及分母为 12 种 2D 和 6 种 3D 子数据集，发布方报告约 70.8 万 2D 和 1 万 3D 图像。
- **上下文与权利**　多尺寸发布；原始成像资料和标准化基准版本可分开回查。格式 NumPy NPZ。CC BY 4.0；发布方把 DermaMNIST 单列为 CC BY-NC 4.0。获取链接例为 RetinaMNIST；不同尺寸是同源影像的标准化表示，规模按项目描述登记。

Zenodo 固定版提供分任务和分尺寸文件。 [发行原页](https://zenodo.org/records/10519652) · [获取入口](https://zenodo.org/api/records/10519652/files/retinamnist.npz/content) · [固定版本、样本范围、许可与获取](https://zenodo.org/api/records/10519652) · [任务定义](https://medmnist.com/)

#### 生态过程模型与格网估计 · SIM

**SIM-01 · MODIS/Terra Net Primary Production Gap-Filled Yearly L4 Global 500m SIN Grid**

NASA LP DAAC · doi:10.5067/MODIS/MOD17A3HGF.061 · V061，目录登记年 2021。

- **E 标签**　`E.ECO.ECE.ECE.ECF.SIM`（E02.03.01.01），生命科学 > 演化、生态与生物多样性科学 > 生态系统、环境响应与保护 > 生态系统与环境过程 > 生态系统功能与生物地球化学。主要结果描述生态系统生产力，算法估计的角色独立于直接生态观测。
- **对象与观测单位**　生态生产力、碳或水分过程的计算输出。年尺度、标称500米格网生产力估计单元；遥感驱动的估计结果，原始影像和独立评测不随之归同一范围。规模及分母为 按年、500 m 名义格网，未计算发行瓦片总量。
- **上下文与权利**　主要结果描述生态系统生产力，算法估计的角色独立于直接生态观测。格式 格网发行目录（NASA）。已核 Earthdata/CMR 特定发行目录，文件访问按 Earthdata 条件执行；发行专属许可待核。保留观测、估算、情景和独立评测的证据角色。

已核 Earthdata/CMR 特定发行目录，文件访问按 Earthdata 条件执行；发行专属许可待核。 [发行原页](https://doi.org/10.5067/MODIS/MOD17A3HGF.061) · [获取入口](https://search.earthdata.nasa.gov/search/granules?p=C2565791034-LPCLOUD) · [固定发行、变量范围和文件](https://api.datacite.org/dois/10.5067/modis/mod17a3hgf.061) · [固定发行、变量范围和文件](https://cmr.earthdata.nasa.gov/search/collections.json?short_name=MOD17A3HGF&version=061)

**SIM-02 · ORCHIDEE-MICT terrestrial biosphere model output variables**

Dryad；ORCHIDEE-MICT研究作者团队 · doi:10.5061/dryad.p2ngf1vtq · v3，2022-09-21。

- **E 标签**　`E.ECO.ECE.ECE.ECF.SIM`（E02.03.01.01），生命科学 > 演化、生态与生物多样性科学 > 生态系统、环境响应与保护 > 生态系统与环境过程 > 生态系统功能与生物地球化学。发布对象是生态碳与水相关的模型输出；与原始验证观测和通用模型评测工具分别处理。与 NASA 生产力估计发布者、数据实体及产出方式独立。
- **对象与观测单位**　生态生产力、碳或水分过程的计算输出。两组模型情景的陆地生态模拟输出，包括土壤水分和净生物群区生产力。细粒度空间、时间单位和每一变量单位未核。规模及分母为 2 个 NetCDF 输出文件，另有说明文件。
- **上下文与权利**　发布对象是生态碳与水相关的模型输出；与原始验证观测和通用模型评测工具分别处理。与 NASA 生产力估计发布者、数据实体及产出方式独立。格式 NetCDF、TXT。公开 Dryad v3 固定版本文件清单；登记 CC0 1.0。保留观测、估算、情景和独立评测的证据角色。

公开 Dryad v3 固定版本文件清单；登记 CC0 1.0。 [发行原页](https://doi.org/10.5061/dryad.p2ngf1vtq) · [获取入口](https://datadryad.org/api/v2/versions/197429/files) · [固定发行、变量范围和文件](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.p2ngf1vtq) · [固定发行、变量范围和文件](https://datadryad.org/api/v2/versions/197429) · [固定发行、变量范围和文件](https://datadryad.org/api/v2/versions/197429/files)

#### 分类名录与物种名称骨架 · TAX

**TAX-01 · World Flora Online Plant List June 2026**

The World Flora Online Consortium；Zenodo 归档 · doi:10.5281/zenodo.20782718 · 2026-06，2026-06-21。

- **E 标签**　`E.ECO.EVS.TAS.SPI.TAX`（E02.01.01.01），生命科学 > 演化、生态与生物多样性科学 > 生命演化与生物分类 > 分类、系统发育与生物多样性 > 物种鉴定与分类。核心交付为分类名录和名称关系，属于分类/系统学，出现观测与演化机制研究另立对象。
- **对象与观测单位**　植物分类单元和科学名。植物科学名、分类单元及接受、异名和层级关系；名录主体不同于现场物种发生记录。规模及分母为 1 套名录 ZIP，正式条目数未取件复算。
- **上下文与权利**　植物物种和名称接受关系。格式 ZIP 名录。CC0 1.0，Zenodo 记录标 open。条目和原 ZIP 未读取。区分名称、异名和分类单元；ZIP 未下载。

固定档案接口 HEAD 200。 [发行原页](https://zenodo.org/records/20782718) · [获取入口](https://zenodo.org/api/records/20782718/files/wfo_plantlist_2026-06.zip/content) · [发行、权利、文件和名称范围](https://api.datacite.org/dois/10.5281/zenodo.20782718) · [发行、权利、文件和名称范围](https://zenodo.org/api/records/20782718) · [发行、权利、文件和名称范围](https://zenodo.org/api/records/20782718/files/wfo_plantlist_2026-06.zip/content)

**TAX-02 · GBIF Backbone Taxonomy 2023-08-28**

GBIF Secretariat · doi:10.15468/39omei（固定归档 2023-08-28） · 2023-08-28 固定存档。

- **E 标签**　`E.ECO.EVS.TAS.SPI.TAX`（E02.01.01.01），生命科学 > 演化、生态与生物多样性科学 > 生命演化与生物分类 > 分类、系统发育与生物多样性 > 物种鉴定与分类。直接科学交付为分类骨架及名称归并。
- **对象与观测单位**　多界科学名与分类单元。合成分类骨架中的学名条目及层级和名称链接。规模及分母为 档案 ZIP 响应头 971,465,842 B；不将文件大小或来源名称计数当作独立物种数。
- **上下文与权利**　分类汇编整合多个目录，不是物种发生发布。格式 Darwin Core Archive ZIP。目录元数据登记 CC BY 4.0。引用源数据可能交叠，采用不同编制范围的发布作结构示例。

使用归档日期目录下的固定 ZIP，响应头 200。 [发行原页](https://doi.org/10.15468/39omei) · [获取入口](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/backbone.zip) · [身份、发布、权利与分类范围](https://api.gbif.org/v1/dataset/d7dddbf4-2cf0-4f39-9b2a-bb099caae36c) · [固定发行目录](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/) · [固定获取](https://hosted-datasets.gbif.org/datasets/backbone/2023-08-28/backbone.zip)

### 核验和使用

项目还保留按传统学科组织的 A 路径供内部交叉校对。

本稿标注依据为官方发行、版本化元数据、可取得的目录或公开清单。字段、原证定位和取证状态可从附表回查。不同表中病例、受试者、样品、测次、文件数和模型预估数分别保留。正式下载权限和再使用权按各发行条款处理。

[完整 E 标签字典及数据集标注](E标签字典与数据集标注.xlsx) · [E 研究基线](https://github.com/TenetJustin/LifeScience-AI4S/tree/ef0f63fa2d046f60b2ca6a9cf561fc1a843e4603/02_taxonomy/phase_03)
