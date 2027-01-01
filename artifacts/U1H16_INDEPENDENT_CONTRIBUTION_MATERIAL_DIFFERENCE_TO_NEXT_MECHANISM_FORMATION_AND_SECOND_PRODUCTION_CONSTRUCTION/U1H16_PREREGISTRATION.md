# U1H16 预注册（独立贡献产物差异→下一机制形成与严格第二次生产）

- 任务 `U1H16_INDEPENDENT_CONTRIBUTION_MATERIAL_DIFFERENCE_TO_NEXT_MECHANISM_FORMATION_AND_SECOND_PRODUCTION_CONSTRUCTION`；角色 B/C/Codex；输入基座 `43403cf7`。
- 固定起点 G1 idx40（record tick40961 unified image tick40962 cursor1 tape8 segment `000000694961-000000695232`），7步 ticks40962–40968（完整余带至EOF）；5臂×7=35调用（baseline/actual/qual_only/oldword_control/actual_record_false）；baseline对照G1 idx41–47。
- 候选 ORD-6 沿用 ORD-5 真实consumed有序发布/staged/全局来源/五探针负控/回退/qual_only反事实；C6 改为严格要求：已提交有序发布步骤 s 后存在真实后继生产步骤 t>s（actual vs qual_only差异），且存在更晚步骤 u>t 中 actual accepted 真实读取 successor 写出的改变字段并有 nonempty writes、与 qual_only有差异（第二次/下一机制有效生产）；当前拍不算，单次后继不算。不得用allocation/seal。
- 判据 C1-C5 同 U1H15；整体阳性=C1∧C2∧C3∧C4∧C5∧C6。执行前fail-closed pins；执行一次，完整记录调用；错/负原样停回A；无自然/Stage；未改冻结/旧证据；未跟踪目录排除。
