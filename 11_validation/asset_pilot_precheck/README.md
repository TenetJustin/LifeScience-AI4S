# P08A-09 WorldCover 试点预检

本包基于 `caaa3510aca294a5894c30458e582e1252cbe34b` 和上一批公开证据，冻结 ESA WorldCover 10 m 2021 v200 发布记录与 `N00E006` 的 Map 对象。2021 为产品参考年，版本 DOI 的发布日期为 2022 年 10 月 28 日。DataCite 和 Zenodo 均记录 CC BY 4.0，引用与署名要求见发布方。 [版本 DOI](https://doi.org/10.5281/zenodo.7254221) · [ESA 数据访问](https://esa-worldcover.org/en/data-access)

| 文件 | 用途 |
| --- | --- |
| `worldcover.json` | 固定版本、对象定位、预期角色、既有证据索引和 G3 待验条件 |
| `live_receipts.json` | 两条注册元数据 GET 和一条固定对象 HEAD 的实际状态、取证时间及关键字段，保存注册元数据响应的 SHA-256 |
| `live_verification.json`、`offline_verification.json` | 实时结果与基于同一收据的离线重放结果 |
| `precheck.py`、`test_precheck.py`、`negative_tests.txt` | 预检程序、合成反例和实际测试日志 |

从仓库根目录使用 Python 3.10+，系统需带 IANA 时区数据。默认离线。在线模式固定公开端点、拒绝跳转、限制元数据响应大小，并且只对 TIFF 发出 HEAD。离线重放使用上一批收据中的 WC-04、WC-05、WC-06 条目。

```bash
python -B 11_validation/asset_pilot_precheck/precheck.py
python -B 11_validation/asset_pilot_precheck/precheck.py --online
python -B 11_validation/asset_pilot_precheck/test_precheck.py -v
```

此次实时执行的三次 HTTP 请求均为 200。对象返回 2,552,807 字节的 Content-Length 与字节 Range 能力，和既有清单及 HEAD 一致。ETag 只作为响应头凭证。实时和离线各通过 13 项预检。七项单元测试覆盖错版、概念 DOI 替代版本 DOI、错对象、错大小、许可证冲突、错误真值声明、提前验收和读取 HEAD 响应体等情况。

依据产品手册，Map 是模型产生的地表覆盖预测，InputQuality 是输入质量指标。独立参照需要单独确定来源、时空匹配、标签语义和抽样方法。地图对象只核验分发响应头，InputQuality 只核验文档角色。 [产品手册第 2–3 章及第 6 章](https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf)

G2–G3 保持开放。本包未下载 TIFF 或试点数据载荷，未测 TIFF 内容。获准试点后，按 Phase 08-A 的 G3-01、03、05、06、08 核验实际文件 SHA-256、坐标系、范围、NoData、类别码、来源与独立参照，并保留收据和署名条件。既有 NEON 数据 API 403 及许可冲突、USGS ScienceBase 403 继续保留在上一批记录。 [Phase 08-A 试点标准](../../01_research/gpt_independent_08a_11_12_14/phase-08a.md) · [上一批资产身份核验](../asset_review_batch2/README.md)
