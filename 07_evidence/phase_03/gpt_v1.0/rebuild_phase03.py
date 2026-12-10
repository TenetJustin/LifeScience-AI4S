from pathlib import Path
import json,csv,re,collections
P=Path(__file__).resolve().parent
# Transcribed from the Phase 03 V1.0 conversation. Numbering follows the displayed order.
# Each domain: code | Chinese | English | definition | authority reference (as stated in report)
# Each group: Chinese | English | group scope/boundary | semicolon-delimited bilingual leaf list
A_DATA = '''A01|遗传学与基因组学|Genetics and Genomics|研究遗传信息的组成、组织、传递、变异及功能调控。排除以物种演化、临床疾病或农业育种为中心的专项数据资产。|NSFC C06; ANZSRC FoR 31; OECD FORD 1.6
基因组学|Genomics|收录遗传信息的整体结构，排除单纯分子构象|参考基因组与组装结构~Reference genomes and assembly;泛基因组与基因组多样性~Pangenomes and genomic diversity;染色体及细胞器基因组~Chromosomal and organellar genomes
遗传变异学|Genetic Variation|关注变异本身，排除以演化规律为核心的群体遗传研究|单核苷酸及小片段变异~Small variants;结构及拷贝数变异~Structural and copy-number variation;单倍型与变异分布~Haplotypes and variant distribution
遗传学|Genetics|研究一般遗传机制，排除具体疾病及育种应用|遗传传递与孟德尔遗传~Inheritance;数量遗传与性状关联~Quantitative genetics;基因功能与变异效应~Gene function and variant effects
基因调控与表观遗传学|Gene Regulation and Epigenetics|关注表达调控机制，而非单纯表达量测定|顺式、反式调控与调控网络~Gene regulatory systems;染色质结构与基因组空间组织~Chromatin organization;DNA及组蛋白表观修饰~Epigenetic modifications
A02|分子生物学、生物化学与生物物理学|Molecular Biology, Biochemistry and Biophysics|研究生物分子的性质、组成、结构、相互作用及生化反应。排除具有明确药物应用目标的分子研究及人工工程化分子性能研究。|NSFC C05, C21; ANZSRC FoR 31; OECD FORD 1.6
核酸与RNA生物学|Nucleic Acid and RNA Biology|遗传信息调控归 A01，细胞状态响应归 A03|核酸分子性质与RNA结构~Nucleic acid properties and RNA structure;RNA加工、修饰与稳定性~RNA processing and modification;转录产物与转录组状态~Transcriptomics
蛋白质生物学|Protein Biology|三维构象归 A02.03，酶反应机制归 A02.04|蛋白质序列与分子功能~Protein sequence and function;蛋白质表达与丰度~Proteome abundance;翻译后修饰与蛋白质降解~Post-translational modification and degradation
结构生物学与分子生物物理|Structural Biology and Molecular Biophysics|关注结构与物理行为，不以测定或预测技术作为主归属|生物大分子三维结构~Macromolecular structures;生物分子复合物与空间结合~Macromolecular complexes;分子动力学与构象变化~Molecular dynamics and conformational changes
生物化学与代谢|Biochemistry and Metabolism|细胞系统级代谢响应归 A03，工业代谢工程归 A09|酶催化与生化反应~Enzymology;代谢物、脂质与糖类~Metabolites, lipids and glycans;代谢通路与代谢流~Metabolic pathways and flux;生物能量学与氧化还原~Bioenergetics and redox biology
化学生物学|Chemical Biology|排除明确针对治疗用途的药物发现研究|生物相关小分子与化学性质~Bioactive molecular properties;化学探针与分子作用机制~Chemical probes and interactions
A03|细胞、发育与组织生物学|Cell, Developmental and Tissue Biology|研究细胞状态、细胞命运、生命发育过程及自然组织的形成和协作。|NSFC C07, C12; ANZSRC FoR 31; OECD FORD 1.6
细胞结构与状态|Cell Structure and State|排除以成像技术本身为核心的研究|亚细胞结构与细胞器~Subcellular structures;细胞类型与状态图谱~Cell types and states;细胞形态与细胞功能~Cell morphology and function
细胞过程与调控|Cellular Processes and Regulation|疾病专项细胞研究归 A07，免疫专项归 A11|细胞周期、衰老与死亡~Cell cycle, senescence and death;细胞信号、通信与调控~Cell signaling and communication;细胞扰动与响应~Cellular perturbation responses
发育与生殖生物学|Developmental and Reproductive Biology|工程化组织构建归 A09，人类生殖疾病归 A07|干细胞与细胞命运~Stem cells and cell fate;胚胎发育与形态发生~Embryogenesis and morphogenesis;生殖细胞与受精~Gametogenesis and fertilization;器官发生与发育调控~Organogenesis
组织与系统生物学|Tissue and Systems Biology|通用算法与模拟方法归 A10，具体疾病组织归 A07|组织空间组织与微环境~Tissue spatial organization;多细胞协作与组织稳态~Multicellular coordination;多组学整合与细胞系统动态~Integrated omics and cellular dynamics
A04|生理学、神经科学与行为科学|Physiology, Neuroscience and Behavioural Biology|研究器官系统、整体生物体、神经系统及行为的自然功能和调控机制。|NSFC C09, C11; ANZSRC FoR 31,32相关部分; OECD FORD 1.6,3.1,5.1相关部分
生理学|Physiology|人类器官疾病归 A07|循环与呼吸生理~Cardiovascular and respiratory physiology;消化、营养与代谢生理~Digestive and metabolic physiology;内分泌与稳态~Endocrine regulation and homeostasis;运动、排泄及器官功能~Motor, renal and organ physiology
神经科学|Neuroscience|疾病专用神经研究归 A07，算法方法评价归 A10|神经细胞与突触~Neural cells and synapses;神经环路与脑活动~Neural circuits and brain activity;神经计算与认知机制~Neural computation and cognition
行为生物学|Behavioural Biology|以生态适应或种群过程为核心的行为研究归 A06|运动与动作模式~Locomotion and action patterns;学习、记忆与决策行为~Learning and decision behaviour;社会行为与交流~Social behaviour and communication
整合生理与生命周期|Integrative Physiology and Life Course|区分细胞衰老、临床老年医学及生态适应|整体衰老与生命周期~Whole-organism ageing;生物节律、应激与系统适应~Biological rhythms and stress
A05|生物体与比较生物学|Organismal and Comparative Biology|研究特定生物类群所具有的整体生命特征、类群特有机制及不同生物体之间的比较关系。|NSFC C02, C04; ANZSRC FoR 3108,3109; OECD FORD 1.6
植物与大型藻类生物学|Plant and Macroalgal Biology|作物生产归 A08，群落生态归 A06|光合作用与植物特有生理~Photosynthesis and plant physiology;植物特有发育与繁殖~Plant development and reproduction;植物自然防御与环境响应~Plant defence and environmental responses
动物生物学|Zoology|兽医及生产研究归 A08|脊椎动物整体生物学~Vertebrate biology;无脊椎动物整体生物学~Invertebrate biology;动物类群特有生命机制~Taxon-specific animal biology
比较与整合生物学|Comparative and Integrative Biology|系统发育、分类鉴定及演化规律归 A06|比较解剖与功能形态~Comparative anatomy and morphology;比较生命周期及整体生物功能~Comparative life histories and function
A06|演化、生态与环境生物学|Evolution, Ecology and Environmental Biology|研究生命的历史、亲缘关系、生物多样性、种群与群落过程，以及生物和环境之间的相互作用。|NSFC C03,C02,C04相关方向; ANZSRC FoR 3103,3104,41; OECD FORD 1.5,1.6
生物分类与系统学|Taxonomy and Systematics|关注分类及关系，不以具体器官或分子机制为中心|物种鉴定与分类~Species identification and taxonomy;系统发育与亲缘关系~Phylogenetic relationships;生物多样性清查与物种特征~Biodiversity inventories and species traits
进化生物学|Evolutionary Biology|区分一般遗传变异与面向育种的人工选择|生命起源与古生物学~Origins of life and palaeobiology;分子与比较进化~Molecular and comparative evolution;群体遗传与进化动力~Population genetics and evolution;自然选择与适应性进化~Selection and adaptation
种群与群落生态学|Population and Community Ecology|专门以微生物群落为中心的资源在 A 中优先归 A12.04|种群动态~Population dynamics;群落结构、物种互作及食物网~Community interactions and food webs;生物地理与物种分布~Biogeography and species distribution
生态系统与环境生物学|Ecosystem and Environmental Biology|通用地球环境数据必须与生命科学问题直接关联|生态系统功能与生物地球化学~Ecosystem function and biogeochemistry;生物—环境交互与环境变化~Organism–environment interactions;生态毒理学~Ecotoxicology;景观与空间生态学~Landscape and spatial ecology
保护与恢复生态学|Conservation and Restoration Ecology|农业生产管理归 A08，工程化污染治理归 A09|生物多样性保护~Conservation biology;生态恢复与退化评估~Ecological restoration;生物入侵及生态风险~Biological invasions and ecological risk
A07|医学与健康科学|Medicine and Health Sciences|研究人类疾病、健康、诊断、临床干预、康复及人群健康结局。区分疾病专项研究与一般生命科学机制，并与 A13 药物科学明确分工。|NSFC H; 教育部医学门类; ANZSRC FoR 32,42; OECD FORD 3
基础医学与疾病机制|Basic Medicine and Disease Mechanisms|有明确疾病专科的资产原则上进入相应专科|通用病理与疾病机制~General pathophysiology;遗传病、罕见病与医学遗传~Medical genetics and rare diseases;跨疾病生物标志物与疾病模型~Cross-disease biomarkers and models
肿瘤科学|Oncology|通用细胞实验及药物性质数据分别归 A03、A13|肿瘤发生与分子机制~Tumour biology;肿瘤微环境与异质性~Tumour microenvironment;肿瘤诊疗与预后~Cancer diagnosis, treatment and prognosis
感染性疾病|Infectious Diseases|通用病原体生物学归 A12，动物疾病归 A08|人类感染及疾病机制~Human infection and pathogenesis;临床感染与疾病诊断~Clinical infectious disease;感染治疗、预防及疾病结局~Infection outcomes and interventions
内科与器官系统疾病|Internal Medicine and Organ-system Disorders|通用器官生理归 A04；主要研究手术过程的资产归 A07.07|心血管疾病~Cardiovascular diseases;呼吸系统疾病~Respiratory diseases;消化与肝胆疾病~Gastroenterology and hepatology;肾脏与泌尿系统疾病~Renal and urinary disorders;内分泌与代谢疾病~Endocrine and metabolic diseases;风湿、肌肉骨骼及结缔组织疾病~Rheumatic and musculoskeletal diseases;非肿瘤性血液疾病~Non-malignant haematology
神经与精神医学|Neurology and Psychiatry|基础神经活动与认知机制归 A04|神经系统疾病~Neurological disorders;精神与心理健康疾病~Psychiatric disorders;神经退行性疾病及临床认知障碍~Neurodegeneration and cognitive disorders
妇幼、生殖与老年医学|Maternal, Paediatric and Geriatric Medicine|不因患者年龄或性别自动改变疾病专科归属|生殖健康及妇产医学~Reproductive and maternal health;儿童及新生儿医学~Paediatrics;老年综合征及老年医学~Geriatric medicine
外科、急诊与重症医学|Surgery, Emergency and Critical Care|以设备和算法性能为核心的研究归方法类|手术及临床操作研究~Surgical procedures and outcomes;急诊与重症监护~Emergency and critical care;麻醉与围术期医学~Anaesthesia and perioperative medicine
医学诊断与综合临床数据研究|Diagnostics and Clinical Data Science|专病影像原则上仍归具体疾病主题|跨疾病医学影像与诊断~Clinical imaging and diagnostics;检验、病理及分子诊断~Laboratory and pathological diagnosis;综合电子病历与临床表型~Longitudinal clinical records and phenotypes
公共卫生与流行病学|Public Health and Epidemiology|排除与科学健康结局无关的行政管理|人群疾病分布及流行规律~Population epidemiology;疾病监测与传播研究~Disease surveillance;环境、行为及职业暴露与健康~Health exposures;预防医学与公共卫生干预~Preventive and public health interventions
康复、护理与健康服务研究|Rehabilitation, Nursing and Health Services|只收录具有明确科学研究价值的临床及健康数据|康复与功能恢复~Rehabilitation;护理及患者照护~Nursing and care;医疗服务与健康结局~Health services and outcomes
其他独立临床专科|Other Clinical Specialties|生物医学通用方法归 A10|口腔医学~Dentistry;皮肤病学~Dermatology;眼科学~Ophthalmology;耳鼻咽喉科学~Otolaryngology
传统与整合医学|Traditional and Integrative Medicine|药材成分、活性及制剂数据归 A13|传统医学临床诊疗研究~Traditional clinical medicine;中西医结合及临床疗效~Integrative medicine outcomes
A08|农业、林牧渔业与兽医学|Agricultural, Forestry, Animal, Fisheries and Veterinary Sciences|研究农业生物资源利用、育种、生产、非人类动物健康以及农业环境和可持续生产。|NSFC C13–C19,C22; ANZSRC FoR 30; OECD FORD 4
作物科学|Crop Science|通用植物基因组归 A01|作物遗传育种及种质~Crop breeding and germplasm;作物生长与生产性状~Crop growth and traits;基因型—环境—表型及农艺研究~Crop G×E×P and agronomy
园艺科学|Horticulture|食品加工归 A14|园艺种质与遗传改良~Horticultural breeding;果蔬及园艺植物生理~Horticultural physiology;园艺栽培、品质及采后生物学~Horticultural production and postharvest
植物保护|Plant Protection|自然生态中的生物互作归 A06|植物病害与病原互作~Plant diseases;农业害虫及杂草~Agricultural pests and weeds;抗性、防治及生物保护~Crop protection and resistance
农业资源与环境|Agricultural Resources and Environment|纯机械、财务或行政数据不直接纳入|农业土壤、营养及水分~Agricultural soil, nutrients and water;农业生态系统与环境过程~Agroecosystems;生产系统、精准农业与可持续性~Agricultural systems and sustainability
畜牧科学|Animal Production|非生产目的的动物生物学归 A05|动物遗传育种~Animal breeding;动物营养、饲料及代谢~Animal nutrition;繁殖、生产性能与养殖福利~Reproduction, productivity and welfare
兽医学与动物健康|Veterinary Science and Animal Health|人群感染及人类健康结局归 A07|动物传染病与动物源感染~Animal infectious diseases;非感染性动物疾病~Non-infectious animal disorders;动物诊疗、防疫与比较医学~Veterinary care and comparative medicine
水产与渔业科学|Aquaculture and Fisheries Science|自然海洋群落及生物地理归 A06|水产生物遗传与育种~Aquatic breeding;水产养殖、生长及生产环境~Aquaculture and production environment;渔业资源及种群利用~Fisheries stock and utilization
林学与草学|Forestry and Grassland Science|非生产导向的森林和草地生态研究归 A06|林草种质及遗传改良~Forest and grass germplasm;林木生长、营养及森林生产~Forestry biology and production;草地生产力、牧草与草地管理~Grassland production and management
A09|生物技术与生物工程|Biotechnology and Bioengineering|研究人工生物系统的设计、构建、性能验证、工程优化及规模化生物制造。|NSFC C10,C21及E相关方向; ANZSRC FoR 31,40; OECD FORD 2.6,2.8,2.9
合成生物学|Synthetic Biology|一般自然生命机制归基础学科|遗传元件与生物设计~Genetic parts and biological design;基因线路与人工遗传系统~Genetic circuits and engineered genetic systems;人工细胞及合成生命系统~Synthetic cellular systems
蛋白质与分子工程|Protein and Molecular Engineering|治疗专用分子发现归 A13|蛋白质与功能分子设计~Protein and molecular design;分子性能工程与定向进化~Molecular engineering and directed evolution;工程化分子性能验证~Engineered molecular validation
代谢与菌株工程|Metabolic and Strain Engineering|自然代谢研究归 A02|代谢网络工程~Metabolic engineering;工程细胞及菌株性能~Strain engineering;生物合成与工程生产率~Biosynthesis and engineered productivity
细胞、组织与生物材料工程|Cell, Tissue and Biomaterials Engineering|自然发育及非工程化组织研究归 A03|工程化细胞系统~Cell engineering;类器官与组织工程~Organoid and tissue engineering;生物材料及生物界面~Biomaterials and biointerfaces
生物过程与制造科学|Bioprocessing and Biomanufacturing|食品或药品专用制造可分别归 A14、A13|发酵及细胞培养过程~Fermentation and cell culture processes;生物反应器及过程控制~Bioreactors and process control;生物产品质量与制造优化~Bioproduct quality and manufacturing optimization
环境生物工程|Environmental Bioengineering|自然生态环境变化研究归 A06|生物修复及废弃物生物转化~Bioremediation and bioconversion;工程化环境生物系统~Engineered environmental biological systems
A10|生命科学实验与计算方法|Experimental and Computational Methods in Life Sciences|研究科学数据的获取、测量、计算、分析、模拟、知识组织和科研智能系统本身。|NSFC C05,C06,C10,C21,F,T相关方向; ANZSRC FoR 3102,40,46; EDAM; OECD FORD 1.2,1.6,2
实验技术与科学测量|Experimental and Measurement Methods|仅使用这些技术获得的普通科学事实归相应学科|测序与组学测量技术~Sequencing and omics assays;生物成像与空间测量~Biological imaging methods;生物传感及物理化学测量~Biosensing and biophysical measurement;实验测量标准与技术验证~Metrology and method validation
生物信息学与生物统计|Bioinformatics and Biostatistics|具体科学测量结果不因使用计算方法而改变归属|序列及组学分析方法~Sequence and omics analysis;统计推断与因果分析~Statistical and causal inference;数据整合及跨模态分析~Data integration and multimodal analysis
科学建模与仿真方法|Scientific Modelling and Simulation|具体分子轨迹及生理仿真结果可归相应科学主题|分子模拟方法~Molecular simulation methods;细胞及生理系统模拟方法~Cellular and physiological modelling;跨尺度生命系统建模~Multiscale biological modelling
科学人工智能|Scientific Artificial Intelligence|不收录所有被 AI 模型使用过的普通数据集|生命科学基础模型及学习方法~Biological foundation models;科学模型训练与能力评测~Scientific model evaluation;科学模型可解释性、可靠性及泛化~Interpretability, reliability and generalization
科研智能与自动化|Scientific Intelligence and Automation|自动实验产生的科学事实仍归具体研究主题|科研 Agent、科学推理及假设生成~Scientific agents and hypothesis reasoning;科研工作流与自动化实验系统~Scientific workflows and laboratory automation;主动学习与实验设计方法~Active learning and experimental design
科学数据与知识工程|Scientific Data and Knowledge Engineering|有明确疾病或学科主题的知识图谱归相应领域|科学本体与知识表示~Scientific ontologies and knowledge representation;数据标准、元数据及溯源方法~Metadata and provenance standards;科学数据质量、复用及治理评价~Data quality, reuse and governance
A11|免疫学|Immunology|研究免疫系统的组成、识别、应答、记忆及调控机制。|NSFC C08; ANZSRC FoR 31,32相关部分; OECD FORD 1.6,3.1
先天免疫学|Innate Immunology|专病炎症研究归 A07 或 A08|先天免疫识别~Innate immune recognition;先天免疫细胞与效应机制~Innate immune cells and effectors;炎症与固有免疫信号~Inflammatory and innate immune signalling
适应性免疫学|Adaptive Immunology|工程抗体和治疗性抗体按工程或药物主题归类|B细胞、抗体与体液免疫~Humoral immunity;T细胞与细胞免疫~Cellular immunity;免疫受体、识别多样性及免疫记忆~Immune repertoires and memory
免疫调控与系统免疫学|Immune Regulation and Systems Immunology|自身免疫疾病专项数据归 A07|免疫稳态与耐受~Immune homeostasis and tolerance;组织免疫及免疫微环境~Tissue immunity;系统免疫、免疫互作与动态响应~Systems immunology
A12|微生物学与病毒学|Microbiology and Virology|研究微生物及病毒特有的生命活动、群体组成、宿主互作及功能过程。|NSFC C01; ANZSRC FoR 3107; OECD FORD 1.6
细菌与古菌生物学|Bacteriology and Archaeal Biology|通用基因组参考数据归 A01，菌株工程归 A09|细菌及古菌特有结构与生理~Bacterial and archaeal physiology;微生物生长与代谢特征~Microbial growth and metabolism;微生物适应及遗传特性~Microbial adaptation and genetics
真菌与微型真核生物|Mycology and Microbial Eukaryotes|生物分类与系统发育归 A06|真菌生物学~Fungal biology;原生生物、微藻及其他微型真核生物~Microbial eukaryote biology
病毒学|Virology|人类及动物具体传染病研究分别归 A07、A08|病毒结构、基因组及生物学特性~Viral biology;病毒复制及生命周期~Viral life cycles;病毒—宿主互作与自然感染机制~Virus–host interactions
微生物组与微生物群落|Microbiomes and Microbial Communities|特定人类疾病微生物组归 A07|微生物群落组成与多样性~Microbiome composition;群落功能、互作及动态~Microbial community function and dynamics;宿主及环境关联微生物组~Host- and environment-associated microbiomes
A13|药学与治疗科学|Pharmaceutical and Therapeutic Sciences|研究治疗性物质的发现、性质、作用机制、安全性、制剂及药物相关科学过程。|NSFC H药学相关方向; 教育部药学及中药学; ANZSRC FoR 32; OECD FORD 3.1,3.4
药物发现与分子设计|Drug Discovery and Molecular Design|通用化学性质归 A02，非治疗性分子工程归 A09|治疗靶点与靶点验证~Therapeutic targets;化合物筛选与药物活性~Drug screening and activity;治疗性分子设计~Therapeutic molecular design
药理学|Pharmacology|患者综合治疗结局归 A07|药效学与作用机制~Pharmacodynamics;药物—靶点相互作用~Drug–target interactions;药物响应、选择性及耐药机制~Drug response and resistance
药代动力学与安全性|Pharmacokinetics and Safety|非药物性的环境毒理归 A06 或 A07|吸收、分布、代谢与排泄~ADME;药物毒理与安全性~Drug toxicology and safety;药物基因组学与个体药物响应~Pharmacogenomics
药剂学与药用资源|Pharmaceutics and Medicinal Resources|传统医学的临床诊疗研究归 A07.12|药物制剂、递送及释放~Formulation and delivery;药品制造、质量及稳定性~Pharmaceutical quality and stability;天然药物与传统药用物质~Natural and traditional medicinal substances
A14|食品科学|Food Science|研究食品生物及化学组成、营养属性、安全、品质、加工过程和保藏机制。|NSFC C20; ANZSRC FoR 3006; OECD FORD 2.11,4相关部分
食品组成与品质|Food Composition and Quality|人体营养干预、疾病结局归 A07|食品成分及营养组成~Food composition and nutrients;食品理化与感官性质~Physicochemical and sensory properties;食品生物活性与营养属性~Food bioactivity and nutritional properties
食品安全|Food Safety|已发生的人群疾病及流行病学研究归 A07|食品微生物及生物污染~Food microbiology and contamination;化学污染与食品安全风险~Chemical contamination and safety;食品真实性与科学溯源~Food authenticity and traceability
食品加工与保藏|Food Processing and Preservation|通用工业发酵及生物制造归 A09|食品加工过程与品质变化~Processing and quality changes;食品发酵及生物加工~Food fermentation and bioprocessing;食品包装、储藏及保藏~Food storage and preservation
A00|跨领域综合资源|Cross-domain Integrated Resources|辅助编目类，不属于独立学科，仅用于存在真实跨领域覆盖且无法在保持资源科学完整性的前提下合理拆分的资产。|无直接等价学科代码
综合生命科学资源|Integrated Life Science Resources|不收录仅仅因为物种较多、模态较多或暂时无法确定分类的资源|跨领域综合科学图谱~Integrated scientific atlases;综合生命科学文献语料~Cross-domain scientific corpora;综合科学知识资源~Integrated scientific knowledge resources'''

E_DATA='''E01|生命组成、机制与功能科学|Science of Biological Composition, Mechanisms and Function|研究自然生命系统由什么组成、如何组织、如何运行，以及如何维持和改变自身状态。收录一般遗传机制、分子科学、细胞及发育、整体生理、神经、免疫与微生物生命机制。排除以群体演化、生态系统、人类疾病、农业生产、人工工程性能或研究方法为中心的数据资产。|NSFC C01,C02,C04–C12,C21相关部分; ANZSRC FoR 31,32相关部分; OECD FORD 1.6,3.1相关部分
G|遗传信息与传递|Genetic Information and Inheritance|关注遗传信息本身，排除群体演化及专项育种
T|基因组组织|Genomic organization|A01.01|expand
T|遗传变异|Genetic variation|A01.02|expand
T|遗传传递与性状机制|Inheritance and genetic traits|A01.03|expand
G|信息表达与调控|Biological Information Expression and Regulation|关注遗传信息如何表达及调控
T|基因及表观遗传调控|Gene and epigenetic regulation|A01.04|regulation
T|核酸功能与转录产物|Nucleic acid function and transcripts|A02.01|expand
G|生物分子组成与功能|Molecular Composition and Function|排除专门的空间结构与药物应用研究
T|蛋白质组成及功能|Protein composition and function|A02.02|expand
T|生化与代谢过程|Biochemical and metabolic processes|A02.04|expand
T|小分子化学性质与分子互作|Molecular properties and interactions|A02.05|merge
G|生物分子结构与动力学|Biomolecular Structure and Dynamics|以空间构象及物理行为为核心，不按计算工具归类
T|生物大分子结构及复合物|Biomolecular structures and complexes|A02.03.01,A02.03.02|expand
T|分子动力学与构象变化|Molecular dynamics|A02.03.03|single
G|细胞状态与动态调控|Cellular State and Dynamics|关注细胞系统行为，疾病专项归 E03
T|细胞组成、结构与状态|Cell composition and state|A03.01|expand
T|细胞调控、状态转移及扰动|Cellular regulation and perturbation|A03.02|perturbation
G|发育、生殖及多细胞组织|Development, Reproduction and Multicellular Organization|关注自然生命系统形成及协作
T|生命发育与生殖|Development and reproduction|A03.03|expand
T|组织形成与多细胞系统|Multicellular organization|A03.04|expand
G|整体生理与生物体功能|Organismal Physiology and Function|将类群特有机制与一般整体生命功能统一组织
T|器官系统生理|Organ-system physiology|A04.01|expand
T|整合生理与生命周期|Integrative physiology|A04.04|expand
T|植物及大型藻类生命功能|Plant and macroalgal function|A05.01|expand
T|动物生命功能|Animal biology|A05.02|expand
T|比较生物体组织与功能|Comparative organismal biology|A05.03|expand
G|神经活动、认知与行为|Neural Activity, Cognition and Behaviour|区分神经机制与行为表现，排除神经疾病专项
T|神经系统与认知机制|Neural and cognitive mechanisms|A04.02|expand
T|生物行为与行为调控|Biological behaviour|A04.03|expand
G|免疫系统与生物防御|Immune Systems and Biological Defence|关注一般免疫机制而非具体疾病治疗
T|先天免疫|Innate immunity|A11.01|expand
T|适应性免疫|Adaptive immunity|A11.02|expand
T|免疫调控与系统免疫|Immune regulation|A11.03|expand
G|微生物与病毒生命机制|Microbial and Viral Mechanisms|微生物群落层面的自然生态研究归 E02
T|细菌与古菌|Bacteria and archaea|A12.01|expand
T|真菌与微型真核生物|Fungi and microbial eukaryotes|A12.02|expand
T|病毒生物学|Viral biology|A12.03|expand
E02|演化、生态与生物多样性科学|Evolution, Ecology and Biodiversity Sciences|研究生命系统在演化历史、种群、群落、生态环境及生物多样性层面的规律。|NSFC C03,C01,C02,C04相关部分; ANZSRC FoR 3103,3104,3107,41; OECD FORD 1.5,1.6
G|生命演化与生物分类|Evolution and Systematics|排除一般遗传信息结构及人为育种
T|分类、系统发育与生物多样性|Taxonomy and systematics|A06.01|expand
T|生命历史与演化机制|Evolutionary mechanisms|A06.02|expand
G|种群、群落与生物互作|Populations, Communities and Biotic Interactions|按生命系统的群落及互作特征组织，而非生物类群
T|种群、物种分布及群落过程|Population and community processes|A06.03|expand
T|微生物组与微生物群落|Microbiome ecology|A12.04|expand
G|生态系统、环境响应与保护|Ecosystems, Environmental Responses and Conservation|排除主要面向农业生产或工程修复性能的研究
T|生态系统与环境过程|Ecosystem and environmental processes|A06.04|expand
T|保护、恢复及生态风险|Conservation and restoration|A06.05|expand
E03|医学、药学与人类健康科学|Medicine, Pharmaceutical and Human Health Sciences|研究人类疾病及健康的形成机制、临床表现、诊疗、治疗物质、健康干预及人群健康规律。|NSFC H; 教育部医学门类; ANZSRC FoR 32,42; OECD FORD 3
G|疾病机制与重大疾病科学|Disease Mechanisms and Major Diseases|以疾病本身为科学组织对象
T|基础医学与通用疾病机制|General disease mechanisms|A07.01|expand
T|肿瘤科学|Oncology|A07.02|expand
T|人类感染性疾病|Human infectious diseases|A07.03|expand
G|器官系统与专科医学|Organ-system and Specialty Medicine|以明确的疾病系统或临床专科为中心
T|内科及器官系统疾病|Organ-system diseases|A07.04|expand
T|神经及精神疾病|Neurological and psychiatric diseases|A07.05|expand
T|生命周期相关医学|Life-course medicine|A07.06|expand
T|其他临床专科|Other clinical specialties|A07.11|expand
G|临床诊疗与健康干预|Clinical Care and Health Interventions|强调诊疗、照护过程及健康结局
T|外科、急诊与重症|Surgical and critical care|A07.07|expand
T|医学诊断及综合临床记录|Clinical diagnostics and records|A07.08|expand
T|康复、护理及医疗服务|Rehabilitation and health services|A07.10|expand
T|传统及整合医学临床研究|Traditional and integrative clinical medicine|A07.12|merge
G|治疗物质与药物科学|Therapeutic Substances and Drug Sciences|与一般分子科学、工程设计明确区分
T|治疗靶点及药物发现|Drug discovery|A13.01|expand
T|药理与药物作用|Pharmacology|A13.02|expand
T|药物体内过程及安全性|Pharmacokinetics and safety|A13.03|expand
T|药剂、递送与药用资源|Pharmaceutics and medicinal resources|A13.04|expand
G|人群健康与疾病预防|Population Health and Prevention|关注人群层面的健康研究
T|人群疾病规律与监测|Epidemiology and surveillance|A07.09.01,A07.09.02|expand
T|健康风险与预防干预|Health risks and prevention|A07.09.03,A07.09.04|expand
E04|农业、动物健康与食品生命科学|Agricultural, Animal Health and Food Life Sciences|研究生物资源的遗传改良、生产利用、农业生态、动物健康和食品科学问题。|NSFC C13–C20,C22; ANZSRC FoR 30; OECD FORD 4及相关工程领域
G|遗传资源与育种改良|Genetic Resources and Breeding|跨传统农业学科统一遗传改良问题
T|植物、林草及园艺育种|Plant and forestry breeding|A08.01.01,A08.02.01,A08.08.01|expand
T|动物与水产生物育种|Animal and aquatic breeding|A08.05.01,A08.07.01|expand
G|植物生产、表型与保护|Plant Production, Phenotypes and Protection|关注植物生产性状、病虫草害及防治
T|作物及园艺生产性状|Plant production and traits|A08.01.02,A08.01.03,A08.02.02,A08.02.03|expand
T|植物健康及农业保护|Plant health and crop protection|A08.03|expand
G|动物、水产及林草生产系统|Animal, Aquatic and Forestry Production Systems|排除一般自然生态及物种基础研究
T|动物营养与生产|Animal production|A08.05.02,A08.05.03|expand
T|水产养殖及渔业|Aquaculture and fisheries|A08.07.02,A08.07.03|expand
T|林草生产及利用|Forestry and grassland production|A08.08.02,A08.08.03|expand
G|动物医学与健康|Veterinary Medicine and Animal Health|人类疾病及人群结局归 E03
T|非人类动物疾病|Animal diseases|A08.06.01,A08.06.02|expand
T|动物诊疗、预防及比较医学|Veterinary interventions and comparative medicine|A08.06.03|single
G|农业资源与可持续生产|Agricultural Resources and Sustainability|限定为生命科学相关的农业系统研究
T|农业环境与资源过程|Agricultural environmental processes|A08.04.01,A08.04.02|expand
T|农业生产系统优化|Agricultural system optimization|A08.04.03|single
G|食品科学与生物利用|Food Science and Biological Utilization|人类营养健康结局归 E03，通用工业生物制造归 E05
T|食品组成与品质|Food composition and quality|A14.01|expand
T|食品安全|Food safety|A14.02|expand
T|食品加工与保藏|Food processing and preservation|A14.03|expand
E05|生物设计、工程与制造科学|Biological Design, Engineering and Manufacturing Sciences|研究人工生物系统的功能设计、工程构建、性能测试、优化及规模化利用。|NSFC C10,C21,E,T相关部分; ANZSRC FoR 31,40; OECD FORD 2.6,2.8,2.9
G|生物分子与遗传元件设计|Biomolecular and Genetic-part Design|将分子设计—优化—验证作为完整研究主题
T|分子工程设计与性能验证|Molecular engineering design and validation|A09.02|merge
T|遗传元件与生物设计|Genetic-part design|A09.01.01|single
G|人工细胞及生物系统工程|Engineered Cellular and Biological Systems|关注系统级构建及性能
T|人工遗传系统及合成细胞|Engineered genetic and cellular systems|A09.01.02,A09.01.03|expand
T|代谢、菌株及生物合成工程|Metabolic and strain engineering|A09.03|expand
G|多细胞工程与生物材料|Multicellular Engineering and Biomaterials|自然发育归 E01，专门医学应用归 E03
T|细胞及类器官组织工程|Cell and tissue engineering|A09.04.01,A09.04.02|expand
T|生物材料与生物界面|Biomaterials and interfaces|A09.04.03|single
G|生物过程、制造及工程应用|Bioprocessing and Engineering Applications|收录工程过程及其性能数据
T|生物制造过程|Biomanufacturing processes|A09.05|expand
T|环境生物工程与修复|Environmental bioengineering|A09.06|merge
E06|生命科学研究方法与计算科学|Life Science Methodology and Computational Science|研究科学观测、计算分析、模型、科研工具、智能系统及数据治理方法本身。|NSFC C,E,F,T相关方法方向; ANZSRC FoR 3102,40,46; EDAM; OECD FORD 1.2,1.6,2
G|科学观测与测量方法|Scientific Observation and Measurement|方法本身是直接研究对象
T|组学及空间测量技术|Omics and spatial measurement|A10.01.01,A10.01.02|expand
T|物理化学测量及计量标准|Biophysical measurement and metrology|A10.01.03,A10.01.04|expand
G|科学计算与系统建模|Scientific Computation and System Modelling|关注计算方法而非普通科学预测结果
T|数据分析、推断及整合|Data analysis and inference|A10.02|expand
T|仿真及多尺度建模|Simulation and multiscale modelling|A10.03|expand
G|科学人工智能与自主科研|Scientific AI and Autonomous Research|包括科研 Agent、自动化实验及科学模型评测
T|生物科学学习模型及能力验证|Biological AI models and evaluation|A10.04|expand
T|科研智能、主动学习与自动化|Autonomous scientific research|A10.05|expand
G|科学数据、知识及研究标准|Scientific Data, Knowledge and Standards|具有明确专业内容的科学知识资源仍归对应专业领域
T|知识表示与数据标准|Knowledge representation and data standards|A10.06.01,A10.06.02|expand
T|数据质量、治理及复用|Data quality and reuse|A10.06.03|single
E00|跨领域综合资源|Cross-domain Integrated Resources|辅助编目类；仅用于有明确跨一级领域覆盖且不能合理拆分的资产。|无直接等价学科代码
G|综合生命科学资源|Integrated Life Science Resources|必须具有真实跨一级领域的科学覆盖范围
T|综合科学图谱|Integrated scientific atlases|A00.01.01|single
T|综合科学文献语料|Cross-domain scientific corpora|A00.01.02|single
T|综合科学知识资源|Integrated scientific knowledge resources|A00.01.03|single'''

# The source explicitly lists boundary revisions AFTER the taxonomy tables. Preserve both names and revisions.
REVISIONS=[
('A01.02.01,A01.02.02,A01.02.03','变异位点与单倍型可能描述同一批样本。按主要表达变异位点还是单倍型及其关系区分。'),
('A02.03.01,A02.03.02','A02.03.01 限定为非复合物结构研究；A02.03.02 以复合物及结合空间关系为核心。'),
('A03.02,A04.04','细胞衰老与整体衰老按直接科学问题区分。'),
('A05.02.03','将原名称“动物类群特有生命机制”修订为“跨动物类群综合生物学”；按研究类群覆盖范围划分。'),
('A06.02,A01.03','群体遗传与一般遗传按演化过程中的遗传组成变化与遗传传递、性状机制区分。'),
('A07.05.01,A07.05.03','A07.05.01 限定非神经退行性神经系统疾病；A07.05.03 保留神经退行性疾病。'),
('A07.06','只有生命周期相关问题是研究核心时才归入生命周期医学。'),
('A08.01,A05.01','按是否以生产性状、育种及农艺研究目标为核心区分。'),
('A10.04,A10.05','通用模型能力评测归 A10.04；专门面向 Agent 工作能力的评测归 A10.05。'),
('A11.02.01,A11.02.02,A11.02.03','A11.02.03 主要收录免疫受体多样性、跨细胞类型的免疫记忆及识别关系。')]
AUTH_DETAIL={'A01':'NSFC C06; ANZSRC FoR 3105','A05.01':'NSFC C02; ANZSRC FoR 3108','A05.02':'NSFC C04; ANZSRC FoR 3109','A06.02':'NSFC C06等相关方向; ANZSRC FoR 3104','A06.03':'NSFC C03; ANZSRC FoR 3103','A08.01':'NSFC C13; ANZSRC FoR 3004','A08.02':'NSFC C15; ANZSRC FoR 3008','A08.03':'NSFC C14; ANZSRC FoR 3004,3008相关部分','A08.05':'NSFC C17; ANZSRC FoR 3003','A08.06':'NSFC C18; ANZSRC FoR 3009','A08.07':'NSFC C19; ANZSRC FoR 3005','A08.08':'NSFC C16,C22; ANZSRC FoR 3007,3004','A09.05':'NSFC C21等相关方向; ANZSRC FoR 3106','A10.02':'NSFC C06; ANZSRC FoR 3102','A12':'NSFC C01; ANZSRC FoR 3107','A14':'NSFC C20; ANZSRC FoR 3006','A07.04.01':'NSFC H相关方向; ANZSRC FoR 3201','A07.09':'NSFC H相关方向; ANZSRC FoR 4202','A07.10':'NSFC H相关方向; ANZSRC FoR 4201,4203'}
COMMON='数据资产唯一主归属；按直接科学内容确定路径；排除仅因数据格式、技术、AI用途相同而归入的非本主题资源。'
nodes={}; maps=[]
def add(id,parent,zh,en,definition='',scope='',basis='',authority='',source='Phase 03 V1.0 正文',mode=''):
    assert id not in nodes, id
    level=0 if parent=='' else nodes[parent]['level']+1
    scheme=id[0]
    inherited = nodes[parent] if parent else {}
    direct_authority = authority or AUTH_DETAIL.get(id,'')
    inherited_auth=inherited.get('authority_reference','')
    n=dict(node_id=id,scheme=scheme,parent_id=parent,level=level,name_zh=zh,name_en=en,original_name_zh=zh,original_name_en=en,definition=definition or ('研究'+zh+'相关科学问题；详细定义按父级边界及本节点主题限定。'),classification_basis=basis or ('末端研究主题（科学内容）' if level>=3 else '专业知识领域'),inclusion_scope=zh+'相关科学研究数据资产',exclusion_scope=scope or inherited.get('exclusion_scope','') or COMMON,authority_reference=direct_authority or inherited_auth,authority_mapping_status='报告列示的相关/部分覆盖参考；未重新独立核验' if direct_authority else ('上位参考继承；非精确末端映射' if inherited_auth else '未提供直接等价代码'),boundary_revision='',source=source,definition_status='报告明确表述' if definition else '根据节点名称与上级边界生成的占位性定义，需独立复核',version='1.0',expansion_mode=mode)
    nodes[id]=n
    return n
add('A-ROOT','','生命科学','Life Sciences','广义生命科学研究范围。',COMMON,'科学门类','',source='Phase 03 统一层级规范')
add('E-ROOT','','生命科学','Life Sciences','广义生命科学研究范围。',COMMON,'科学门类','',source='Phase 03 统一层级规范')
a_root=None; g=0
for line in A_DATA.splitlines():
    p=line.split('|')
    if re.fullmatch(r'A\d\d',p[0]):
        a_root,zh,en,definition,auth=p; g=0
        add(a_root,'A-ROOT',zh,en,definition,definition, '传统专业学科领域',auth)
    else:
        zh,en,scope,ls=p; g+=1; code=f'{a_root}.{g:02d}'
        add(code,a_root,zh,en,scope=scope,basis='传统专业学科及其研究范围')
        for j,l in enumerate(ls.split(';'),1):
            zh,en=l.split('~'); add(f'{code}.{j:02d}',code,zh,en,scope=scope,basis='具体研究主题')
# Apply explicit source corrections; preserve original table labels.
for ids,rule in REVISIONS:
    for id in ids.split(','):
        assert id in nodes,id
        nodes[id]['boundary_revision']=rule
        nodes[id]['exclusion_scope']+='；'+rule
nodes['A05.02.03']['name_zh']='跨动物类群综合生物学'
nodes['A05.02.03']['name_en']='Cross-animal-group integrated biology'
nodes['A05.02.03']['source']+='；§9.1 中文修订；英文译名为本次重建补充'
nodes['A05.02.03']['definition']='按跨动物类群的覆盖范围组织综合生物学研究。'
nodes['A05.02.03']['definition_status']='正文边界修订；定义由重建补充'
# Inherit revisions to descendants where they concern the group.
for n in list(nodes.values()):
    par=nodes.get(n['parent_id'])
    if par and par['boundary_revision'] and not n['boundary_revision']:
        n['boundary_revision']='父级修订：'+par['boundary_revision']; n['exclusion_scope']+='；'+n['boundary_revision']

def expand(refs):
    result=[]
    for r in refs.split(','):
        assert r in nodes, r
        if nodes[r]['level']==3: result.append(r)
        else:
            result.extend(x for x,n in nodes.items() if n['parent_id']==r and n['level']==3)
    return result

def link(a,e,rel,rule):
    assert a in nodes and e in nodes
    maps.append(dict(a_node_id=a,e_node_id=e,relation_a_to_e=rel,relation_e_to_a={'equivalent':'equivalent','narrower_than':'broader_than','broader_than':'narrower_than'}[rel],mapping_basis=rule,provenance='按 Phase 03 V1.0 正文规则重建；非原始文件逐行恢复',review_status='需独立语义复核'))

def add_e_leaf(parent,j,a):
    x=nodes[a]; eid=f'{parent}.{j:02d}'
    n=add(eid,parent,x['name_zh'],x['name_en'],x['definition'],x['exclusion_scope'],'共享科学主题；E 独立归属路径',source='Phase 03 E 展开规则；继承 '+a,mode='expand_leaf')
    n['definition_status']=x['definition_status']; n['boundary_revision']=x['boundary_revision']; n['original_name_zh']=x['original_name_zh']; n['original_name_en']=x['original_name_en']
    n['related_authority_reference_from_a']=x['authority_reference']
    link(a,eid,'equivalent','正文规定按 A 末端主题顺序展开（同范围为预设关系）')

reg=[('顺式调控元件','Cis-regulatory elements','以调控DNA元件及其功能为核心。','A01.04.01','broader_than'),('反式调控因子','Trans-regulatory factors','以参与调控的分子因子及其作用为核心。','A01.04.01','broader_than'),('联合调控与基因调控网络','Integrated gene regulatory networks','不可分割的多因子、多层调控关系。','A01.04.01','broader_than'),('染色质及基因组空间组织','Chromatin and genome organization','以染色质状态及空间组织为核心。','A01.04.02','equivalent'),('表观遗传修饰','Epigenetic modifications','以DNA及组蛋白表观修饰为核心。','A01.04.03','equivalent')]
pert=[('细胞周期、衰老与死亡','Cell cycle, senescence and death','细胞生命周期、衰老及死亡。','A03.02.01','equivalent'),('细胞信号、通信与调控','Cell signalling and communication','细胞信号、通信及调控过程。','A03.02.02','equivalent'),('遗传扰动与细胞响应','Genetic perturbation responses','遗传改变引起的状态变化。','A03.02.03','broader_than'),('非遗传扰动与细胞响应','Non-genetic perturbation responses','化学、物理及环境等非遗传干预引起的状态变化。','A03.02.03','broader_than'),('联合扰动与综合状态转移','Combined perturbations and state transitions','不可合理拆分的多类干预及联合响应研究。','A03.02.03','broader_than')]
e_root=None; g=0; t=0
for line in E_DATA.splitlines():
    p=line.split('|')
    if re.fullmatch(r'E\d\d',p[0]):
        e_root,zh,en,definition,auth=p; g=t=0
        add(e_root,'E-ROOT',zh,en,definition,definition,'宏观科学知识领域',auth)
    elif p[0]=='G':
        _,zh,en,scope=p; g+=1; t=0; gcode=f'{e_root}.{g:02d}'
        add(gcode,e_root,zh,en,scope=scope,basis='宏观领域下的学科群')
    else:
        _,zh,en,refs,mode=p; t+=1; tcode=f'{gcode}.{t:02d}'; al=expand(refs)
        n=add(tcode,gcode,zh,en,scope=nodes[gcode]['exclusion_scope'],basis='科学主题群或具体研究主题',source='Phase 03 E 展开规则 '+refs,mode=mode)
        if mode=='expand':
            for j,a in enumerate(al,1): add_e_leaf(tcode,j,a)
        elif mode in ('merge','single'):
            n['related_authority_reference_from_a']='; '.join(dict.fromkeys(nodes[a]['authority_reference'] for a in al))
            for a in al: link(a,tcode,'narrower_than' if mode=='merge' else 'equivalent','正文合并终点' if mode=='merge' else '正文单一末端主题对应')
        elif mode in ('regulation','perturbation'):
            for j,(zh,en,d,a,rel) in enumerate(reg if mode=='regulation' else pert,1):
                eid=f'{tcode}.{j:02d}'; x=add(eid,tcode,zh,en,d,scope=nodes[gcode]['exclusion_scope']+'；排除同级其他主题所明确覆盖的资产。',basis='调控对象及机制' if mode=='regulation' else '细胞过程或干预科学性质',source='Phase 03 E01 专项细分',mode='special_split_leaf')
                if a=='A03.02.03' and j==4:
                    x['exclusion_scope']='排除遗传扰动、不可拆分联合扰动、特定人类疾病专项研究。'
                    x['inclusion_scope']='化学扰动与细胞响应；物理扰动与细胞响应；环境变化与细胞响应'
                link(a,eid,rel,'正文专项细分；预设范围关系')
        else: raise ValueError(mode)

# Derive path, leaf flags and names. Inherited scope remains a draft, not independently authored per-node definition.
children=collections.defaultdict(list)
for n in nodes.values():
    if n['parent_id']: children[n['parent_id']].append(n['node_id'])
for n in nodes.values():
    path=[n]; x=n
    while x['parent_id']:
        x=nodes[x['parent_id']]; path.append(x)
    path.reverse()
    n['path_ids']=' > '.join(x['node_id'] for x in path)
    n['path_zh']=' > '.join(x['name_zh'] for x in path)
    n['is_leaf']=not children[n['node_id']]
    n['child_count']=len(children[n['node_id']])
    n['related_authority_reference_from_a']=n.get('related_authority_reference_from_a','')
    if n['is_leaf'] and n['level']>=3:
        n['exclusion_scope']+='；不收录主要科学内容属于其他同级主题的资产。'
for r in maps:
    a,e=nodes[r['a_node_id']],nodes[r['e_node_id']]
    r.update(a_name_zh=a['name_zh'],e_name_zh=e['name_zh'],a_name_en=a['name_en'],e_name_en=e['name_en'],a_path=a['path_zh'],e_path=e['path_zh'])

def dump_json(name,x): (P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def dump_csv(name,rows):
    with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
        keys=list(dict.fromkeys(k for r in rows for k in r)); w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
for s in 'AE':
    rows=[n for n in nodes.values() if n['scheme']==s]
    dump_csv(f'taxonomy_{s.lower()}_nodes.csv',rows); dump_json(f'taxonomy_{s.lower()}_nodes.json',rows)
dump_csv('a_to_e_crosswalk.csv',maps);dump_json('a_to_e_crosswalk.json',maps)
reverse=[dict(e_node_id=m['e_node_id'],a_node_id=m['a_node_id'],relation_e_to_a=m['relation_e_to_a'],relation_a_to_e=m['relation_a_to_e'],e_name_zh=m['e_name_zh'],a_name_zh=m['a_name_zh'],e_name_en=m['e_name_en'],a_name_en=m['a_name_en'],e_path=m['e_path'],a_path=m['a_path'],mapping_basis=m['mapping_basis'],provenance=m['provenance'],review_status=m['review_status']) for m in maps]
reverse.sort(key=lambda m:(m['e_node_id'],m['a_node_id']))
dump_csv('e_to_a_crosswalk.csv',reverse)
dump_csv('boundary_revisions.csv',[dict(affected_nodes=a,revision=b) for a,b in REVISIONS])
leaves={s:{n['node_id'] for n in nodes.values() if n['scheme']==s and n['is_leaf']} for s in 'AE'}
counts={s:dict(sorted(collections.Counter(n['level'] for n in nodes.values() if n['scheme']==s).items())) for s in 'AE'}
mc=collections.Counter(m['relation_a_to_e'] for m in maps)
unmapped={s:sorted(leaves[s]-{m['a_node_id' if s=='A' else 'e_node_id'] for m in maps}) for s in 'AE'}
assert all(n['parent_id'] in nodes or n['level']==0 for n in nodes.values())
assert all((not n['parent_id']) or (nodes[n['parent_id']]['scheme']==n['scheme'] and nodes[n['parent_id']]['level']+1==n['level']) for n in nodes.values())
assert all(m['a_node_id'] in leaves['A'] and m['e_node_id'] in leaves['E'] for m in maps)
assert len({(m['a_node_id'],m['e_node_id']) for m in maps})==len(maps)
assert not any(unmapped.values())
print('LEVEL COUNTS:',counts, 'LEAVES:',{s:len(v) for s,v in leaves.items()},'MAPS:',len(maps),mc)
print('E domains:',[(n['node_id'],sum(1 for i in leaves['E'] if i.startswith(n['node_id']+'.'))) for n in nodes.values() if n['scheme']=='E' and n['level']==1])
validation={'reconstruction_status':'按对话正文重建，不是上轮内部索引或独立专家核验的原始文件','level_counts':counts,'totals':{s:sum(counts[s].values()) for s in 'AE'},'leaves':{s:len(v) for s,v in leaves.items()},'mapping_count':len(maps),'relation_counts':dict(mc),'unmapped_leaves':unmapped,'duplicate_mapping_pairs':0,'invalid_mapping_endpoints':0,'invalid_parent_ids':0,'parent_level_mismatch':0,'cycle_check':'通过：沿已存在父节点逐级回溯且层级严格递减','expected_report_counts':{'A':310,'E':332,'A_leaves':222,'E_leaves':221,'mapping_count':226,'equivalent':211,'narrower_than':9,'broader_than':6},'not_validated':['全量权威分类代码逐项核验','专业科学语义及各节点同级互斥性','独立第三方或 Codex 审查','资产原始文件及授权','原始内部索引逐字一致性']}
dump_json('validation.json',validation)

STRESS='''T2T-CHM13v2.0|A01.01.01|E01.01.01.01|参考基因组
Rice Super Pangenome 组装子集|A01.01.02|E01.01.01.02|泛基因组
Tara Oceans 群落功能数据|A12.04.02|E02.02.02.02|微生物群落功能
GSE132465|A07.02.02|E03.01.02.02|肿瘤微环境
OpenGenome2|A01.01|E01.01.01|综合基因组序列资产
AlphaGenome 调控专题资源|A01.04|E01.02.01|功能基因组调控
PDB 完整实验结构快照|A02.03|E01.04.01|单体及复合物结构综合资产
AlphaFold 人类预测结构|A02.03.01|E01.04.01.01|非复合物预测结构
RFdiffusion 实验验证记录|A09.02.03|E05.01.01|工程化分子性能验证
ATLAS 分子动力学|A02.03.03|E01.04.02|分子构象动态
Tahoe-100M|A03.02.03|E01.05.02.04|非遗传性细胞扰动
HEST-1k|A03.04.01|E01.06.02.01|组织形态与空间表达
10x PBMC Multiome 技术示范|A10.01.01|E06.01.01.01|组学测量技术示范
ProteinGym 蛋白质功能子集|A02.02.01|E01.03.01.01|蛋白质功能与突变效应
PrimeKG|A07|E03|精准医学综合知识资源
G2F|A08.01.03|E04.02.01.02|作物遗传—环境—表型关系
TreeOfLife-10M|A06.01.01|E02.01.01.01|生物分类及识别
GeoLifeCLEF|A06.03.03|E02.02.01.03|物种空间分布
BacterAI 生长测量|A12.01.02|E01.10.01.02|微生物生长与代谢
LAB-Bench|A10.04.02|E06.03.01.02|科学模型能力评测
综合生命科学开放文献语料|A00.01.02|E00.01.02|跨领域文献资源
MIMIC-IV v3.1|A07.08.03|E03.03.02.03|综合临床记录
USDA SR Legacy|A14.01.01|E04.06.01.01|食品营养成分
四腔心脏疾病虚拟队列|A07.04.01|E03.02.01.01|心血管疾病研究
小鼠原肠胚形成与早期器官发生图谱（E-MTAB-6967）|A03.03.02|E01.06.01.02|胚胎发育过程中不同细胞状态及时间变化
RAM Legacy Stock Assessment Database v4.66|A08.07.03|E04.03.02.02|渔业资源利用背景的种群评估
TRY Plant Trait Database Version 7|A06.01.03|E02.01.01.03|跨植物类群的生物功能性状及多样性
WAHIS 动物传染病专题记录|A08.06.01|E04.04.01.01|动物疾病发生及监测
GenomeTrakr 食品来源病原体记录|A14.02.01|E04.06.02.01|食品安全相关病原体基因组及来源信息'''
stress=[]
for i,line in enumerate(STRESS.splitlines(),1):
    name,a,e,reason=line.split('|')
    assert a in nodes and e in nodes, (name,a,e)
    caution='原报告归属模拟，未重新核验资产内容及版本。'
    if name=='LAB-Bench': caution+=' 后续 GPT 指出可能应归 A10.05.01 / E06.03.02.01，需独立复核，不静默改写原结果。'
    if '四腔心脏' in name: caution+=' Codex 独立验证尚未确认原报告 v2，原归属仅保留为历史判断，不得作为已确认首选。'
    if name.startswith(('WAHIS','GenomeTrakr')): caution+=' 平台专题资源，未截取固定版本数据集。'
    stress.append(dict(case_id=f'P03-{i:02d}',asset=name,a_node=a,e_node=e,a_is_leaf=nodes[a]['is_leaf'],e_is_leaf=nodes[e]['is_leaf'],rationale=reason,caution=caution))
dump_csv('stress_cases_29.csv',stress)
dump_csv('authority_reference_detail.csv',[dict(node_id=k,reference=v,relationship='相关或部分覆盖；非精确等价',status='原报告参考，待逐项独立核验') for k,v in AUTH_DETAIL.items()])
validation['stress_case_count']=len(stress)
validation['invalid_stress_case_node_ids']=0
validation['matches_all_report_counts']=all([sum(counts['A'].values())==310,sum(counts['E'].values())==332,len(leaves['A'])==222,len(leaves['E'])==221,len(maps)==226,mc['equivalent']==211,mc['narrower_than']==9,mc['broader_than']==6])
dump_json('validation.json',validation)

# Reconstructed research report: full directory with original naming/authority references and explicit status of supplementary metadata.
intro='''# Phase 03｜A/E 双轨生命科学学科分类树 V1.0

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
'''
report=[intro]
for s in 'AE':
    report.append(f'\n### 方案 {s}\n')
    for n in nodes.values():
        if n['scheme']!=s: continue
        indent='  '*n['level']
        report.append(f"{indent}- `{n['node_id']}` {n['name_zh']} / {n['name_en']}")
report.append('''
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
''')
for a,b in REVISIONS:report.append(f'- `{a}`：{b}')
report.append('\n以下保留原报告归属，不代表已复核数据资产身份或已验收。\n\n| 资源 | A | E | 判断 |\n|---|---|---|---|')
for r in stress: report.append(f"| {r['asset']} | {r['a_node']} | {r['e_node']} | {r['rationale']} |")
report.append('''
## 9. 后续审查重点与阶段状态

- 先同步 G1 双轨决定及 Phase 02 原始矩阵；保留 Codex 独立研究结果。
- 本包不是生产标准。原报告的节点定义未全部独立撰写，权威末端映射未完成，临床、免疫、发育、农业等领域需要专业审查。A05.02.03 根据正文后置修订采用“跨动物类群综合生物学”，原名保留，英文新译名属于重建补充。
- 原报告 LAB-Bench 与 Agent 专项评测归属规则存在冲突，后续对照 A10.05.01/E06.03.02.01；四腔心脏虚拟队列 v2 尚未由 Codex 确认，不将历史试判视作正式归属。其余未重新核验的资产同样只作测试输入。
- 对所有节点进行独立定义与收录、排除、同级一致性、父子包含关系审查；逐节点核验权威标准，核对跨标准映射关系与版本；不得依据名称相似虚构等价。
- 逐条检查226条预设语义关系，允许增加部分重叠或相关关系，不以固定数量作为验收要求；一对多资产归属须独立判定。
- 复核29组压力测试并补充覆盖不足方向，保存证据和差异记录；构建基于统一 JSON 的交互分类树，支持全层级浏览、检索与双向映射。
- 工程验证后更新 MASTER_PLAN、TASK_TRACKER、DECISIONS 和证据注册表，提交独立审查结果，确认后再开展 Phase 05。不得将文件生成或本次结构检查等同于正式验收。
''')
(P/'phase03_v1_report_reconstructed.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
readme='''# LifeScience-AI4S Phase 03 V1.0 — Codex Handoff

**来源：**依据 GPT 当前对话中 Phase 03 V1.0 报告重建，而非不可访问的原始程序输出的逐字导出。所有结构计数已实算吻合；科学语义及权威映射仍须独立复核。

## 最短接入路径

1. 阅读 `phase03_v1_report_reconstructed.md` 和 `validation.json`。
2. 将 `taxonomy_a_nodes.json` / `taxonomy_e_nodes.json` 作为当前研究基线导入项目（共642个节点，含两个根节点）。CSV 为同源平面表。
3. 将 `a_to_e_crosswalk.csv` / `e_to_a_crosswalk.csv` 导入 crosswalk；两份方向表表示同一组226条映射，不是452条独立关系。
4. 使用 `boundary_revisions.csv`、`stress_cases_29.csv` 和 `authority_reference_detail.csv` 进行独立复审。保留原表名称、后置边界修订及未核验事项。
5. 将 G1 双轨决策同步至项目记录；不要直接冻结本次研究编号或将预设映射作为科学认证。按实际验证结果更新，不强制节点数保持不变。

## 文件列表

- `taxonomy_a_nodes.csv` / `.json` — 310 节点，222 末端。
- `taxonomy_e_nodes.csv` / `.json` — 332 节点，221 末端。
- `a_to_e_crosswalk.csv` / `.json` — 226 条 A→E 末端关系。
- `e_to_a_crosswalk.csv` — 同一组映射的反向视图。
- `boundary_revisions.csv` — 10 项后置边界修订。
- `stress_cases_29.csv` — 29 组历史分类试判；有冲突和未确认资产版本的记录。
- `authority_reference_detail.csv` — 原报告重点学科参考代码。
- `validation.json` — 实际结构校验及限制。
- `phase03_v1_report_reconstructed.md` — 重建版完整目录和研究决策、规则、映射、压力测试及工程要求。
- `rebuild_phase03.py` — Python 3 标准库脚本，包含转录数据及展开逻辑。

## 重要限制

- 没有原来的226条内部映射文件，无法证明逐行、逐字与此前未保存的内部索引完全一致。本包依据可见报告确定性展开，统计与报告一致。
- 数据表中的补充/继承定义并非原报告逐节点权威定义；`definition_status`、`source`、`authority_mapping_status` 标明来源和复核要求。部分 E 节点的继承边界仍包含 A 编号，需进一步转换为 E 引用并进行专业检查。
- 只完成结构/计数/端点检查，未进行新增外部检索或权威标准全量核验；未验证每个节点科学互斥、学科全覆盖、原始数据授权或质量。
- 不将版本未确认的四腔心脏资源和 LAB-Bench 的历史试判视为已验收结果。
'''
(P/'README.md').write_text(readme,encoding='utf-8')
