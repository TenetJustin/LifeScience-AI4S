# 交互研究成果入口

从仓库根目录启动本地静态服务，在浏览器打开 `http://127.0.0.1:8765/13_deliverables/interactive/`。入口和两个工具都使用相对路径，运行时使用仓库文件。

```sh
python3 -m http.server --bind 127.0.0.1 8765
```

| 工具 | 本轮可运行范围 | 后续验收事项 |
| --- | --- | --- |
| [双轨分类树](../../10_prototype/taxonomy_explorer/index.html) | Phase 03 V1.0 的 A/E 树、定义、Codex 独立审查和映射。 | 正式研究树版本与 G2 科学验收。 |
| [科学数据目录](../../10_prototype/dataset_catalog/index.html) | 浏览合成题录，切换轨道、按发行或格式检索、读取本地合成目录和查看证据。 | 真实试点目录及访问、使用与公开边界核验。 |

分类树和目录各自保留版本。目录中的演示编号只在该合成快照可用。可在 [项目状态](../../PROJECT_STATUS.md) 查看当前关卡与正式版本。

运行下列命令可复核固定基线、入口链接以及本地浏览器交互。第一条需要 Python 标准库和 Git。第二条需要 Playwright 的 Python 包和本地 Chromium，可通过 `--chromium` 指定可执行文件。

```sh
python -B 13_deliverables/interactive/verify.py
python -B 13_deliverables/interactive/verify.py --browser --chromium /usr/bin/chromium
```

浏览器验证只访问临时环回服务。 [固定输入与检查结果](verification.json)
