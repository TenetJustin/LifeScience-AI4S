# 双轨候选边界合并预览

以 `m1-draft.1` 节点及冲突注册表为固定基线，合并预览 S06 生命周期、S18 多场景临床病历、S05 已知非退行或病因未定与已确立神经退行的区别、S04 动物性状汇编与跨物种比较，以及 6 个专业案例的范围建议。每项使用原科学复判输出。其他候选修订继续按其独立记录审查。 [S06](../g2_batch8/README.md) · [S18](../g2_batch9/README.md) · [S05](../g2_batch10/README.md) · [S04](../g2_batch11/README.md) · [专业案例](../candidate_scope_batch8/overlay.json)

复跑逐项检查字段前值、同一字段争用和有效祖先路径。各范围共 50 项字段、27 个节点，均可同批预览。两个合成反例覆盖同位争用和过期前值。预览列出相关节点及完整祖先范围，便于继续逐项科学审查。原注册表、现行主链、自动转换和 G2 均维持既有状态。 [复验结果](verification.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification.json
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --preview
```

第十二批加入 S13，复核知识表示、目录元数据、科学关系和质量评价的不同边界。在原固定注册表复跑全部 59 项字段和 35 个节点，同时保留上文第十一批的结果与默认命令。 [S13 原证与裁决](../g2_batch12/README.md) · [第十二批合并复跑](verification_through12.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --through 12 | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_through12.json
```

第十三批加入 S10 的整胚与独立器官图谱边界。固定注册表共回放 68 个字段和 39 个节点。本批复验单独记录，仍可重现第十一和十二批范围。 [S10 研究资料](../g2_batch13/README.md) · [第十三批合并复跑](verification_through13.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --through 13 | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_through13.json
```

第十四批将 S14 整株物候与植物器官发育纳入联合预览。与 S10 重叠的三个字段保留两份原建议、来源与同基线的候选合并值。合并文案分别判断整胚组件、直接的器官形成结果和整株物候，并保留 A 轨植物学候选的核验条件。任一输入变化或缺少共同复核会阻止合并回放。共回放 74 个字段和 42 个节点。 [S14 复判](../g2_batch14/README.md) · [三项建议对账](reconciliation_through14.json) · [复跑结果](verification_through14.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --through 14 | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_through14.json
```

第十五批加入 S15 作物阶段观测和生产统计的边界。先重放第十四批已有的三项字段对账，再复跑 S15。已核发布范围支持候选比较，共回放 80 个字段和 44 个节点。 [S15 复判](../g2_batch15/README.md) · [复跑结果](verification_through15.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --through 15 | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_through15.json
```

第十六批加入 S03 的细胞状态、组织观察及个体功能证据，共回放 89 个字段和 48 个节点，保留已有三项字段对账和各自独立复核。 [S03 复判](../g2_batch16/README.md) · [联合复跑](verification_through16.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify.py --through 16 | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_through16.json
```

R01 的第 20 批节点和同级组候选与第 16 批预览联合复跑。S13 的两条同位字段分别表明数据格式不足以证明跨一级或共享用途，两条限制原文均保留在新候选中。此次联合仍在内存中进行。第 224–226 条跨轨关系沿原待证状态，未进入这个节点预览。 [R01 原证与提案](../g2_batch20/README.md) · [联合复跑](verification_with_r01.json)

```sh
python -B 02_taxonomy/science_review/combined_scoped_preview/verify_r01.py | cmp - 02_taxonomy/science_review/combined_scoped_preview/verification_with_r01.json
```
