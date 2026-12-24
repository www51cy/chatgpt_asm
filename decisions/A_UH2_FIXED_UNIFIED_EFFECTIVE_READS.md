# A · Q-GAP13-5 UH-2 固定Unified有效条件读取候选实际构造（零转移）

- 角色：A；基线 HEAD `63579a0c98913287690da7731e88b2ac93a0190f`。
- 依据：AUD-350—356 要求停止接受报告/契约，直接机器源码；UH-1缺陷AUD310/313/311/316/317。
- 交付：新版本化候选 `U1-R-UH-2`（源码 `bases/U1-R/src/u1r/unified_history_v2.py` SHA `1802885a…`，checkpoint `U1-R-G1-UH2/v1`，入口 `step_uh2`）与零转移8次预注册（SHA `627e1945…`），未执行。
- 改动：候选强制 `profile='unified'`（固定配置）；定义有效读取=`r.reads∪{actor E}∪每个材料写入目标所在对齐四格窗口全4单元`；激活`reads∩delta`、compare成本与潜伏历史cleared均用有效读取。于是表条件窗口普通材料的历史差异可原生激活冲突关系并进入历史清除；保持冻结单步历史基线（无历史栈/四项截断）与冻结material-table组合/derive/资源/观察；无宿主F。
- 静态预检三seed：table trigger历史表单元(0,9)1→2触发B/C冲突，表字[2,1,0,0]→2写A.cell1 1→2（候选cost40704/credit12544；legacy unified不触发无变化cost40412/12836）；latent retain候选保留[[0,9]]（27352/25896）legacy清空（27076/26172）；rule chain两臂均形成window0规则并写cell6 0→2，候选有效读取成本略高。
- 限制：四格/92格/control scaffold与抽象成本非基础公理；仅对写入目标窗口加入有效读取，非一般条件依赖完整理论；未建门控runner/无D准入/无用户授权，零转移；旧F/自然/递归未证；下一步独立D审查；不建US2/US3/UB2/CB2、不补UR1/UH1、不改冻结/旧入口/GRANT/旧证据；MAP保持DRAFT无节点边变化，9b/10未通过。
