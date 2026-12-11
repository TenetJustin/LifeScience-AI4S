# 生命科学 AI 关键数据集建设方案与双轨标签示范

面向我国从事科学智能研究的高校、院所与科研机构 · 2026 年 12 月 11 日

本稿回答关键数据类型与来源、双轨标签及逐类示范两题。首批收录 6 种数据类型，每种提供 2 个有具体发布和获取入口的数据集。范围按科研可用性、资产边界和证据可回查性确定，覆盖序列、结构、表达、临床影像和生理测量、群落观测等代表性场景。

## 一、应收录的数据类型与获取入口

| 数据类型 | 应获取什么 | 代表性平台 | 本稿具体发布/获取 |
| --- | --- | --- | --- |
| 参考基因组组装 | 可定位的参考组装及对应注释发行，记录组装与注释各自版本。 | [NCBI Datasets Genome](https://www.ncbi.nlm.nih.gov/datasets/genome/)、[国家基因组科学数据中心 GWH](https://ngdc.cncb.ac.cn/gwh/) | [REF-01 获取](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/)、[REF-02 获取](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) |
| 实验测定的大分子三维结构 | 有实验测定依据并发布坐标的结构记录。示范限独立 PDB 结构条目。 | [RCSB PDB](https://www.rcsb.org/) | [STR-01 获取](https://files.rcsb.org/download/1MBO.cif)、[STR-02 获取](https://files.rcsb.org/download/2CBA.cif) |
| 基因表达测量 | 有物种、组织或细胞背景及测定平台的实测表达矩阵。 | [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/)、[10x Genomics 公开数据集](https://www.10xgenomics.com/datasets)、[国家基因组科学数据中心 GSA](https://ngdc.cncb.ac.cn/gsa/) | [EXP-01 获取](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/GSE5630_series_matrix.txt.gz)、[EXP-02 获取](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz) |
| 带人工标注的胸部 CT | 与胸部 CT 配对的放射科医师或放疗医师标注。示范分别覆盖肺结节与肺癌。 | [The Cancer Imaging Archive](https://www.cancerimagingarchive.net/browse-collections/) | [IMG-01 获取](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia)、[IMG-02 获取](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia) |
| 带参考标注的临床心电波形 | 临床 ECG 波形和可对应的参考标注，记录导联或通道、采样率和时长。 | [PhysioNet](https://physionet.org/) | [ECG-01 获取](https://physionet.org/content/ptb-xl/1.0.3/#files-panel)、[ECG-02 获取](https://physionet.org/content/mitdb/1.0.0/#files-panel) |
| 野外生物群落观测 | 按调查规程获取的物种或群落测量，有地点、时间和明确的观察尺度。 | [NEON 数据产品目录](https://data.neonscience.org/data-products/explore) | [ECO-01 获取](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026)、[ECO-02 获取](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) |

GWH 和 GSA 是国内检索入口。表中每条样例以自身发布和获取链接为准。

## 二、双轨标签字典与标注

A 从传统学科定位数据，A 专属标签侧重学科主题、研究对象和专业测量内容。E 从综合科学结构定位，E 专属标签强调科学角色、组织尺度和证据性质。两轨分别依据资产直接交付和来源材料选择单一示范路径，共用发布方、版本、许可、观测单位、质量和科学关联。同一数据集只登记一次资产事实。

### 试行检索号

检索号按「轨道.逐级英文助记段.数据类型段」生成。段内连字符连接词，点表示树层级。采用完整段边界的前缀检索，例如 `A.GEN.GENOME` 命中基因组学节点及其后代；仅匹配等于前缀或以此前缀加点起始的编号。检索号、发布版本、DOI 或数据库登录号分别存储。映射关系独立登记，跨轨检索不据名称自动改写主归。两套完整字典随工作簿提供，分别覆盖 A 的 310 个节点与 E 的 332 个节点，另有类型挂载表和原树编号，可按中英文和代码查询。

拟南芥参考组装示例，A 用 `A.GEN.GENOME.REFGEN.REFASM`，E 用 `E.LIFE.HEREDITY.GENOME-ORG.REFGEN.REFASM`。这里 `GENOME` 表示基因组学，`REFGEN` 表示原树的参考基因组主题，`REFASM` 标明资产是参考组装。

试行字典版本 AE-DEMO-0.1，绑定 Phase 03 V1.0。各段在本版固定。后续节点改名或迁移时从历史字典保留旧检索号，并登记新号、原因、生效版本与方向。原树节点编号继续作为对应键。范围拆分时保留多个迁移候选，由原资产证据决定接续路径。

### 四类使用场景

| 使用者场景 | 所需标签 | 使用示例 |
| --- | --- | --- |
| 科研检索 | 两轨原树路径、助记检索号、对象、测量方法及数据类型 | 搜心血管主类，用 ECG 类型筛选，再区分记录级与逐拍标注。 |
| AI 模型研发 | 观测单位、输入和标注、质量限制、用途建议、划分单位及许可 | PTB-XL 同一患者和同一记录的两个采样率留在同一划分。 |
| 统一数据基础设施 | 发布方、登录号或 DOI、版本、获取入口、组织格式和源哈希 | 同一发行只建一个资产主记录，用两条轨道记录引用它。配对 GenBank/RefSeq 独立核验。 |
| 科学知识库与科研 Agent | 数据—论文、软件、项目、规程或组件的有类型关联，附原证定位 | Agent 查询水稻组装时可回到 BioProject 和原始组装记录，说明配对记录是否可互换。 |

### 数据类型专属字段

| 类型 | 收录 | 排除 | 专属字段 |
| --- | --- | --- | --- |
| 参考基因组组装 | 可定位的参考组装及对应注释发行，记录组装与注释各自版本。 | 原始读段、独立变异队列、以育种性状为主的研究数据。 | 物种及 TaxID、品种或生态型、assembly accession.version、组装级别、染色体数、总长度 bp、注释版本 |
| 实验测定的大分子三维结构 | 有实验测定依据并发布坐标的结构记录。示范限独立 PDB 结构条目。 | 纯预测模型、模拟轨迹及以相互作用测定为主要交付的记录。 | 分子及来源物种、PDB ID、条目修订、测定方法、分辨率 Å、聚合物实体数、坐标格式 |
| 基因表达测量 | 有物种、组织或细胞背景及测定平台的实测表达矩阵。 | 参考序列、只有基因集富集结果的工作、模型生成的未实测矩阵。 | 组织/细胞、测定方式、行列粒度、样品/细胞/供者分别计数、基因或探针索引、处理版本 |
| 带人工标注的胸部 CT | 与胸部 CT 配对的放射科医师或放疗医师标注。示范分别覆盖肺结节与肺癌。 | 只有影像目录、没有对应标注的 CT，及来源未明的模型生成标注。 | 受试者/病例、解剖部位、CT、影像格式、标注结构和来源、结节或诊断对象、使用限制 |
| 带参考标注的临床心电波形 | 临床 ECG 波形和可对应的参考标注，记录导联或通道、采样率和时长。 | 只有心率汇总或症状描述的资料、合成波形和缺少关联键的独立标签表。 | 导联或通道、采样率 Hz、记录时长、受试者和记录数、人工标注粒度、波形格式 |
| 野外生物群落观测 | 按调查规程获取的物种或群落测量，有地点、时间和明确的观察尺度。 | 无调查规程的汇总榜单、模型预测丰度及未经证明的缺报转零。 | 分类单元、站点、时间、点位/样方、计数/出现/盖度、调查规程、发行和探测条件 |

### 已填好的十二条记录

#### 参考基因组组装 · REFASM

**REF-01 · 拟南芥 TAIR10.1**

TAIR 提交，NCBI RefSeq 分发 · GCF_000001735.4 · TAIR10.1，组装发布 2018-03-15，注释发布 2022-10-20。Arabidopsis thaliana，Columbia，TaxID 3702。观测单位为植物参考组装及该组装的序列组件。规模为5 条染色体，119,146,348 bp。

- **A 标签**  `A.GEN.GENOME.REFGEN.REFASM`（A01.01.01）。遗传与基因组学 / 模式植物 / 参考序列。发布主体是组装坐标和注释，归参考基因组。
- **E 标签**  `E.LIFE.HEREDITY.GENOME-ORG.REFGEN.REFASM`（E01.01.01.01）。自然组成 / 基因组尺度 / 序列组装。科学内容是遗传信息组织及固定坐标。
- **数据与风险条件**  染色体级组装，TAIR / Araport 注释独立记录。格式为 基因组 FASTA，注释 GFF。公开获取。专属许可待核，按 NCBI 政策及提交方条款判断复用。报告明确为参考组装。注释日与组装日分别记录。
- **AI 用途建议与关联**  基因组坐标参照和注释对齐。以独立组装或物种划分，避免相同参考片段跨集。关联项目为 NCBI BioProject PRJNA10719。

公开目录，可按固定登录号取件。 [发布页](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000001735.4/) · [获取入口](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/) · [身份、物种、长度、组装及注释版本](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCF_000001735.4/dataset_report) · [获取、格式](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/001/735/GCF_000001735.4_TAIR10.1/) · [权利范围](https://www.ncbi.nlm.nih.gov/home/about/policies/)

**REF-02 · 日本晴水稻 IRGSP-1.0**

NIAS 提交，NCBI GenBank 分发 · GCA_001433935.1 · IRGSP-1.0，组装发布 2015-10-10，所列注释发布 2024-04-04。Oryza sativa Japonica Group，Nipponbare，TaxID 39947。观测单位为植物参考组装及该组装的序列组件。规模为12 条染色体，373,795,655 bp。

- **A 标签**  `A.GEN.GENOME.REFGEN.REFASM`（A01.01.01）。遗传与基因组学 / 作物物种 / 参考序列。按参考坐标的直接交付归类，作物身份用于检索。
- **E 标签**  `E.LIFE.HEREDITY.GENOME-ORG.REFGEN.REFASM`（E01.01.01.01）。自然组成 / 基因组尺度 / 序列组装。观察对象为基因组组织，资产未交付农业生产结局。
- **数据与风险条件**  染色体级 GenBank 组装，配对 RefSeq 状态及组件有差异。格式为 基因组 FASTA，注释 GFF。公开获取。专属许可待核，按 NCBI 政策及提交方条款判断复用。GenBank 记录登录页为 current，同名配对 RefSeq 已 suppressed，不能互换，亦不宣称是物种最新组装。
- **AI 用途建议与关联**  水稻参考坐标和基因注释对齐。按组装或品种隔离，区分组件差异。关联项目为 NCBI BioProject PRJDB1747。

公开目录，可按固定登录号取件。 [发布页](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001433935.1/) · [获取入口](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) · [身份、版本、物种、长度及 GenBank/RefSeq 差异](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCA_001433935.1/dataset_report) · [获取、格式](https://ftp.ncbi.nlm.nih.gov/genomes/all/GCA/001/433/935/GCA_001433935.1_IRGSP-1.0/) · [权利范围](https://www.ncbi.nlm.nih.gov/home/about/policies/)

#### 实验测定的大分子三维结构 · ATOM3D

**STR-01 · 氧合肌红蛋白结构**

wwPDB 沉积，RCSB PDB 分发 · 1MBO · 条目修订 2.3，2026-08-12。肌红蛋白，Physeter macrocephalus。观测单位为单条蛋白结构沉积。规模为1 个聚合物实体，1.6 Å。

- **A 标签**  `A.MOL.STRUCT.MACROMOL3D.ATOM3D`（A02.03.01）。结构生物学 / 单蛋白 / 坐标。主体是肌红蛋白的三维结构。
- **E 标签**  `E.LIFE.MOL-STRUCT.MACROMOL.MACROMOL3D.ATOM3D`（E01.04.01.01）。自然组成 / 分子尺度 / 实验结构。科学交付是分子空间构型，配体状态作属性。
- **数据与风险条件**  X 射线衍射。单蛋白结构沉积。格式为 PDBx/mmCIF。CC0 1.0，适用 PDB 档案坐标。条目修订和分辨率来自 RCSB 元数据。无模型训练或外部评测结果声明。
- **AI 用途建议与关联**  实验坐标参照、结构质量评估。按蛋白同源簇与沉积时间分组。关联论文为 doi:10.1016/0022-2836(80)90262-4。

公开直链。 [发布页](https://www.rcsb.org/structure/1MBO) · [获取入口](https://files.rcsb.org/download/1MBO.cif) · [修订、方法、分辨率、实体数、论文](https://data.rcsb.org/rest/v1/core/entry/1MBO) · [分子及来源物种](https://data.rcsb.org/rest/v1/core/polymer_entity/1MBO/1) · [权利](https://www.rcsb.org/pages/policies)

**STR-02 · 人碳酸酐酶 II 结构**

wwPDB 沉积，RCSB PDB 分发 · 2CBA · 条目修订 1.5，2024-10-23。碳酸酐酶 II，Homo sapiens。观测单位为单条蛋白结构沉积。规模为1 个聚合物实体，1.54 Å。

- **A 标签**  `A.MOL.STRUCT.MACROMOL3D.ATOM3D`（A02.03.01）。结构生物学 / 单蛋白 / 坐标。以单个沉积的三维蛋白结构为资产。
- **E 标签**  `E.LIFE.MOL-STRUCT.MACROMOL.MACROMOL3D.ATOM3D`（E01.04.01.01）。自然组成 / 分子尺度 / 实验结构。定位到实测构型，不继承论文中的其他沉积。
- **数据与风险条件**  X 射线衍射。2CBA 仅指单条沉积，论文还讨论其他结构。格式为 PDBx/mmCIF。CC0 1.0，适用 PDB 档案坐标。规模限条目聚合物实体。论文研究范围大于该沉积。
- **AI 用途建议与关联**  实验坐标参照、结构质量评估。按蛋白同源簇与沉积时间分组。关联论文为 doi:10.1016/0022-2836(92)90531-N。

公开直链。 [发布页](https://www.rcsb.org/structure/2CBA) · [获取入口](https://files.rcsb.org/download/2CBA.cif) · [修订、方法、分辨率、实体数、论文](https://data.rcsb.org/rest/v1/core/entry/2CBA) · [分子及来源物种](https://data.rcsb.org/rest/v1/core/polymer_entity/2CBA/1) · [权利](https://www.rcsb.org/pages/policies)

#### 基因表达测量 · EXPR

**EXP-01 · AtGenExpress 拟南芥叶片发育表达**

AtGenExpress 提交，NCBI GEO 分发 · GSE5630 · GSE5630，公开 2007-01-08，版本号未单列，证据快照见索引。Arabidopsis thaliana，叶片发育系列。观测单位为探针 × GEO 样品；技术和生物重复按样品元数据另查。规模为60 个 GEO 样品登记。

- **A 标签**  `A.MOL.RNA.TRANSCRIPT.EXPR`（A02.01.03）。核酸与 RNA 生物学 / 叶片 / 芯片表达。资产交付是探针对样品的表达测量，叶片发育作条件。
- **E 标签**  `E.LIFE.EXPRESSION.RNA.TRANSCRIPT.EXPR`（E01.02.02.03）。信息表达 / 组织尺度 / 实测转录状态。以组织样品中的转录状态为观测对象，测量平台作属性。
- **数据与风险条件**  Affymetrix 表达芯片，GPL198，叶片发育系列。格式为 Series Matrix TXT.gz，登记原始 CEL。公开获取。未见该系列专属许可，训练与再分发权利待核。以 n_samples 及 60 个 GSM 为准。项目总摘要使用另一统计口径，不用于该子系列计数。
- **AI 用途建议与关联**  表达表示学习、条件相关表达比较。按生物样品和发育条件分组，先核重复。关联项目为 NCBI BioProject PRJNA96819。

公开 FTP 目录，选择 Series Matrix。 [发布页](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE5630) · [获取入口](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/GSE5630_series_matrix.txt.gz) · [标题、平台、公开日、样品数、关联项目](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gds&id=200005630&retmode=json) · [获取和格式](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE5nnn/GSE5630/matrix/)

**EXP-02 · 健康供者 PBMC 单细胞表达**

10x Genomics · pbmc3k · 10x 发布标识 pbmc3k，Cell Ranger 1.1.0，2016-05-26 发布。Homo sapiens，健康供者外周血单个核细胞。观测单位为基因 × 单细胞条形码。规模为检测 2,700 个细胞，1 名供者。

- **A 标签**  `A.MOL.RNA.TRANSCRIPT.EXPR`（A02.01.03）。核酸与 RNA 生物学 / 外周血细胞 / 单细胞表达。主要交付是表达矩阵，筛选条件保留健康供者属性。
- **E 标签**  `E.LIFE.EXPRESSION.RNA.TRANSCRIPT.EXPR`（E01.02.02.03）。信息表达 / 单细胞尺度 / 实测转录状态。交付细胞表达状态，平台演示用途记为用途属性。
- **数据与风险条件**  单细胞 3′ 表达矩阵，按发布者数据页的健康供者与计数口径。格式为 稀疏表达矩阵，tar.gz。CC BY 4.0，保留署名。标题 3k 是数据集命名，正文及软件指标均为 2,700。单供者不能估计跨人泛化。
- **AI 用途建议与关联**  细胞表达表征或聚类流程验证。独立评测使用另外的供者与发行，不能把细胞随机拆分当跨供者评估。由软件生成为 10x Cell Ranger 1.1.0。

公开下载，选择过滤后的基因×条形码矩阵。 [发布页](https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0) · [获取入口](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz) · [版本、供者、处理、权利和获取](https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0) · [检测细胞数](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_metrics_summary.csv)

#### 带人工标注的胸部 CT · CHESTCT

**IMG-01 · LIDC-IDRI 肺结节影像**

The Cancer Imaging Archive (TCIA) · doi:10.7937/K9/TCIA.2015.LO9QL9SX · Version 4，2020-09-21。人胸部 CT，肺结节诊断与标注。观测单位为病例 CT 与放射科阅片标注。规模为原始说明 1,018 cases，平台表 1,010 subjects，分别登记。

- **A 标签**  `A.MED.DIAGNOSTIC.MEDIMAGE.CHESTCT`（A07.08.01）。医学诊断 / 胸部影像 / 肺结节。按影像与结节阅片证据归诊断主题，无全体病理确诊主张。
- **E 标签**  `E.HEALTH.CLINICAL.DIAGNOSTIC.MEDIMAGE.CHESTCT`（E03.03.02.01）。临床诊断 / 病例尺度 / 阅片证据。直接交付临床 CT 和阅片参考标注，诊断过程为主。
- **数据与风险条件**  胸部影像与两阶段阅片形成的 XML 标注。格式为 DICOM CT，XML 阅片标注。CC BY 3.0，限所引用的 TCIA 原始影像与标注条目。病例、受试者及结节为不同分母；多阅片者标注存在不一致。读者意见不能替代病理真值。
- **AI 用途建议与关联**  肺结节检测、分割和阅片者差异建模。按受试者分组，有配对序列一起分组。获取清单为 TCIA_LIDC-IDRI_20200921.tcia。

公开，TCIA/NBIA Data Retriever 读清单。 [发布页](https://www.cancerimagingarchive.net/collection/lidc-idri/) · [获取入口](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia) · [规模、版本、分发、权利及标注](https://www.cancerimagingarchive.net/collection/lidc-idri/) · [获取清单内容](https://www.cancerimagingarchive.net/wp-content/uploads/TCIA_LIDC-IDRI_20200921.tcia)

**IMG-02 · NSCLC-Radiomics 肺癌影像**

The Cancer Imaging Archive (TCIA) · doi:10.7937/K9/TCIA.2015.PF0M9REI · Version 4，2020-10-22。人，已确诊非小细胞肺癌。观测单位为患者治疗前 CT 与肿瘤相关标注。规模为422 名患者。

- **A 标签**  `A.MED.CANCER.CARE-PROGNOSIS.CHESTCT`（A07.02.03）。肿瘤科学 / 非小细胞肺癌 / 诊疗与预后。固定癌种、治疗前成像和队列上下文支撑肿瘤主归。
- **E 标签**  `E.HEALTH.DISEASE.CANCER.CARE-PROGNOSIS.CHESTCT`（E03.01.02.03）。肿瘤诊疗与预后 / 患者尺度 / 临床证据。疾病专队列及结局是组织数据的科学目标，CT 模态独立检索。
- **数据与风险条件**  人工肿瘤轮廓，另有关联临床文件。资产实体使用 Lung1 版本。格式为 DICOM CT，RTSTRUCT / SEG，临床 CSV 单列。原始影像条目 CC BY-NC 3.0，非商业用途限制。v4 修订关联 UID，SEG 是 RTSTRUCT 中可用标注的子集。论文所用其他队列单列。
- **AI 用途建议与关联**  肿瘤分割、影像及随访关联研究，按用途核权。按患者分组，独立中心验证，避免已见研究集合泄漏。关联论文为 doi:10.1038/ncomms5006。

公开，TCIA/NBIA Data Retriever 读清单。 [发布页](https://www.cancerimagingarchive.net/collection/nsclc-radiomics/) · [获取入口](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia) · [病例、版本、标注、权利、论文](https://www.cancerimagingarchive.net/collection/nsclc-radiomics/) · [获取清单内容](https://www.cancerimagingarchive.net/wp-content/uploads/NSCLC-Radiomics-Version-4-Oct-2020-NBIA-manifest.tcia)

#### 带参考标注的临床心电波形 · ECG

**ECG-01 · PTB-XL**

PhysioNet · doi:10.13026/kfzx-aw45 · 1.0.3。人，临床 12 导联 ECG。观测单位为单个 10 秒记录与记录级诊断或心电声明。规模为21,799 条记录，18,869 名患者。

- **A 标签**  `A.MED.INTERNAL.CARDIO.ECG`（A07.04.01）。心血管疾病 / 临床心电 / 记录级声明。数据围绕心电及临床诊断信息归心血管。
- **E 标签**  `E.HEALTH.ORGAN.INTERNAL.CARDIO.ECG`（E03.02.01.01）。器官系统疾病 / 患者记录 / 临床原始测量。观测对象为心脏电活动及诊断声明，波形技术单列。
- **数据与风险条件**  原始 500 Hz，另提供 100 Hz 降采样。同一记录可有多个声明。格式为 WFDB 波形与头文件，CSV 元数据。CC BY 4.0，保留署名。双采样率是同一记录的表示，患者和记录各自计数。人工标注适用范围按声明判断。
- **AI 用途建议与关联**  心电记录级多标签分类。按患者隔离，两个采样率放同一分组。子组件为 v1.0.3 的 records100 与 records500。

版本页提供文件树及下载。 [发布页](https://physionet.org/content/ptb-xl/1.0.3/) · [获取入口](https://physionet.org/content/ptb-xl/1.0.3/#files-panel) · [版本、DOI、记录数、患者数、采样率、授权和文件](https://physionet.org/content/ptb-xl/1.0.3/)

**ECG-02 · MIT-BIH Arrhythmia Database**

PhysioNet · doi:10.13026/C2F305 · 1.0.0。人，双通道动态心电，心律失常研究。观测单位为约半小时记录与心拍参考标注。规模为48 条记录，47 名受试者。

- **A 标签**  `A.MED.INTERNAL.CARDIO.ECG`（A07.04.01）。心血管疾病 / 动态 ECG / 心拍标签。心律失常与参考心拍为主要内容。
- **E 标签**  `E.HEALTH.ORGAN.INTERNAL.CARDIO.ECG`（E03.02.01.01）。器官系统疾病 / 患者时序 / 参考心拍。临床心律与逐拍记录归器官系统疾病科学。
- **数据与风险条件**  双通道、每通道 360 Hz，含参考心拍标注。格式为 WFDB 波形、头文件和参考注释。ODC Attribution License v1.0，保留署名。记录和受试者分母不同。可作为心拍任务参考，和 PTB-XL 的记录级标签不直接合并。
- **AI 用途建议与关联**  心拍检测和心律失常识别。按受试者分组，重叠窗口保持同组。子组件为 v1.0.0 的 .atr 心拍参考标注。

版本页提供文件树及下载。 [发布页](https://physionet.org/content/mitdb/1.0.0/) · [获取入口](https://physionet.org/content/mitdb/1.0.0/#files-panel) · [身份、版本、规模、采样率、授权、注释和获取](https://physionet.org/content/mitdb/1.0.0/)

#### 野外生物群落观测 · FIELDOBS

**ECO-01 · NEON 繁殖期陆鸟样点计数**

National Ecological Observatory Network · DP1.10003.001 / doi:10.48443/v6hs-mx57 · RELEASE-2026，2026-01-22 发布。繁殖期陆鸟、站点和样点。观测单位为六分钟样点事件中的检测，含分类鉴定、计数和观察距离。规模为2013-06-01 至 2024-07-31，208.3 MB（发行登记）。

- **A 标签**  `A.ECO.COMMUNITY.COMM-STRUCT.FIELDOBS`（A06.03.02）。群落生态学 / 陆鸟 / 计数。多分类单元同一调查框架，主交付为群落观测。
- **E 标签**  `E.ECO.POP-COMM.COMM-PROCESS.COMM-STRUCT.FIELDOBS`（E02.02.01.02）。种群与群落过程 / 调查事件尺度 / 原位观测。样点事件中的多物种观察支持群落分析。
- **数据与风险条件**  原采样粒度。与天气、探测方式、观察距离配合使用。格式为 CSV，多表。CC0 1.0（该 DOI 版本）。事件计数、检测记录与预测丰度分别保存。未检测与缺报按规程复核。
- **AI 用途建议与关联**  多物种出现或计数建模，结合探测条件。按站点及季节分组，避免同事件拆分。数据采集规程为 NEON.DOC.014041。

固定发行门户，按站点和月份选择；逐月 API 在本环境返回 HTTP 403。 [发布页](https://doi.org/10.48443/v6hs-mx57) · [获取入口](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026) · [规程、字段和观测单元](https://data.neonscience.org/api/v0/products/DP1.10003.001) · [版本、采集期、尺寸、格式、许可](https://api.datacite.org/dois/10.48443/v6hs-mx57) · [具体获取入口](https://data.neonscience.org/data-products/DP1.10003.001/RELEASE-2026)

**ECO-02 · NEON 植物出现及百分比盖度**

National Ecological Observatory Network · DP1.10058.001 / doi:10.48443/9g4s-hq52 · RELEASE-2026，2026-01-22 发布。野外植物群落、多尺度样方。观测单位为样方 × 测次 × 分类单元；出现与盖度分别记录。规模为2013-06-01 至 2024-12-31，1.6 GB（发行登记）。

- **A 标签**  `A.ECO.COMMUNITY.COMM-STRUCT.FIELDOBS`（A06.03.02）。群落生态学 / 植物 / 出现与盖度。归多物种群落结构，样方与观测指标影响检索。
- **E 标签**  `E.ECO.POP-COMM.COMM-PROCESS.COMM-STRUCT.FIELDOBS`（E02.02.01.02）。种群与群落过程 / 样方尺度 / 原位观测。数据刻画同一采样体系下群落组成与覆盖。
- **数据与风险条件**  1 m² 子样方记录盖度，10 m² 和 100 m² 子样方记录出现，来自 400 m² 样地。格式为 CSV，多表。CC0 1.0（该 DOI 版本）。盖度是面积比例，不能替代个体数；不可将不同尺度的出现记录简单拼接成同一量表。
- **AI 用途建议与关联**  群落组成和植被盖度建模。按样地和站点划分，保留测次，评估跨年泛化。数据采集规程为 NEON 产品页 Documentation / Plant Diversity。

固定发行门户，按站点和月份选择；逐月 API 在本环境返回 HTTP 403。 [发布页](https://doi.org/10.48443/9g4s-hq52) · [获取入口](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026) · [采样设计、尺度、版本](https://data.neonscience.org/api/v0/products/DP1.10058.001) · [版本、采集期、尺寸、格式、许可](https://api.datacite.org/dois/10.48443/9g4s-hq52) · [具体获取入口](https://data.neonscience.org/data-products/DP1.10058.001/RELEASE-2026)

### 证据和提交范围

工作簿的「字段与原证」逐条保存取证时间、定位和快照哈希。当前核验到发布元数据、下载目录或清单；样例库保存的是标注题录。LIDC-IDRI 的病例与受试者两个分母、PTB-XL 的两种采样率、NEON 的出现与盖度分别保留，不作无证合并。NCBI 未取得可适用到指定发行的许可时保留待核。NEON 样例的固定发行门户和 DOI 已核，逐月 API 在本环境返回 403，实际下载按门户提供的访问方式进行。G2 仍处于开放状态，本稿检索号仅用于本稿和示范表。

[双轨研究基线](https://github.com/TenetJustin/LifeScience-AI4S/tree/ef0f63fa2d046f60b2ca6a9cf561fc1a843e4603/02_taxonomy/phase_03) · [试行字典与数据集工作簿](生命科学双轨标签与数据集.xlsx)
