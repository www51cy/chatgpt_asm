# M1-C 候选合同：M1-FFFM 原型与 U1-R 继承边界

- 日期：2026-12-31
- 角色：Codex/C（独立版本化候选原型、契约与测试；B 数学见 [M1_MINIMAL_COMPOSITION_REVERSE_DESIGN.md](../../mathematics/M1_MINIMAL_COMPOSITION_REVERSE_DESIGN.md)）
- 输入提交：`a0bb2031972e75a53c4575215e41f4e129b8a5b2`
- 状态：M1 第一版固定夹具原型；待独立 D 审计与 A 裁决；非自然运行/准入

## 1. 候选身份与继承

- 候选 ID：`M1-FFFM-v1`（Feedback-Function Composite Units / Functional Feedback Material Units）
- 源码：`artifacts/M1_MACHINE_SYNTHESIS/m1_candidate.py`
- 评估程序：`artifacts/M1_MACHINE_SYNTHESIS/evaluate_m1_candidate.py`
- 测试：`artifacts/M1_MACHINE_SYNTHESIS/test_m1_candidate.py`
- **继承 U1-R 的部分**：直接使用冻结 `bases/U1-R/src/u1r/state.py` 的 `World/HistoryWorld` 合法域与 checkpoint 序列化；状态仍为完整三槽/92材料/控制字段/epoch/tape/cursor/credit；候选不复制旧机器、不修改冻结基座、旧 `u1r.step` 与 `verify_single_engine.py` 原样保留并通过回归（见能力报告）。
- **新增独立版本层**：候选转移 `FFFMachine.step` 用新的有序复合单位法替代旧长程关系合成（旧 `u1r.step` 作为 legacy 路径保留），固定零原生夹具中的材料、token、反馈、输出、事件与成本；观察器 read-only；检查点使用冻结类。
- **尚未继承/集成完整项（明确 OPEN）**：候选模式目前只作用于分配态 unit1 材料上的复合单位；旧 U1-R 的物理输入/AGE/GATE/宽字符/关系derive/资源微动作/旧320回归未在候选模式中重实现（legacy 路径独立验证）。因此本版是 composition-layer prototype candidate，不宣称已替代整机全部物理或已集成旧全部能力；后续必须补全集成或明确版本边界。

## 2. 候选定律（固定原型参数）

- 材料域：三态 `{0,1,2}` + HOLE `3`；不相交复合单位基址 `PAIR_BASES=(0,8,16,24,32,40)`，每单位8格：P块 `b..b+3`，F块 `b+4..b+7`；输出通道格 `OUT=(80,81,82)`；其他材料为孔（默认fixture）。
- 一个复合单位：
  - P 块 `(p0,p1,p2,p3)`，`p0=1`为生产token就绪；F 块 `(f0,f1,f2,f3)`，`f0=1`为反馈接口就绪；两块须完整非孔。
  - 输出映射：`Y=((p1+1)%3,(p2+2)%3,(p3+1)%3)`；阶段P写 `OUT=Y`、`p0:1→0`、`f1..f3=Y`；不一致活跃P输出映射冲突→全部P失败关闭（`M1_OUTPUT_CONFLICT_REJECT`）。
  - 阶段F顺序读取阶段P实际写入后的材料；仅当 `P=(0,p1,p2,p3)` 且 `F=(1,Y0,Y1,Y2)`，写反馈token `p0:0→1` 并记录消费实际输出信号；若某单位被 `block_feedback` 阻断，阶段F不写，P token留0。
  - 显式成本：producer 4、feedback 2；credit不足 fail-closed `M1_CREDIT_REJECT`；每步 tick+1、cursor+1，历史H为前一拍材料行状态（合法HistoryWorld）；原生转移0。
- 反事实接口：`suppress_positions` 抑制单位块位置全部可能词（位置级）；`block_feedback` 阻断指定单位反馈；`with_material_cell` 单键恢复材料；观测器只读。
- 无外部侧表/隐藏选择器/预装语义输出；函数由当前材料块内容决定；无研究者目标查表；输出固定三通道是候选接口设计，不是夹具答案。

## 3. 夹具与负控

- 固定合法夹具：由冻结 `u1r.state` 构造的合法 `HistoryWorld`（unit0 active S=2全部合法、unit1 S=1带候选材料、unit2 free；epoch=1；tape长度64；初始credit=GRANT），不依赖外部归档。
- 默认双复合单位 A(base0)、B(base8)，word `(1,0,0,0)`；输出初值0；阶段P/F后输出映射 `{80:1,81:2,82:1}`，每拍由 accepted P 重写。
- 负控：无就绪token（p0=0）、两活跃P不同Y冲突、全部单位位置抑制、反馈阻断与单键恢复、观察器非干扰、checkpoint往返、U1-R legacy单引擎回归。

## 4. 验收命令与结果入口

```
python3 -I artifacts/M1_MACHINE_SYNTHESIS/test_m1_candidate.py
python3 artifacts/M1_MACHINE_SYNTHESIS/evaluate_m1_candidate.py --out artifacts/M1_MACHINE_SYNTHESIS/m1_capability_result.json
```

结果：`artifacts/M1_MACHINE_SYNTHESIS/m1_capability_result.json`；解释与限制见 [M1_NEW_MACHINE_CAPABILITY_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M1_NEW_MACHINE_CAPABILITY_REPORT.md)。初始替代单位B存在是固定原型的关键限制；本版不声称机制自发形成、自然演化或Stage9/10。
