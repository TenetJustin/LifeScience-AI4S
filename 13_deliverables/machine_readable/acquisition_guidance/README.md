# 16.10 公开元数据取证脚本与离线复验说明

本清单固定于 `bc4bde66bb0a7e31bd2a61b4e271cd2554e2b649`。收录五个已使用的公开元数据取证入口和两个纯离线验证入口。G3 仍开放，正式试点的数据载荷采集尚未执行。仓库现阶段可核的是公开题录、许可、分发响应头及保存的证据。 [项目状态](../../../PROJECT_STATUS.md)

## 先做离线复验

在仓库根目录运行以下命令。索引验证器读取固定 Git 树和本批保存的执行回执，检查路径、版本、命令边界、历史 HTTP 状态及验收输出摘要。命令中需要当前仓库包含该基线提交。 [脚本清单](script_index.json)

```bash
set -o pipefail
bundle=13_deliverables/machine_readable/acquisition_guidance
python -B "$bundle/verify.py" | cmp - "$bundle/verification.json"
```

逐项复验可直接运行下表的离线入口。`退出码 0` 表示脚本在现有输入和判据下完成核验。需要检验与已保存结果完全一致时，使用 `set -o pipefail`，将命令输出交给 `cmp`，比较文件由索引的 `expected` 指定。本次七项的退出码均为 0，stdout 均与 Git 中的历史验收 JSON 逐字一致，stderr 均为空。 [实际执行回执](offline_execution.json)

| 用途 | 仓库根目录的离线入口 | 历史取证边界 |
| --- | --- | --- |
| WorldCover `N00E006` 分片预检 | `python -B 11_validation/asset_pilot_precheck/precheck.py` | 3 次 200，其中 TIFF 为 HEAD。分片级独立真值和文件正文仍待验证。 [模块说明](../../../11_validation/asset_pilot_precheck/README.md) |
| 数据集身份、论文及组件标识抽查 | `python -B 11_validation/audit_reports/dataset_identity_review_next/verify.py` | 23 次 200，NEON 两个匿名文件目录 403，WorldCover 同图幅质量层 404。 [模块说明](../../../11_validation/audit_reports/dataset_identity_review_next/README.md) |
| 许可、访问与用途范围抽查 | `python -B 11_validation/audit_reports/rights_scope_independent_next/verify.py` | 17 次 200，NEON 目录及两个 Figshare 网页各返回 403，WorldCover 质量层 404。 [模块说明](../../../11_validation/audit_reports/rights_scope_independent_next/README.md) |
| IPBES 官方报告发行与摘要关系 | `python -B 11_validation/audit_reports/g2_asset_identity_batch20/verify.py` | 17 次 200，IPBES 项目站 403。正式归档与 DataCite 提供发行证据。 [模块说明](../../../11_validation/audit_reports/g2_asset_identity_batch20/README.md) |
| BioTIME 与 DoPI 版本和文件清单 | `python -B 11_validation/audit_reports/g2_asset_identity_batch22/verify.py` | 24 次 200，两个期刊入口 403；用 Crossref 核论文身份。 [模块说明](../../../11_validation/audit_reports/g2_asset_identity_batch22/README.md) |
| 字段 Schema、枚举、单位和必填属性 | `python -B 11_validation/audit_reports/field_schema_audit_next/verify.py` | 离线合成回放。47 个判断与预期一致，其中 11 个单位问题仍可通过现有发布校验。 [模块说明](../../../11_validation/audit_reports/field_schema_audit_next/README.md) |
| 目录查询和可见范围契约 | `python -B 11_validation/audit_reports/catalog_query_contract_next/verify.py` | 离线合成回放，16 项通过。涉及快照、版本、分页及可见性，未部署真实服务。 [模块说明](../../../11_validation/audit_reports/catalog_query_contract_next/README.md) |

## 定点复取公开元数据

索引中五项 `live` 是既有脚本的定点调用。入口只请求列明的公开说明、许可、题录和响应头。WorldCover 预检须显式传 `--online` 才会发出两次登记 GET 与一次分片 HEAD；其余四个在线入口是各模块既有 `collect.py`。每个入口的历史收据路径、实际阻塞和配套离线命令均列在索引中。复取会生成新的时间与响应，输出到独立证据文件即可保留前次回执。 [命令、依赖及历史路径](script_index.json)

复取需可访问登记机构与发布者的 HTTPS 站点。本批没有执行在线命令。上述状态来自已完成的原始回执，当前网站可用性、下载权限和许可适用性需要新证据。HTTP 403 表示该请求被拒，404 只说明该次受查路径未找到。登记的 MD5、HTTP ETag 和元数据响应摘要均应按来源保留，正式验收另需对实际取得的文件测量。

本次实测环境为 Python 3.12.14、`jsonschema` 4.26.0 和 `referencing` 0.37.0。WorldCover 预检使用系统时区数据。历史标识对照及字段回放使用本地 Git，字段回放还需要 Python 的 `jsonschema` 与 `referencing`。在线 HEAD 核验只读取响应头。需要认证的数据访问按发布者和项目的授权记录办理。 [实际运行环境](offline_execution.json)

## 阶段记录与使用范围

`script_index.json` 保存可执行入口及证据路径，`offline_execution.json` 保存七项实际运行的退出码、输出长度和摘要、时间与环境，`verification.json` 保存七组索引检查。检查覆盖 41 个固定 Git 路径，并验证错误在线开关、越界路径、错误历史状态和虚报在线完成的四个负例。后续正式载荷试点、授权获得、文件完整性、科学验收和全量资源收集按各自关卡另行登记。 [索引验收](verification.json) · [项目计划](../../../MASTER_PLAN.md)
