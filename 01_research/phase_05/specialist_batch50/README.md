# Phase 05 第 50 批 · 野生大型真菌与化石树距离

固定基线 `a364f96041fac73aa6243c76449e7aaca91ff4a3`。与第 2–49 批排重后复核两条原 DREQ，一条获得限定范围补证，一条保持待证。未获取科学载荷、样本记录、敏感地点、附件、树文件或操作资料。正式准入为零，G2 保持开放。

- **DREQ-0603** 将普通野生大型伞菌状真菌子实体出现限定为一个可观察阶段。欧洲原著同时使用数码标本与现场记录，挪威原著采用有日期的标本。地点可能按行政区域归并，两项研究的挪威标本来源可能部分重叠。一个标本或现场记录提供某日子实体存在证据，群体首现、末见或平均时点需要单独标为统计结果。本批未核逐标本结构尺寸、个体生长历程或完整生活史。 [欧洲原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC3437857/) · [挪威原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC2268836/)
- **DREQ-0215** 保留前批待证。两个新原著让判断条件更明确。兽孔类研究所谓枝距实际采用从假设共同祖先出发的节点计数；角龙研究则明确用地层时间标定形态树并以地质年量纲讨论近似终端枝。仍未从公开正文确认同一固定树下两端可回查、具有明确量纲和精度的完整路径结果。分类断言与时间距离分别记证。 [兽孔类原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC3911975/) · [角龙原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC7381594/)

## 文件和复跑

- `adjudications.psv` 包含原 DREQ 编号、观测及评价单位、纳排范围、局限、AI 用途与证据关联。
- `evidence_receipts.json` 保存四份实际读取的原著响应索引及六个定位锚点。用响应 SHA-256 核验缓存文件，并登记访问和出版身份。
- `retrieval_notes.json` 记录六次未被采用的限定书目或全文索引查询。最先试的限定查询无匹配，后续限定检索定位到新的定量距离辨别例证。
- `verify.py`、`verification.json` 与 `scope_reconciliation.json` 保存程序复验和跨批对账。候选范围补证由 237/449 增至 238/449，余 211 项。

从仓库根目录执行。可加 `--source-cache` 后跟已保存的本地公开响应目录，额外核对获取字节。

```sh
python -B 01_research/phase_05/specialist_batch50/verify.py
python -B 09_scripts/phase05/verify_scope_batches.py --through 50
```
