# S01/M1R 历史资产综合与整机重构执行报告

- 角色 B/C/Codex；输入基座 `c730f45b`；状态 `M1R_ASSET_SYNTHESIS_AND_REFERENCE_KERNEL_VERIFIED`；零自然机器转移。
- 实际读取四资产真实CSV/结果文档并统计哈希：§163 92行/91地址改变、§171推进674/四出生、§195四关键事件、§230三行关系摘要；详见 `ASSET_SYNTHESIS.md`、`asset_synthesis_result.json`。
- 交付新整机候选设计/参考内核：`M1R_ARCHITECTURE.md`、`candidate/m1r_candidate.py`（规则=内容、版本化材料保持、来源消费代次、独立冲突拒绝/有序提交、无固定92格）；`verify_assets_and_kernel.py` 实际读资产并跑确定性内核验证 4项：材料路由10→20、两代有序旧读新提交、独立竞争写拒绝、旧版本仍可读；`test_m1r.py` 通过。
- 边界：设计阶段参考内核+固定资产确定性验证，非完整自然整机/未自然运行/未修改冻结基座旧证据/A文件；不声称Stage9/10/M9/H2/D04；下一步需要完整候选实现、成本/资源/旧能力保持扩展与D独立审计。交付 `asset_synthesis_result.json` 等；待 D/A 审查。
