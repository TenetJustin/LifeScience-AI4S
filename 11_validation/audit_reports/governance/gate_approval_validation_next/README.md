# 正式关卡通过的仓库验证准备

固定基线 `6860dccbf508e705a2187e552bc996d23d164296`。旧仓库验证把 G3 固定为开放，也会在 G3 开放时接受已标记完成的 Phase 09/10 任务。本轮保留研究准备，修复两处状态检查。未来真实批准可以随前序关卡、版本化复评、对应的决策状态与证据一同验证。正式研究、提交与实际签核继续依据主计划。 [原依赖复核](../delivery_dependency_audit_next/README.md) · [关卡记录格式](../../../../08_governance/GATE_AUTHORITY.md)

新的验证对科学、工程、来源与风险证据分别核对登记和可定位文件，检查实际签核编号与前序状态，拒绝缺页、状态冲突、未决条件或未签核的正式完成。模拟全通过也只测试数据路径，最终验收和对外交付由项目负责人决定。本仓库目前仅 G1 已批准 A/E 双轨。 [主计划](../../../../MASTER_PLAN.md) · [运行回执](verification.json)

16 组合成配置复跑旧、新仓库校验。测试通过的 G3 或 G5 签核是临时目录模拟。未修改项目实际关卡、候选树、正式登记和历史证据。使用现有 `jsonschema` 环境，从仓库根目录重跑。

```sh
set -o pipefail
p=11_validation/audit_reports/governance/gate_approval_validation_next
python -B "$p/verify.py" | cmp - "$p/verification.json"
python -B 09_scripts/validators/verify.py --repository
```
