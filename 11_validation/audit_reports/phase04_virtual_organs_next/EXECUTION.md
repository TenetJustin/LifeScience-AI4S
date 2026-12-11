# 04.06 执行记录

- 固定基线为 8e37f8ee93440ccdec97706537a35ecc721b1c5b。依据仓库原研究和迁移清单定位已经授权留在工作区的 PLOS 论文 HTML 压缩快照。压缩及原始字节的 SHA-256 均匹配登记。实际只抽查论文身份、出版日期、宏观队列摘要及数据可用性四处定位。最初检索词命中页内导航，改用含冒号的精确本段标签完成复验。 [源登记](evidence.json)
- 既有 DataCite 回执重放一个 Dataset 记录及其概念 DOI、一个独立软件家族和两个软件发行及反向链接。原科学资料的版本字段保留空值。非生物对照复查 ERA5 登记和作者稿验证参照定位。 [复验结果](verification.json)
- 仅新增 FDA 公开指导页与其链接的正式 PDF 两个精确文档 GET，均返回 200。北京时间分别于 2026-12-11 04:08:54 和 04:09:09 获得相应文件。正文复验限定于使用情境、验证和校准证据等五处页内文句。八个定向合成例覆盖校准复用、发布身份、参考数据和实际外部验证的边界。无临床个体原始数据、模型归档及实际计算。 [原件复验结果](document_snapshot_replay.json)

在包含固定 Git 提交的项目根目录运行。默认复验只读取 Git 对象。另可针对授权可读的原论文压缩文件及同字节 FDA PDF 核对正文，后者需 pdftotext。FDA PDF 当前保存在本地临时目录，公开发布方入口见证据注册。新取版本若字节有变，应保存新回执并重新比对来源内容。 [文件指纹与定位](evidence.json)

~~~sh
set -o pipefail
report_dir=11_validation/audit_reports/phase04_virtual_organs_next
python -B "$report_dir/verify.py" | cmp - "$report_dir/verification.json"
~~~

本轮亦使用当前工作区已有原件和临时 PDF，执行了可选原件复验。两个参数可分别指定对应已获准的同字节文件。

~~~sh
cardiac_snapshot=/path/to/authorized-paper.html.gz
fda_guidance=/path/to/existing-guidance.pdf
python -B "$report_dir/verify.py" --cardiac-html-gz "$cardiac_snapshot" --fda-pdf "$fda_guidance" |
  cmp - "$report_dir/document_snapshot_replay.json"
~~~
