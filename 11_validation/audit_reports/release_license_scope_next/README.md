# 14.16 发行许可与实际副本的用途审查

按发布机构、固定发行、实际副本和用途复核三条已有发行。现行许可只描述对应渠道的条件，读到公开题录也只证明题录访问。下载、训练、再分发和发布输出分别保存判定。 [用途逐项登记](review.json) · [验证结果](verification.json)

| 发行 | 发布者和登记机构的声明 | 本轮可核用途及缺口 |
| --- | --- | --- |
| NEON `RELEASE-2025` · `10.48443/3nka-yg96` | DataCite 现显示 CC0 1.0。发布者固定版页面显示 CC BY 4.0。 | 新取得受 2026-06-30 变更后的登录或 token 规则与署名条款约束。以政策变更前实际取得的副本主张 CC0，需要在同版保存原渠道、取得时间、回执标识和副本哈希。发行日期和公开题录均无法证明取得时间。 |
| NEON `RELEASE-2026` · `10.48443/v6hs-mx57` | 存在相同的两种记录。 | 应用相同的副本规则。两条实际发行的训练、再分发及输出发布均缺同版取得证据。 |
| INBO `bms-occurrences` 1.7 · `10.15468/wwrgcd` | 发布者 1.7 的 EML 结构字段为 CC BY-NC 4.0，同一个 EML 的摘要写 CC0。1.5 和 1.6 冻结 EML 存在同样冲突。 | 一般数据使用规范、汇总登记和 HTTP 访问均无法解决同版冲突。需发布者澄清此产品与版本的适用条款及组成范围。对本次实际资产的取得、训练、再分发及发布输出均保持权利待核。 |

两条 NEON 版页、历史副本政策及登记状态来自已固定的前轮题录回执。INBO 的 DOI 与版本来自 GBIF 版本记录，并以发布者 1.7 的固定 EML 核对文本。 [NEON 回执](../g2_asset_identity_batch55/source_receipts.json) · [INBO 回执](../g2_asset_identity_batch56/source_receipts.json)

CC BY 4.0 原文列出涵盖的许可权利，并规定分享受许可材料时的署名、改动说明和许可链接。CC BY-NC 4.0 以行动是否主要面向商业利益或金钱报酬判断非商业性。具体科研活动的实际目的和材料范围需要个案查明。CC0 也保留商标和专利等边界。 [CC BY 4.0 第 2–3 节](https://creativecommons.org/licenses/by/4.0/legalcode.en) · [CC BY-NC 4.0 第 1–2 节](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en) · [CC0 第 4 节](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en)

## 复跑及遗留

探查 CC0 时默认客户端返回 403，随后用标明项目用途的客户端成功获取。三份法律文本的固定回执均为 HTTP 200，保存原文锚点和响应体哈希。判定脚本回放 12 个真实发行和用途组合，以及 13 个合成用例。合成例覆盖仅有发行日期、错版、错 DOI、缺实际回执和副本哈希、切换当天缺精确时间及一般规则覆盖冲突等情形。能定位副本的正例只进入相应用途审查。另行确认材料实际包含的内容、适用条款及必要权利后才能记录实际批准。本轮未登录、未取得科学数据、未批准动作，14.16 继续部分完成。 [法律文本回执](source_receipts.json) · [采集脚本](collect.py) · [核验脚本](verify.py)

```sh
set -o pipefail
python -B 11_validation/audit_reports/release_license_scope_next/verify.py | cmp - 11_validation/audit_reports/release_license_scope_next/verification.json
```
