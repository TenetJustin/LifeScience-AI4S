# 07.09 · 访问权限、许可与合规属性设计复核

共同 `access_policy` 字典区分资产、分发及元数据范围，再分别登记分发制度、实际访问观测、许可证、附加协议和动作条款。0.1.0 与 0.2.0-m1 对该记录采用同一 Schema。 [官方来源和字节回执](source_receipts.json)

| 属性及证据 | 设计边界 |
| --- | --- |
| `dataset_id`、`scope.kind`、`distribution_key` | 关联具体资产，固定适用的发行及对象。在元数据范围记录描述许可，在分发范围记录对象权利。无法定位分发时不臆填键。 [DCAT 3 分发访问权与许可](https://www.w3.org/TR/2024/REC-vocab-dcat-3-20240822/#Property:distribution_access_rights) |
| `access_mode`、`observations` | 分列来源声明的访问制度和一次实际检查的结果，按对象、访问方式、HTTP 状态和时间留证。资料受控、服务中断和条款禁止分别判断。 |
| `licenses`、`agreements` | 保留许可标签、标识、权威文本和版本；对特定账户、下载或机构协议单独登记。复用前核查代表性组成对象及权限范围。 [DataCite 4.7 Rights](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/rights/) · [CC BY 4.0 条款](https://creativecommons.org/licenses/by/4.0/legalcode.en#s3) |
| `restrictions` | 每项声明绑定访问、训练、推断、评测、再分发等动作和具体条款。条件性决定须保存条件。责任主体授权、使用目的、适用环境和实际运行时点继续按运行级记录核验。 [逐用途准入研究](../../../01_research/gpt_independent_08a_11_12_14/phase-11.md) |

真实元数据复核中，WorldCover v200 的版本 DOI 和发布许可可回查；TreeOfLife-10M 的汇编许可与图像级权利情况需要分别登记。两份记录中，以对象级证据确定许可范围。 [WorldCover 发行预检](../../asset_pilot_precheck/README.md) · [TreeOfLife-10M 发布和组成许可](../g2_asset_identity_batch8/README.md)

两版各运行七项合成检查，全部通过。用例包括公共元数据但缺载荷许可、受控分发 403、失配分发键、条件授权缺条件、非法动作、元数据误挂分发号和资产未链接权限记录。本项验收的是属性设计。逐资产许可核验、实际动作批准以及训练或再分发决定按后续工作验收。 [测试回执](verification.json)

```bash
python -B 11_validation/audit_reports/access_policy_design_next/verify.py | cmp - 11_validation/audit_reports/access_policy_design_next/verification.json
```
