# Phase 11 与 Phase 12 文件谱系预检

2026 年 12 月 10 日（北京时间），基于 `aae7ddc` 复跑既有 Phase 12 的 17 项合成测试，全部通过。该检查在处理活动谱系时关注分组和训练集划分，Phase 11 的 P11-Q07 另要求把每个派生文件追溯到固定输入发行版及其哈希。 [既有检查](../../01_research/gpt_independent_08a_11_12_14/run_phase12_checks.py) · [P11-Q07 研究规则](../../01_research/gpt_independent_08a_11_12_14/phase-11.md)

本批以资产 ID、发行版 ID 和文件 ID 的三元组建立文件注册表，在该范围校验每条输入引用的 SHA-256。合成案例中，原始资源的 r1 和 r2 使用同一个文件名，内容不同。正例从 r2 经两步派生。八条负例分别引入错版哈希、未知版、缺哈希、错哈希、空输入、环、缺上游和重复产出。九条均得到预期结果。 [运行结果](fixture_results.json)

在仓库根目录使用 Python 3.10 或更新版本复跑。

```bash
python3 -B 11_validation/quality_preflight_next/run_lineage_checks.py | diff -u 11_validation/quality_preflight_next/fixture_results.json -
python3 -B 01_research/gpt_independent_08a_11_12_14/run_phase12_checks.py
```

本次通过的是合成谱系引用检查。真实运行仍需从获准固定版本核验文件字节和注册哈希，并保存活动的代码、配置、环境和重放结果。所模拟的版本身份由夹具提供，无法据此判断真实资源身份、授权或科学准入。G2、G3 状态开放。
