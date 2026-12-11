# 招聘题 A/E 双轨提交稿执行记录

2026 年 12 月 11 日（北京时间）。执行基线为分支 codex/autonomous-governance 的 ef0f63fa2d046f60b2ca6a9cf561fc1a843e4603。示范字典使用该提交的 Phase 03 V1.0。G2、G3 继续开放，主计划仍为 111/256。

| 工作 | 核验结果 |
| --- | --- |
| 取证与资产边界 | 核对 NCBI、RCSB PDB、10x Genomics、TCIA、PhysioNet、NEON 和 DataCite 的公开发布资料。6 类各 2 个发行，28 组字段定位。官方附件、发布目录和元数据响应分别留存定位与哈希。 |
| 阻塞与替代 | GEO 网页返回验证页，采用同一 GSE 的 ESummary 和 FTP 目录。NEON 逐月 API 返回 403，已验证固定版门户、产品说明及 DataCite DOI 元数据。10x 的矩阵文件超过取证读取上限，保存发布链接和独立指标 CSV。 |
| 边界复核 | GenBank 水稻版本与已抑制的配对 RefSeq 分开。LIDC 的病例与受试者分母分别登记。PTB-XL 的同一心电记录可有两种采样率。NEON 的出现、计数和盖度分别说明。 |
| 分类与展示 | 复核 310 个 A 节点、332 个 E 节点的上级前缀和试行号码唯一性。每个样例同时保存两轨路径、轨内科学理由及类型挂载。 |
| 工程复跑 | 运行 `PYTHONDONTWRITEBYTECODE=1 python 13_deliverables/recruitment_ae/build.py`，复开工作簿，验证前缀检索、关键词检索和双轨切换，检查 PDF 页数、文本与链接。基于原始元数据快照构建时额外复算了 SHA-256。 |

原证响应的哈希覆盖已取得的元数据、目录或清单，源响应在执行环境中取证。实际下载与使用权分别记录。试行检索号适用于本稿，Phase 06 正式编码继续按主计划验收。此稿覆盖招聘前两题。

[研究报告](../../13_deliverables/recruitment_ae/README.md) · [证据索引](../../13_deliverables/recruitment_ae/evidence_index.json) · [验收结果](../../13_deliverables/recruitment_ae/verification.json)
