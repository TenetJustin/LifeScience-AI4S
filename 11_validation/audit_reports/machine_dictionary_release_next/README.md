# 07.15 通用机器字典与 Schema 工件验收复核

复核基线为 `a94b822d59341980d6df68a0920a4e8435254f30`。建议验收 **07.15「建立机器可读数据字典和 JSON Schema」** 的通用工件范围。两版均有可寻址的字典和模式、到原始标准的映射、实际验证入口及离线复跑。机器清单登记了版本、输入文件、依赖及入口。 [主计划](../../../MASTER_PLAN.md) · [机器清单](catalog.json) · [复验结果及散列](verification.json)

| 版本 | 实际工件与检查 |
| --- | --- |
| 原研究 `0.1.0` | 六个记录 Schema 与原字典。392 个字段路径、55 个受控枚举位置、21 个单位相关路径。历史留存 `1.0.0` 和公开仓库发行 `1.0.1-public` 分别登记。 [原字典和版本说明](../../../01_research/phase_07a/README.md) |
| 候选 `0.2.0-m1` | 数据集启用候选 Schema，其他五种记录继续使用 `0.1.0`。原字典按 dataset 的作用域应用 M1 增量，组成 419 个字段路径、62 个受控枚举位置和 21 个单位相关路径。原版文件按历史用途独立保留。 [M1 增量](../../../01_research/phase_07a/m1/field_dictionary_update/classification_field_dictionary.json) |
| 运行附表 `0.1.0-draft` | 独立记录运行绑定和清单，匹配审查结果不发放实际授权。默认核心入口无需提交附表。 [可选接入](../run_bindings_integration_next/README.md) |

10 个 Schema 通过 Draft 2020-12 校验，71 处引用均在本地注册表解析，87 条标准映射的内部字段均可定位。文档对照覆盖路径、类型、父对象中的必填性、枚举、已登记的长度或基数、格式、数值约束与条件分支，原始 Schema 作为其他结构规则的执行依据。单位字段位置和已定义单位系统已检查，具体量纲换算及专业词表仍由各专业剖面验证。正式分类注册表可机读，当前发行项为 0。

实际复跑包括原研究 35/35、M1 迁移 35/35、M1 分类 17/17、运行绑定草案 19/19、可选入口 23/23。另分别检查两版接受各自数据集版本、拒绝互换的数据集 Schema 版本。原始研究、候选集成和正式发布状态继续各自登记。

在仓库根目录离线复验。第一条核对原件、引用和保存的运行结果。第二条将经过结构核验的有效候选字典输出到标准输出，可供检索或机器导入，无需覆盖原字典。依赖现有 Phase 07-A Python、`jsonschema` 和 `referencing`。

```bash
python -B 11_validation/audit_reports/machine_dictionary_release_next/verify.py | diff -u 11_validation/audit_reports/machine_dictionary_release_next/verification.json -
python -B 11_validation/audit_reports/machine_dictionary_release_next/verify.py --effective-dictionary
```

07.14 的综合专业约束、正式数据类型及原生载荷各循现有任务。G2、G3 开放。
