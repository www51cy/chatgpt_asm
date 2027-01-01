# U1H11 V2 执行报告：有序读-发布与跨输入后继消费

- 角色 B/C/Codex；输入基座 `448ff79a`；V2 预注册先提交 `3874e6710c6f0df8fcd479501ba053676cbed405`（仅修正 V1 pins 路径；候选合同/判据/矩阵不变；原 V1 错误 `059dbfcf` 零转移保留）。
- 执行：`U1H11_PREREG_COMMIT=3874e671... python3 -I .../u1h11_runner_v2.py` 一次；状态 `U1H11_PREREGISTERED_MATRIX_NO_POSITIVE_CHAIN`；12调用、errors=[]、baseline匹配G1 45..47、positive=[]。
- 实际结果：40967 旧 `NEXT0@0` P0 29→30；新词 `1000` 关系 `NEXT0@28` 真实读旧30并写31；ORD-1 将唯一因果链识别为有序发布，提交终值 P0=31（step1 `COMMIT_ORDERED_PUBLISH`），旧关系保留、旧值30作为中间版本/staged；独立竞争写负控被 unresolved 拒绝，循环/悬空/同值异源三负控 commit_probe 全部拒绝（C4=true），record=False 与 True 状态一致；step2 持续输入改写词后候选真实后继 accepted 关系读取 P0=31 并写材料 `[1,40]=0`（C1=true、C2=true）；oldword_control 与 baseline 行/接受全同（C5=true）。
- C3=false：C3 预注册条件对 step2（raw change 但未 applied）要求 staged 条件，runner 严格判 false；未事后改判据/重跑。整体预注册阳性=false，不能宣称完整预注册阳性；但实际固定输入上出现：单值字段先读旧中间值30→有序发布唯一终值31→下一拍输入改写后真实后继读者使用31改变生产（`[1,40]` 0），且独立竞争写仍拒。
- 交付：`u1h11_v2_result.json` SHA `93517b96...`、`u1h11_v2_events.jsonl.gz` SHA `c97d2415...`、`test_u1h11.py`、数学说明。边界：仅固定1×4×3工程调用、G1 idx44；无自然/Stage/M9/H2/D04；冻结基座/旧证据/未跟踪目录未动。待D/A裁决。
