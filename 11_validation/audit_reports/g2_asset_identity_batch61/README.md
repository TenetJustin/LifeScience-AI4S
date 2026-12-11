# M1-SCI-03 · 独立自然物候数据与数据论文许可

基于 `99b40298684e2d1bf35ca74f30259591c37f5e72`，为 DREQ-0190 原已登记的独立发行 `10.5281/zenodo.13892251` 核对原记录、版次和许可。前轮受阻的 Zenodo 发行接口本轮可读，另核到京都大学保存的关联论文题录。 [原科学审查](../../../02_taxonomy/science_review/g2_batch63/README.md) · [本轮逐项裁定](review.json)

## 证据和适用对象

- Zenodo 原记录标 `published`、`open`，与 DataCite 和 Zenodo OAI 一起确认发行年为 **2025**。概念 DOI `10.5281/zenodo.13892250` 当前仅对应这一发行记录。正式版号为空，`revision=4` 为记录修订号，`index=0` 为版本关系中的顺序字段。2025-01-17 为接受日期，2025-02-18 为记录及 DOI 登记时间，精确发行日仍未明示。 [Zenodo 原记录](https://zenodo.org/api/records/13892251) · [版本清单](https://zenodo.org/api/records/13892251/versions) · [DataCite](https://api.datacite.org/dois/10.5281/zenodo.13892251)
- Zenodo 原记录、OAI 和 DataCite 同时显示 **CC BY-SA 4.0** 与摘要句 “This dataset can be freely used for non-commercial purposes.” 该句明确提到非商业用途，未写明“仅限”。Creative Commons 官方解释称 BY-SA 在履行署名、相同方式共享等条件时可用于商业分享与改编。当前未获发布者解释二者的适用范围，本项目仅核验公开元数据，数据的商业复用、模型训练和无条件再分发仍待审。 [数据发行](https://zenodo.org/api/records/13892251) · [CC BY-SA 官方说明](https://creativecommons.org/licenses/by-sa/4.0/deed.en) · [Zenodo 条款](https://about.zenodo.org/terms/)
- 京都大学档案条目 `2433/292972` 明确将数据论文 DOI `10.1002/ecy.70053` 与该 Zenodo 数据 DOI 关联。机构档案标论文 CC BY-NC 4.0。Crossref 确认论文正式版 **2025-03-10** 上线，刊期为 **2025 年 3 月**，另登记一条论文 TDM 许可指针。论文许可不能用于判定数据发行的商业权利。Wiley 正文地址匿名 HEAD 返回 403。 [京都大学原条目题录](https://repository.kulib.kyoto-u.ac.jp/server/api/core/items/bf2842fd-dd9f-42e5-8b57-dbd8c330dcc0) · [Crossref 文章登记](https://api.crossref.org/works/10.1002/ecy.70053)

## 执行和复跑

2026-12-11 北京时间，18 条固定请求有 14 次 200、两次 302、一次 301 与一次 403。京都大学公开前端初探曾出现 503 和仅含应用外壳的 200，已改用其公开检索接口与机构条目接口，均实际返回 200。未请求论文正文、物候数据、地点或方法，未联系发布者或改变远端状态。DREQ-0190 与 G2、G3 状态保持。 [请求回执](source_receipts.json) · [实跑结果](verification.json)

在仓库根目录运行。第一条供复查当前公开题录，在线状态与哈希可变。后两条离线重放固定结果。 [取证程序](collect.py) · [离线校验](verify.py)

```sh
python -B 11_validation/audit_reports/g2_asset_identity_batch61/collect.py > /tmp/phenology_zenodo_batch61_live.json
python -B 11_validation/audit_reports/g2_asset_identity_batch61/verify.py > /tmp/phenology_zenodo_batch61_verify.json
cmp /tmp/phenology_zenodo_batch61_verify.json 11_validation/audit_reports/g2_asset_identity_batch61/verification.json
```
