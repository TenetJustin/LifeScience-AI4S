# M1-SCI-03 第 34 批 BMRB 参考物文件与许可

本批承接 `ba6d353547d67dd23fc73e53667c8ff580265b0b` 中 DREQ-0080、DREQ-0081 的两项普通分析参考物，核查文件层分发和馆藏声明。原候选仍限分析参考物的公开运行制品及参考身份；临床样本的原始测量、结构鉴定及同次运行的实际派生关系仍待各自原证。 [前批 DREQ 研究](../../../01_research/phase_05/specialist_batch67/README.md) · [结构化判定](review.json)

## 实际分发组件

| BMRB 登记 | 实际运行目录列出 | 精确对象 HEAD |
| --- | --- | --- |
| 柠檬酸根 `bmse000076`；另有理论登记 `bmst000057` | `fid` 与 `pdata/` 分列。处理目录当前列一项 `1/` | `fid` 200，78,848 字节；`pdata/1/1r` 200，131,072 字节 |
| 葡萄糖 `bmse000015` | `fid` 与 `pdata/` 分列。处理目录当前列三项 `1/`、`991/`、`992/` | `fid` 200，78,848 字节；`pdata/1/1r` 200，131,072 字节 |

同大小的两个原始信号对象返回不同 ETag 与服务时间。目录与链接证明同一参考运行路径下列有不同角色的组件，未读取内容或校验实际派生关系。目录编号、ETag、2020 年服务端修改日期均按观测原值留存；馆方正式发行日期、不可变版次和弃用状态保留待证。镜像的柠檬酸根对象匿名 HEAD 返回 302，目标是 BMRB 原对象。本次只证镜像跳转。 [柠檬酸根登记](https://bmrb.io/metabolomics/mol_summary/index.php?id=bmse000076&whichTab=0) · [柠檬酸根运行目录](https://bmrb.io/ftp/pub/bmrb/metabolomics/entry_directories/bmse000076/nmr/set01/1/) · [葡萄糖登记](https://bmrb.io/metabolomics/mol_summary/index.php?id=bmse000015&whichTab=0) · [葡萄糖运行目录](https://bmrb.io/ftp/pub/bmrb/metabolomics/entry_directories/bmse000015/nmr/set01/1/) · [逐对象响应头](source_receipts.json)

## 权利范围

BMRB 任务声明称其 NMR 谱及定量数据在全球以公有领域形式传播。馆方引用页另给出致谢建议和数据库论文 DOI `10.1093/nar/gkac1050`。wwPDB 使用条款的 CC0 1.0 授予对象明确为 **PDB archive** 文件。BMRB 馆藏声明记录为发布者提供的一般权利证据，两个精确 BMRB 文件的独立 SPDX 标识保留空值。网页 UConn Health 版权脚注属于所见网页声明，原文件范围按馆方数据声明和实际条目分别登记。 [BMRB 官方任务声明](https://bmrb.io/bmrb/mission_statement.shtml) · [馆方引用说明](https://bmrb.io/bmrb/citation.shtml) · [wwPDB 政策](https://www.wwpdb.org/about/usage-policies)

## 执行与复验

正式采集核定 11 个公开 HTML 元数据页面和 6 个精确 HEAD，15 个返回 200，镜像返回 302，一个泛化馆方入口返回 404，随后定位馆方任务声明。收据仅留必要的条目、角色、权限证据和响应头。早期探索中，Python 默认重定向把镜像 HEAD 改成一次未预期的 GET。代码只检查返回头，未读取或保存该请求的正文。随后以单跳 HEAD 确认 302，并在采集器中关闭自动跟随重定向。正式采集与离线重放未请求任何科学载荷正文。未使用账户。G2、G3 保持开放。 [采集脚本](collect.py) · [证据回执](source_receipts.json) · [重放结果](verification.json)

从仓库根目录使用 Python 标准库和固定 Git 基线重放。负例检查目录数字或服务时间被误认作正式版本、处理件被误作原始信号、镜像被误登记为独立发行及跨馆藏继承 CC0。 [校验脚本](verify.py)

```sh
set -o pipefail
python -B 11_validation/audit_reports/g2_asset_identity_batch34/verify.py |
  cmp - 11_validation/audit_reports/g2_asset_identity_batch34/verification.json
```
