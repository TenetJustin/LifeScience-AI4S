# Phase 01 生物医学知识组织体系研究复核

按任务 01.07 核对用途、版本、知识组织单元和关系，基线为 `8022d4da6bb323c375c28c67998388efd4069b7b`。从外置证据留存位置实际读取 9 份原件，所有字节数及 SHA-256 匹配原登记。 [复核回执](verification.json) · [原证存储索引](../../../07_evidence/storage_manifest.json)

| 体系 | 已核实的内容 | 项目依据 |
| --- | --- | --- |
| MeSH | NLM 用于主题标引、编目和检索的受控词表。2026 与 2027 描述符文件分别保存。实时首页把 2026 标为生产版，又链接到 2027 的预览浏览器。抽取两版原始 XML，`D003920` 糖尿病均有两个树位置，再与统一表复核两版记录。 | 作为受控主题词和检索入口。分别保存描述符 ID 和带版本的树位置，同一词的两个位置保留关系。 [NLM 首页](https://www.nlm.nih.gov/mesh/meshhome.html) · [树结构说明](https://www.nlm.nih.gov/mesh/intro_trees.html) |
| EDAM | 固定 OWL `1.25-20260626T1230Z`，对照源内版本与 Topic、Operation、Data、Format 四类，统一表的代码、标签和版本一致。保留 OWL 的显式子类关系。 | 给模型和数据服务记录主题、计算操作、数据类型和格式，各轴按实际内容引用，科学领域主路径另存。 [项目发行版](https://github.com/edamontology/edamontology/releases/tag/1.25.20260626T1230Z) |
| Gene Ontology | 核到分子功能、细胞组分及生物过程三类术语。官方说明列出术语、关系与版本迭代的用法。 | 用于具体知识关系和注释。引用时保留术语 ID 及相关版本和注释证据。 [官方说明](https://geneontology.org/docs/ontology-documentation/) |
| NCBI Taxonomy | 官方说明以 TaxId 标识分类节点，以不同名称和父节点关系描述其分类位置。 | 用于生物实体身份与分类谱系追溯。正式学科代码与资产主路径使用自己的注册表。 [官方说明](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/taxonomy/) |

01.07 的体系用途、版本、结构和项目应用边界均已按原证复核。01.09–01.11 的采集、结构化和跨体系映射依各自范围验收。G2 保持开放。

复验从外置存储清单按回执的证据 ID 恢复原件，逐份验证移交文件 `stored_sha256`。解压两版 MeSH 原件，在 `DescriptorUI=D003920` 下比较 `TreeNumberList`。在 EDAM OWL 中查 `owl:versionIRI`、`owl:versionInfo` 和回执内的四个具名类。将抽样记录与 `01_research/classification_standards/normalized/nodes.jsonl.gz` 对照。
