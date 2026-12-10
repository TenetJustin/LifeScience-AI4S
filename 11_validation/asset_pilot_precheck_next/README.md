# WorldCover N00E006 独立参照核验

## 实际结论

ESA 的公开《WorldCover Product Validation Report V2.0》确认，产品统计验证使用 CGLS-LC 验证样本的 2021 适配版。ESA 数据页列出 Wageningen University 负责统计验证、IIASA 负责空间验证。报告发布表列出 Nandika Tsendbazar（WU）主笔，Panpan Xu（WU）、Martin Herold（GFZ）、Myroslava Lesiv 和 Martina Duerauer（IIASA）参与。报告记录独立区域专家对极高分辨率影像进行视觉解译与审订，使用 Geo-Wiki 平台并经过质量复核。它支持把专家标签视为与地图预测有不同来源的参照；参与者完全无重叠、训练样本与参照完全不重叠的证据仍缺失。 [ESA 数据页](https://esa-worldcover.org/en/data-access) · [验证报告，印刷页 2、§2.1.1–2.1.2 与附录 1](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)

2021 适配版重访 4,410 个样本区。报告列出随机子样本，以及因疑似变化而重访的子样本。后者筛选使用 Landsat、Sentinel-2 指标与初步 WorldCover 地图差异；具体标签更新由区域专家判读。标签产生和样本重访选择须分别审查。原始 CGLS 样本有 2015–2019 年记录，2021 适配的发布目标年不能代替各样本的观测或重访日期。 [验证报告，§2.1.1–2.1.2，印刷页 10–13](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)

**固定分片仍缺可复核真值。** 公开报告 §2.1.2 印刷页 13 明示该验证数据不会公开。报告表 3 提供非洲与全球统计，未提供 `N00E006` 样本 ID、几何、年份或可用标签。源数据权限与可访问定位未确认，地图 CC BY 4.0 不能替代参照数据本身的权限。该来源登记为方法证据，目前没有可用于该分片的独立真值。 [验证报告，印刷页 13 与 16](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)

## 后续覆核判据

1. 确定独立版本、文件与使用权。保存权利文本、版本和文件定位。登记来源角色与标注人员、方法及审查者；核验训练样本及模型衍生标签是否与参照集合重叠。如候选参与过按地图差异重访，保存该分组和设计权重，严格独立的本地评测仅保留有证据的独立抽样部分。
2. 核查每个标注观察单元是否实际与已验 TIFF 范围重叠。记录样本 ID、EPSG、坐标变换、网格对齐及邻域规则。确认每个样本具备 2021 年观测证据，或具备此前观测及稳定至 2021 年的独立证据。对错配或无法确认的样本留存拒绝原因。
3. 将 LCCS 参照要素和 WorldCover 图例进行明确映射。逐项记录定义、尺度、对应关系及歧义处理。分别保存中心 SSU 主标签和 3 × 3 众数备选，预先规定其用途并分开报告统计。如果输出精度估计，核查纳入概率、抽样权重与适用推断总体；该分片没有可核有效样本时停止精度估计。 [验证报告，§2.1.1–2.1.3](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PVR_V2.0.pdf)
4. `check_reference.py` 把上述先决条件转换成文件级准入断言。通过仅表示具备人工和工程核验的前提。工程实测、科研有效性和 G3 批准分别记录。 [G3-08 和 Phase 08-A 试点标准](../../01_research/gpt_independent_08a_11_12_14/phase-08a.md)

## 四腔心脏历史版本

已对原论文此前绑定的官方 Zenodo 版本接口重新进行精确查询。实测仍仅返回记录 3890034（发布日期 2020-06-11），`version: null`、`revision: 2`。保持历史 v2 的身份阻塞，无新证据将其绑定为正式 v2。 [Zenodo 版本接口](https://zenodo.org/api/records/3890034/versions) · [历史资产证据](../asset_review_batch2/README.md)

## 复跑与日志

从仓库根目录执行。在线脚本仅取 ESA 发布说明、公开产品验证报告与精确 Zenodo 题录接口。报告用于复核文档证据，未将 PDF 放入仓库。未请求地图或参照数据载荷。

```bash
python -B 11_validation/asset_pilot_precheck_next/fetch_sources.py --report-copy /tmp/ai4s-worldcover-method.pdf
pdftotext -layout /tmp/ai4s-worldcover-method.pdf /tmp/ai4s-worldcover-method.txt
python -B 11_validation/asset_pilot_precheck_next/check_reference.py
python -B 11_validation/asset_pilot_precheck_next/check_reference.py --self-test
```

2026-12-10 23:43:13–15（北京时间）三条精确请求均 HTTP 200。另一次页面定位尝试 `GET /en/data-access/validation` 为 404，随即改用 ESA 数据页实际发布的链接。正式回执见 `source_receipts.json`，包括报告 SHA-256 与精确定位。真实来源的文档级断言仅 1/8 获得支持，准入为 false；十项合成检查结果全部符合预期，包括错真值、数据泄漏不明、地图条件抽样、无发布身份、未公开、缺少带标签单元、时间错配及图例未核验。G2–G3 保持开放，未启动正式试点。 [候选记录](reference_review.json) · [事实核验](check_result.json) · [合成测试](test_result.json)
