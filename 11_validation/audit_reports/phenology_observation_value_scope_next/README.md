# DREQ-0190 日期与状态字段复核

固定基线 `259425eca2ebca0a92549eccad01e071161d861f`。2026-12-11（北京时间）核查 Harvard Forest HF003 的出版方公开字典。页面的 Detailed Metadata 链接详细指向 EDI `knb-lter-hfr/3/37`。该指向与上轮发行回执一致。页面为可更新的出版说明，固定 EML 原件尚未取得，无法另行核对页面字段与固定发行的一致性。 [出版方字段说明](https://harvardforest1.fas.harvard.edu/exist/apps/datasets/showData.html?id=hf003) · [上轮发行回执](../phenology_dual_track_independent_next/source_receipts.json)

| 公开字典位置 | 已核实的内容 | 仍待核 |
| --- | --- | --- |
| `hf003-03` 春季物候与 `hf003-04` 秋季物候 | 有个体标识、`date`、`doy`。繁殖的 `fopn` 为开放花芽比例，`fpst` 为花期已过比例。两者均明确以 `NA` 为字段缺失值。 | 字段 `date` 仅定义为日期，`doy` 为年内日序。文档尚未保证每条行日期均为实际访查、以及每条访问都有对应记录。 |
| `hf003-02` 日常条件 | 有同名 `date`。 | 条件表日期需要实际个体和观察记录连接后才可作为相应背景。 |
| `hf003-05` 个体春季平均日期与 `hf003-06` 物种春季平均日期 | 两者均定义 `fbb_doy` 和 `fopn_doy`。个体表字段为相应阶段的日序，物种表为个体日序的平均。 | 个体级阶段日期是首次观测、按阶段阈值推导，还是不同口径下的汇总，仍缺同版定义。物种平均日期的含义已可与现场访查日期区分。 |
| 摘要与 `tip` 的本地字典 | 叶片发育段明确提到可估计观察之间的日期；摘要另称在观察期间发生的开花和果实发育会被记录。叶尖生长 `tip` 有本地 `0` 解释。 | 叶片段的估计描述不足以确认繁殖字段采用相同估计规则。也未获得 `fopn`、`fpst` 的显式阴性和未调查词汇。 |

字典可证明 `NA` 是所列数值字段的缺失值。只看到 `fopn=0` 时，实际访查、有效分母与项目如何解释零的条件仍须有同版文证。缺行也不能确定是缺报、未访问或实际未见阶段。明确归属的繁殖状态与阶段日期继续分别审查。DREQ-0190 维持限域候选，第 52 条及 G2 保持当前开放状态。

## 执行与复跑

出版方字段网页 HTTP 200，保存检索时间、哈希、同版指针和必要字段摘录。两个 EDI 固定入口均返回 HTTP 403。DataONE 的同标识对象和精确检索均返回 HTTP 503。在线脚本只读取 Harvard 的字段页面；对替代入口记录响应状态。未访问科学数据文件、地理记录或操作说明。

`review.json` 保存已证范围和 15 个合成用例，涵盖日序、平均日序、明确缺值、缺行、零、文字阴性及叶片语境的越界推断。`verification.json` 的离线复跑逐字节比对通过。

```bash
scope_dir=11_validation/audit_reports/phenology_observation_value_scope_next
set -o pipefail
python -B "$scope_dir/verify.py" | cmp - "$scope_dir/verification.json"
```

通过 `python -B "$scope_dir/capture_scope.py"` 可重新获取出版方字段说明，另存临时回执后对照历史来源。
