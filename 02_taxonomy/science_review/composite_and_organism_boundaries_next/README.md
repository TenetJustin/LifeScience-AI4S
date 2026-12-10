# 跨领域辅助编目及比较生物学一级范围

固定提交 a691ee78eeceeec18eac2111050a41e596e02d50。A00、E00 与 A05 各提出收录及排除两项候选，保留基线现值和早期草案。预览只供科学复核。 [逐项证据](review.json) · [前后字段](preview.json) · [验证结果](verification.json)

## A00 与 E00 的实际适用条件

跨领域覆盖按两轨各自一级范围核验。资源须有可定位的固定交付，且至少涉及两个对共同科研用途都必要的科学领域。若独立组件带稳定标识和关系，能恢复共同用途，按组件分别核验。有明确共同问题的交付仍可进入辅助审查，前提是已有证据表明拆分造成实际损失。 [R01 既有复核](../g2_batch20/README.md) · [R01 历史联合预览](../combined_scoped_preview/verification_with_r01.json)

DCAT 的数据系列可表述分别发布但共享特征的组件，提供的是目录关系。IPBES Nexus 摘要有确切报告 DOI 和概念 DOI，能证综合出版的身份，两个轨道的充分领域覆盖和拆分影响仍待证。本轮未新增符合全部辅助入围条件的真实资产。 [DCAT 3 正式标准](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/) · [IPBES 固定登记](https://api.datacite.org/dois/10.5281/zenodo.15673657)

## A05 的直接科学范围

Harvard Forest 固定 DOI 登记木本物候，作者既有证据限定了整体植株和季节记录。全球植物性状论文实际比较完整植物和植物部位的尺度以及叶经济性状，支持比较生物学范围。是否有独立发行的观测行、具体样本或子范围仍各自核实。单独的季节像元、名录、专门生产指标以及通用机制报告按直接科学成果复核。E 轨按整株、器官和比较对象分别审查，保留非一一对应情形。 [Harvard Forest 数据登记](https://api.datacite.org/dois/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91) · [比较性状原著](https://www.nature.com/articles/nature16489) · [整株与器官复核](../g2_batch14/README.md)

四份正式原源已重取并核对摘要和定位。本轮保留 7 项辅助入围用例、4 项植物范围用例和 3 项拒绝试例，实际科学载荷未获取。正式树、跨轨自动转换和 G2 状态未变。 [本轮原证回执](source_receipts.json)

    set -o pipefail
    p=02_taxonomy/science_review/composite_and_organism_boundaries_next
    python -B "$p/verify.py" | cmp - "$p/verification.json"
    python -B "$p/verify.py" --preview | cmp - "$p/preview.json"
