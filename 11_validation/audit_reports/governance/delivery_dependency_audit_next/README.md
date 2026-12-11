# 交付依赖与循环校验

固定基线 `189c36aead0c1144cc37990d8d80852997cb765a`。第 50 轮复跑主计划的 256 个任务和 17 个阶段。旧校验可以接受相互循环的逐项依赖、阶段循环、缺失阶段引用和任务归错阶段；现在正式仓库校验入口会拒绝这些记录。 [计划](../../../../MASTER_PLAN.md) · [校验入口](../../../../09_scripts/validators/verify.py) · [前后回执](verification.json)

现有阶段约定继续适用。G2 之后进入正式编码和 Schema，真实资产试点依赖 Phase 06 和 07。G3 之后才能开展大规模资源研究。交付定稿依赖 G4，G5 后由负责人最终接收并对外提交。许可及试点方法可按既有规则预检。本轮完整检查结构、阶段依赖与任务归属，保留全部既有验收和关卡状态。 [阶段约定](../../../../08_governance/DELIVERY_ROADMAP.md) · [关卡权限](../../../../08_governance/GATE_AUTHORITY.md)

第 50 轮使用的仓库入口把 G3 开放作为分支研究保护。第 52 轮已加入核验正式签核材料的路径。回执中按阶段统计的任务数量供追踪，批准仍按既有科学、工程和风险证据执行。 [正式批准验证](../gate_approval_validation_next/README.md)

从仓库根目录运行 `python -B 11_validation/audit_reports/governance/delivery_dependency_audit_next/verify.py --checker-ref e5e4a5d346de21c9b9e302a03cab0b7ad60d0eef` 可重放历史回执。省略 `--checker-ref` 则检查当前程序。十个合成对照隔离其他工件检查。完整仓库检查继续使用 `python -B 09_scripts/validators/verify.py --repository`。
