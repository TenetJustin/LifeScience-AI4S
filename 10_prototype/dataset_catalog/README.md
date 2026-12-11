# LifeScience-AI4S 科学数据目录研究原型

独立目录入口为 `10_prototype/dataset_catalog/index.html`。界面只加载本项目合成元数据。A/E 分类和索书号使用演示树，支持在同一资产下切换不同发行。正式科学编号、真实数据文件、在线接口和权限服务继续按项目关卡另验。 [AI4S 项目状态](../../PROJECT_STATUS.md)

| 功能 | 实际入口 |
| --- | --- |
| 13.10 目录原型 | 打开目录页面，按 A 轨、E 轨或全部题录浏览。同一发行使用共同记录标识。 |
| 13.11 分类与索书号 | 展开轨内树节点，筛选其后代，或按该轨可见的演示索书号检索。 |
| 13.12 筛选和证据回查 | 组合关键词、精确发行与格式。在题录详情展开证据，利用 JSON Pointer 定位并展示同一合成快照的对应字段。 |
| 13.13 关联浏览 | 题录详情中按关系跳转到该记录。快照中缺目标时保留关系及标识。 |
| 13.14 导入、导出和版本 | 浏览器读取本地 JSON 目录，校验后切换快照。导出序列化目录即为可重新导入的版本。题录版本与目录快照各自显示。拒绝的导入不改变已加载目录。 |

`catalog.fixture.json` 是合成演示记录。没有真实观测值、真实受试对象或数据文件。导入只支持不超过 2 MiB 的公开合成目录格式，浏览器在本地读取文件，不向服务器上传。当前分类键仅供本原型使用。 [目录模型](../../11_validation/audit_reports/unified_data_catalog_next/README.md) · [只读查询设计](../../11_validation/audit_reports/catalog_query_contract_next/README.md)

从仓库根目录在本地启动静态服务器，并打开输出中的对应目录。

```sh
python3 -m http.server --bind 127.0.0.1 8765
```

默认页面使用相对路径加载 ECMAScript 模块和 JSON。直接以文件协议打开时，浏览器限制页面获取同目录快照。原型依赖 Python 静态服务器和支持模块的浏览器，不要求数据库或远端账户。 [独立复跑记录](../../11_validation/audit_reports/dataset_catalog_prototype_next/README.md)
