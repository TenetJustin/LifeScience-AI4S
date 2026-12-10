# G2 独立科学复核 · 二级作物与植物观测范围

固定基线 `a7e434fe8f1184a7651a98f993ca2a2826a3c628`。复核二级开放清单中的 A08.01 和 E04.02，只补充可证的排除条件。原作物范围、E 轨其他子域及第 160、162、178 条映射继续沿用。两轨二级分类的完整关系仍待审。 [二级复核清单](../../../11_validation/audit_reports/phase03_level_two_acceptance_next/README.md)

## 新原始发布

| 固定发布或目录 | 实际交付 | 归类判断 |
| --- | --- | --- |
| Statistics Canada《Production of principal field crops, November 2024》，2024 年 12 月 5 日 | 由田间作物调查发布播种及收获面积、单产和生产总量估计 | 作物生产研究的直接统计结果，局部支持 A08.01.02 和 E04.02.01.01。调查估计、原始个体或样地测量及田间数组需分别核验。 [原始发布](https://www150.statcan.gc.ca/n1/daily-quotidien/241205/dq241205b-eng.htm) |
| Statistics Canada 表 32-10-0359-01 | 与固定统计发布相关的年度统计表目录，有表号、DOI 及可更新的记录日期 | 目录可定位持续修订的数据表。2026 年 12 月 10 日页面修改记录不能确定 2024 年发布的独立数据快照。 [官方目录](https://www150.statcan.gc.ca/n1/en/catalogue/3210035901) |
| ORNL DAAC PhenoCam v2，DOI 10.3334/ORNLDAAC/1674 | 根据相机图像区域聚合得到的物候时间序列。ORNL 显示 2019 年 9 月 4 日发布。DataCite 分别列 2019 年 1 月 1 日为 Issued、9 月 4 日为 Created | 保存成像派生资料的角色。区域信号及生态场景词不足以识别独立单株观测、农业用途或生产结果。原始发布固定日差异仍需发布者核对。 [ORNL 官方目录](https://daac.ornl.gov/cgi-bin/dsviewer.pl?ds_id=1674) · [DOI 记录](https://doi.org/10.3334/ORNLDAAC/1674) |

先前已核 NEON 的标记植株物候是直接植株观察，可与区域成像派生量对照。GeoLifeCLEF 的植物观测内容用于独立预测评测，主评分仍按方法交付审查。记录层级、实际目标和独立发布身份分别登记。 [植物观察复核](../plant_observation_scope_next/README.md) · [既有评测裁决](../../m1/stress_review.json)

本次两条候选排除条件针对直接结果。作物生产结果须有固定交付的量度或经说明的估计。现场称谓或数组形式只提供背景，表型推断产品和独立应用评分各按直接对象归类。田间数组能否与作物产出配对、PhenoCam 的独立文件身份及生产用途仍待核。

## 执行与复现

复跑两项新发布、两项既有对照和八项合成边界。成功定位四条官方或注册元数据响应，已按原始字节核哈希。没有下载统计数据表、影像或观察记录。二级树和正式关卡保持开放。

| 文件 | 用途 |
| --- | --- |
| `source_receipts.json` | 发布、目录地址、实际日期、角色及 SHA-256 |
| `review.json` | 已获新证据、历史反例与待证范围 |
| `proposed_edits.json` | 两个二级候选的排除前后值 |
| `verify.py` | Git 固定快照及证据离线检查 |
| `verification.json` | 本次实际复跑结果 |

```bash
set -o pipefail
python -B 02_taxonomy/science_review/g2_batch50/verify.py \
  | cmp - 02_taxonomy/science_review/g2_batch50/verification.json
```

已用 `--response-dir` 对照本次取得的出版与版本元数据字节和哈希。G2 保持开放。
