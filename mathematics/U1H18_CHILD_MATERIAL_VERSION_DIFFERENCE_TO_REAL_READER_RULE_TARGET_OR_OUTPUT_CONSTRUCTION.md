# U1H18 子体/历史版本差异→真实读者输出：ORD-8 固定窗口执行

- 任务 `U1H18_CHILD_MATERIAL_VERSION_DIFFERENCE_TO_REAL_READER_RULE_TARGET_OR_OUTPUT_CONSTRUCTION`；角色 B/C/Codex；输入基座 `b15b52f8`；预注册 `7e4d74bb`；结果 SHA `8722e049aebf734e782dff2b5e2fef5c179290914677e1aac4a97196b645f28e`，ledger SHA `f6dfe6c4359ff1cb6505a8b77cdb0440cdeb89ef22081a8b6d56b2eb9d8b36bf`。
- 固定 G1 idx124（tick41285 unified image tick41286 cursor5 tape8）3步 ticks41286–41288，5臂×3=15调用，errors=[]，baseline匹配G1 125..127。
- ORD-8沿用ORD-7真实consumed有序发布/staged/qual_only/五探针；C6按D U1H17纠正仅比较accepted的(kind,word,writes)输出签名（忽略reads/日志差），要求有序发布s后真实输出后继t>s且更晚u>t产生写出差异；禁止allocation/seal。
- 实际：C1/C2/C3/C4/C5=true；C6=false：step1 tick41287 ordered发布 actual_new=1/qual_only_new=0，但successor_step=null，输出签名两臂无差异，无后继/第二次生产；horizon3；整体预注册阳性=false，未改判据/重跑。
- 边界：固定G1 idx124/3步/ORD-8；本轮未观察到输出差异功能化；无自然/Stage/M9/H2/D04；冻结/旧证据/A文件未改。
