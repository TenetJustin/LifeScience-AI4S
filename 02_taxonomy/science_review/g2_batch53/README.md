# E05.02 与 E05.03 的实际排除对照

固定基线 `fc99630987634cde8421dadf2c292d9a768bb81d`，承接第 52 批的历史迁移与组织层级核验。本批对两件独立编号的公开教学切片条目核验实际交付和内容。核验限出版者题录，两条均提供实际排除证据，均不足以确认候选节点的正向覆盖。 [前轮复核](../g2_batch52/README.md) · [二级追踪](../level_two_open_boundary_fourth_pass_next/verification.json)

| 原始条目 | 题录所载的交付与科学对象 | 复核结果 |
|---|---|---|
| MH 033 Blood Smear | 显示外周血细胞形态的一个教学切片。条目呈现多类细胞的辨识内容，出版身份仍是一个切片。 | 在条目级排除 E05.02 和 E05.03。题录未证明存在单独交付的科学细胞结果。 [原始条目](https://histologyguide.com/slideview/MH-033-blood-smear/07-slide-1.html) |
| MH 054 Cardiac Muscle | 心肌切片保留组织结构，同时描述和标注该切片中的细胞。 | 在条目级排除 E05.02 和 E05.03。组织中的细胞标注不构成另一个交付。 [原始条目](https://histologyguide.com/slideview/MH-054-cardiac-muscle/04-slide-1.html) |

这组同源对照验证，条目编号、科学对象和独立结果是三个需要分别取证的属性。单独编号可识别切片交付。细胞作为观察对象，并不决定结果交付粒度。组织内的细胞作为内容项，也不能证明把独立细胞结果挂到组织类下面有目录依据。若同一出版物同时给组织结果和可独立定位的细胞结果，需分别查其科学主对象与交付身份。本批不把该条件作为自动归类规则。 [结构化复核](review.json)

E05.02.03 的候选父级仍是 E05.02。E05.03.01 和唯一直接子节点 E05.03.01.02 的实质范围差异仍缺证，E05.03 界面类与两节点的正向科学范围也待证。两条候选树和映射均未改动，G2 保持开放。 [逐项复跑](verification.json)

出版者将其产品定位为教学显微图谱。其关于大部分切片来自明尼苏达大学教学收藏的说明属于图谱集合级信息，不能用于具体条目溯源。两件网页均未给已核实的独立版号或发布日期，故保留空值和获取快照。原证登记 URL、时间、字节数、哈希和可定位文字。按出版者条款，仓库只存证据索引和题录归纳，未载入图像。 [出版说明](https://histologyguide.com/about-us/about-us.html) · [使用条款](https://histologyguide.com/about-us/license.html) · [来源回执](source_receipts.json)

在仓库根目录离线复跑，校验固定 Git 对象、原候选节点字段摘要、两个真实条目的角色以及六项合成样例。执行时另用临时 HTML 比对四个原始响应的哈希和定位文字。

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch53/verify.py | cmp - 02_taxonomy/science_review/g2_batch53/verification.json
```
