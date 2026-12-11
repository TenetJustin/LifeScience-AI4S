# 调查事件计数向跨事件矩阵的范围复核

固定基线 `b0349fca23a58585c837fd567f76f5334196ceea`。承接 DREQ-0234 的独立准入预核。NEON 现行产品说明把 `brd_perpoint`、`brd_countdata` 和识别修订记录分列，提示关联查询之前检查重复和缺失。历史 RELEASE-2025 仍以其固定 DOI 识别。题录可证明产品及其观测角色，尚需核该发行逐表字段与当前说明的对应。 [NEON 产品元数据](https://data.neonscience.org/api/v0/products/DP1.10003.001) · [固定发行](https://api.datacite.org/dois/10.48443/3nka-yg96) · [上一轮类型预核](../g2_macro_type_admission_screen_next/README.md)

GBIF 的采样事件有自己的 DOI，登记字段未提供与 NEON RELEASE-2025 对应的固定版本。Darwin Core 和 GBIF 指南分别处理事件、调查投入、出现状态及数量。缺行保留未报告，只有明确说明的事件未检出才按该事件的适用范围使用。重复或识别修订需要先对账。 [GBIF 独立登记](https://api.gbif.org/v1/dataset/516eb7c0-3586-4dfc-bc18-c1fc1e765b7f) · [GBIF 调查发布指南](https://docs.gbif.org/guide-publishing-survey-data/en/) · [Darwin Core](https://dwc.tdwg.org/terms/)

INBO 固定监测版补得共同事件、数量和明确状态的独立目录对照。Natuurpunt 的出现汇编保留其独立发生记录身份。INBO 版次的不同权利声明另行核对。 [独立对照](../../../02_taxonomy/science_review/g2_batch59/README.md) · [NEON 版次权利](../g2_asset_identity_batch55/README.md)

14 个合成对照复核事件内计数、确认未检出、空白、重复、版本、单位与调查分母。进入独立审查的仍是事件级计数。跨事件矩阵的实际发布、可比投入及同版字段可用性继续待证。第 89–91 条关系与两轨候选均保留，G2 开放。 [逐项核验](review.json) · [原证回执](source_receipts.json) · [机器结果](verification.json)

从仓库根目录执行 `python -B 11_validation/audit_reports/g2_event_count_matrix_scope_next/verify.py`。持有本轮公开元数据缓存时可加 `--source-cache` 复核实际原应答摘要。未获取科学数据、实际观测行或地点。
