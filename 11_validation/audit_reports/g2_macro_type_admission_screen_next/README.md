# 三项宏观观测候选的独立准入预核

固定基线 `db7de5532c463cc47d5a8c5e5722845a694636cd`。本轮对三项已有范围证据的 DREQ 重审真实发行、观测单位、参考资料和边界。DREQ-0234 的事件内物种身份与计数达到可提交独立科学审查的限定范围。DREQ-0190 和 DREQ-0236 保留待证。正式类型准入为零，G2 开放。 [逐项记录](review.json) · [运行回执](verification.json)

| 候选 | 可核范围及所缺证据 |
| --- | --- |
| DREQ-0234 | NEON RELEASE-2025 记录鸟类调查的物种身份及计数，正式发行 DOI 与产品代码相符。Darwin Core 将事件、数量与发生状态分列。可审范围限单事件内的物种观察和计数，跨事件矩阵、完整比较分母及漏检判定待证。第 90 条现有条件关系和 A/E 候选不变。 [发行](https://api.datacite.org/dois/10.48443/3nka-yg96) · [官方产品](https://data.neonscience.org/api/v0/products/DP1.10003.001) · [Darwin Core](https://dwc.tdwg.org/terms/) |
| DREQ-0190 | USA-NPN 题录说明其入口按查询动态生成结果，发布文档登记和木本物候档案可独立回查。尚未核到满足花期、结果期和缺测语义的固定发行。 [查询入口](https://www.usanpn.org/data/observational) · [USGS 文档登记](https://api.crossref.org/works/10.3133/ofr20181060) · [木本物候档](https://api.datacite.org/dois/10.6073/pasta/bc5d2c15df4fa81aeadcd59ed7580c91) |
| DREQ-0236 | NEON 覆盖度和通量两个产品同标 RELEASE-2025，分别有独立 DOI 及观察单位。现有题录无法确认共同采样尺度和可复跑的时空配对，保留两类结果的分析边界。 [覆盖度发行](https://api.datacite.org/dois/10.48443/zp67-s364) · [通量束装发行](https://api.datacite.org/dois/10.48443/r7zp-y487) |

已保存 9 项原证定位、3 项实际访问结果和 6 个范围测试。完整字段比对只读取注册和文档响应，未取科学记录。临时原证缓存可通过 `--source-cache` 复核响应字节与定位。 [原证回执](source_receipts.json)

```sh
set -o pipefail
p=11_validation/audit_reports/g2_macro_type_admission_screen_next
python -B "$p/verify.py" | cmp - "$p/verification.json"
```
