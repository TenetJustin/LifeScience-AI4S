# Phase 04 · 配对、谱系和参考数据的覆盖核验

本批继续补证 04.15。对照传统地理目录 XML 实现、CF 气候与预报数据约定、W3C SOSA/SSN 和 ERA5 官方资料，复核 04.14 的医学图文、生态图块及环境预测映射。核验了 5 项官方响应、20 处定位和当前 17 个项目 Schema 指针。 [证据与逐项矩阵](coverage_checks.json)

| 科学要求 | 正式规范能表达什么 | 项目侧实际待证 |
| --- | --- | --- |
| 目录与版本 | OGC 发布的 ISO/TS 19139 XML 模式可表达标识、父标识、数据 URI、资源识别和分发。 | 目录 URI 不能证实具体输入组件的实际发行或文件摘要。已存在版本和组件绑定，应复用现有候选流程并核实字节。 [OGC 地理元数据模式](https://schemas.opengis.net/iso/19139/20070417/gmd/metadataEntity.xsd) |
| 配对和时间 | CF 可表达时间、采样几何和数据是即时值或聚合值。SOSA 区分现象适用时间、结果完成时间与被观察对象。 | 同站同结果时刻仍可能分别指即时值和时均值。已有观测单元与时间范围字段，真实对齐继续按源键、粒度、容差和实际基数核验。 [CF Cell Methods](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.11/cf-conventions.html#cell-methods) · [SOSA phenomenonTime](https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/#SOSAphenomenonTime) |
| 派生与绑定 | ISO 19139 提供谱系、处理步骤和来源，CF 有 source 和 history。 | M1 已有候选运行输入绑定与独立回执核对，解决结构表示。已有接口通过复验，真实材料的同版哈希和具体运行仍需核验。 [OGC 谱系模式](https://schemas.opengis.net/iso/19139/20070417/gmd/dataQuality.xsd) · [既有运行绑定接入](../run_bindings_integration_next/README.md) |
| 再分析与评测参照 | CF 可登记原始生产方式。ERA5 书目记录对应观测和物理模型结合的同化产品。 | 现有数据字典区分生成机制、AI 角色及证据等级。评价参考须保留再分析来源和实际对照范围。将参考直接等同独立实测应在适用剖面中拦截。 [ERA5 官方产品说明](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) |

重跑 `python -B 11_validation/audit_reports/phase04_coverage_gap_next/check_examples.py -v`。8 项无害合成测试通过，涵盖相同结果时间但观测不同、共享坐标无同事件键、同组件哈希但错发行、再分析误作独立直测及有范围的参照。测试中的字典断言仅验证字段自身枚举兼容性，实际科研资格仍需独立证据。 [实际测试日志](verification.log)

现有运行输入绑定另按归档命令核验，19 个冻结草案测试及 23 个集成用例的结果与保存记录逐字节一致。无新真实数据、授权、正式 Schema 发布或关卡结论。 [既有复验](../run_bindings_integration_next/verification.json)

**阶段建议为 04.15 继续保持部分完成。** 本批明确了四项缺口的处理位置和反例，避免将已有目录、谱系或运行绑定能力重复提案。其他专业范式的覆盖与实际资产证据还有待补齐。
