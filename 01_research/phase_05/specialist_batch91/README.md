# Phase 05 第 91 批临床组织与材料界面复核

继承 `8a125893bb43afdc23e9fa00577d64372306365a`。北京时间 2026 年 12 月 11 日取得正式原文并核验 2 项。1 项获得限定范围的重点证据，另一项继续待证。原编号与处置保留，正式准入 0，G2 开放。

| DREQ | 核验结果 |
| --- | --- |
| DREQ-0113 | 回顾性临床原文独立报告角膜内皮密度和视力。密度或视力变化不能确定一颗细胞的死亡事件及发生时点；原条维持待证。 [临床观察原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC11865646/) |
| DREQ-0492 | 既有临床材料邻近人体组织的正式论文报告了细胞内颗粒定位和对应形态，证实实地物理观察关系。证据限局部空间和形态，未验证材料的生物相容性、机制或功能因果。 [组织观察原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC7388152/) |

`adjudications.psv` 保存单位、范围、待证缺口和 AI 评价边界。`evidence_receipts.json` 保存来源身份及版本、获取时间、回执哈希和精确定位。`retrieval_notes.json` 记录有主动安排条件的听觉研究被排除的依据。没有读取个人记录、观察图像、数据载荷、材料设计或操作详情。

在仓库根目录复跑。

```bash
python 01_research/phase_05/specialist_batch91/verify.py
python 09_scripts/phase05/verify_scope_batches.py --through 91
```
