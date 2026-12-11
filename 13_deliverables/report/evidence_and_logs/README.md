# 16.11 参考资料、原始证据和研究日志索引

索引固定于 Git 提交 `528cf064b0522b27aa2b0218fec2d728a93b795c`。可从证据 ID 回查原始登记、存储位置和实际取证日志，也可从任务 ID 查到所引用的证据与执行记录。保留原登记和历史输入版本。 [机器索引](index.json) · [复跑回执](verification.json)

| 查找需求 | 索引字段和固定基线核验结果 |
| --- | --- |
| 按证据 ID、体系或版本找原始登记 | `registered_evidence` 包含 28 个体系及项目组的 238 条记录。18 条 Git 内原件逐条核对存储字节数和 SHA-256。220 条外置记录逐项核对证据 ID、版本和哈希的存储登记，并指回受限原件索引。 |
| 从原证定位获取过程 | `run_log` 从每条原证指向其获取记录，覆盖 28 个取证日志。`availability` 标记 Git 内原件或外置指针。 |
| 从任务找到原证和活动 | `task_evidence_ids` 保存 176 次原始证据引用。`log_and_receipt_files` 定位 318 份去重文件，含 `12_logs/`、146 次逐项任务日志引用以及 141 次自治轮次回执引用。每份文件保留 Git blob。 |
| 按研究批次查找增补成果 | `supplemental_source_paths` 保存当时证据导航中的 196 个可定位链接，含范围证据、复跑脚本、审查与修订记录。链接类型区分单文件和研究目录。 |

`original_record` 与 `storage_record` 在文件名后给出 JSON Pointer。应在固定提交查看这两个来源，因为其后更新可改变对应数组位置。使用后续提交重新编目时需要重新固定基线，供读者复跑和追溯。 [原证登记](../../../07_evidence/evidence_registry.json) · [外置登记](../../../07_evidence/storage_manifest.json) · [研究增补导航](../../../07_evidence/README.md)

## 生成和复跑

从包含固定基线提交的仓库根目录运行。依赖 Python 3.9 或更新版本和 Git。

```bash
set -o pipefail
index_dir=13_deliverables/report/evidence_and_logs
python -B "$index_dir/build.py" | cmp - "$index_dir/index.json"
python -B "$index_dir/build.py" --summary | cmp - "$index_dir/verification.json"
```

本次核验读取固定提交，外置原件实际访问为零。受限原件的可访问性与再分发资格需由最终交付的用途和授权证据决定。最终报告引用一致性、随附文件可打开性及正式发布核验分别见 16.13、16.12 和 G5。 [报告大纲](../REPORT_OUTLINE.md) · [项目状态](../../../PROJECT_STATUS.md)
