# M2-B：独立公共输出消费、空白槽新单位形成与同机继承的 M2-IFM 基础判据

- 日期：2026-12-31
- 角色：B（结构数学/判据）；候选合同/实现在 [M2_CANDIDATE_CONTRACT.md](../artifacts/M2_STRUCTURAL_CONSTRUCTION/M2_CANDIDATE_CONTRACT.md)，能力报告在 [M2_NEW_MACHINE_STRUCTURAL_CAPABILITY_REPORT.md](../science/Q-GAP13-5_UH2_CONTINUOUS/M2_NEW_MACHINE_STRUCTURAL_CAPABILITY_REPORT.md)
- 输入提交：`62208761cb4668af43d4bfff36231bc89b0a2cdf`
- 性质：候选基础组合律与零原生固定夹具证据；非自然/Stage9/10/准入

## 1. 从 D M1 反证到 M2 结构原则

D M1 独立审计得出三项必须改变的结构事实：
- M1 反馈读取的是局部信号副本并与同拍 host proposal 比较，公共输出错误仍702/702 ack、局部信号错误702/702阻断；不是实际公共功能产出消费。
- M1 两阶段 P/F 在1458固定上下文可被单次原子赋值复现完整checkpoint，两关系不可归约未证；规范下 P/F 块预先完整、资格集合不能内生增长、无预置B则0/4事件。
- M1 工程缺陷（record/接口/checkpoint/宽字符/H/成本）与 legacy 旁路不能当同机继承。

M2 因此改变最小组合律的**形成与消费不变量**，不是给M1加测试/集成：
1. **公共材料输出由独立材料扫描消费**：输出写为公共材料OUT格；新单位形成与反馈消费都由扫描**材料状态内容**（OUT值与材料单位块）导出，不读取本拍 producer 列表、不使用内部信号副本；改变公共OUT值即改变形成的新单位内容/阻断反馈；私有回执不存在。
2. **无预置第二生产单位**：初态仅源机制A完整，替代槽base8全HOLE；无预置B生产函数/输出；A的公共OUT作为普通材料被形成关系消费，将空白槽转成完整新复合单位B；资格集合由1→2增长。改变/阻断公共输出、阻断形成均阻断新单位形成；新单位具备自身生产/反馈贡献并可替代源功能。
3. **同候选模式继承旧 U1-R**：M2World.step 在 active 模式先执行未修改冻结 `u1r.step/advance_state`（开放宽字符 tape、AGE/GATE/TTL/生命周期、旧关系/资源/历史），再执行 M2 材料层；legacy-only flag 下同一候选类返回精确旧后继，320/320 archived tick内部digest复现；宽字符输入改变active模式credit/材料/事件。legacy 不是旁路，但 active 与旧任意材料交互仍OPEN。

## 2. M2-IFM 定义（固定合法原型）

- 材料域/状态：冻结 `u1r.state.World/HistoryWorld` 三态+HOLE完整状态；M2结构参数固定 `PAIR_BASES=(0,8)`, `OUT=(80,81,82)` 写入候选ID/法则/checkpoint；production `step()`不接受结构参数。
- 单位：8格不相交复合单位，P块 `(p0,p1,p2,p3)` token/函数参数，F块 `(f0,f1,f2,f3)` ack/反馈状态；函数映射 `Y(w)=((p1+1)%3,(p2+2)%3,(p3+1)%3)`，逆编码 `p1=(Y0-1),p2=(Y1-2),p3=(Y2-1) mod3`。
- transition active（在legacy后像材料上）：
  0. 清空公共OUT为HOLE（消费旧公共输出）。
  1. 生产：完整P/F且p0=1,f0=1的单位提议Y；冲突Y失败关闭；写OUT=Y、p0=0；成本4/P。无独立proposal side channel返回给F。
  2. 形成：对空白槽（8格全HOLE）读取**当前公共OUT实际材料三元组Y**；若Y∈{0,1,2}³，把空白槽写成完整P(y)与F(1,0,0,0)新单位；成本4；不遍历producer列表；无私有信号。
  3. 反馈：对完整单位p0=0,f0=1，读取**当前公共OUT实际材料**，若等于该单位函数映射Y，则写p0=1、f1=(f1+1)%3；成本2；mismatch不写。
- 特征不变量：
  * 初始只有A完整、B全HOLE；形成阶段可将空白B转成完整资格单位，资格集合在规范闭包可增长；无预置B也出现P_B/F_B与独立生产/反馈事件。
  * 公共OUT为唯一生产输出通道，形成/反馈均直接读取其材料值；无内部信号副本字段。
  * 公共输出在每步开始被消费清空，并由accepted P重新写入当前值；输出/反馈状态更新随步变化。
  * `record`仅控制事件列表，不改变状态/成本/拒绝异常；credit不足两模式一致；checkpoint绑定候选ID/法则/结构/flag；真单键X-only保留H与credit。

## 3. 可证伪预测（M2原型实测见报告）

1. 初始B全HOLE；步1 events含 `M2_PRODUCE(A)`、`M2_FORM(base8, reads OUT)`、`M2_FEEDBACK(A)`；B新身份完整且后续每拍有自身P/F事件；完整映射 `{80:1,81:2,82:1}`每拍由accepted P重写。
2. 公共输出27种三元覆盖：27/27形成对应不同P词编码的新单位（27 distinct P words）；A反馈仅在覆盖等于A函数映射时发生；OUT孔(3,3,3)不形成。反馈阶段27种覆盖（B忽略源A）：仅基线映射恢复token；其余不恢复。
3. 形成后抑制原来源位置`{0,4}`全词：A身份不出现；B单位每拍P/F维持完整映射，边界材料/F状态随步变化；从开始抑制A：无OUT/无形成/无B/无生产（形成需源公共输出启动，诚实阴性）。
4. 阻断形成：B保持全HOLE；随后抑制A无替代，OUT清空/无生产。阻断反馈：下一步清空OUT后无生产/regen；单键恢复B token `p0=1`（A suppressed）恢复公共OUT/完整映射与反馈，且单键恢复保持H零字段变化。
5. 同候选继承：M2World(composition_enabled=False).step 320/320 archived U1-R内层状态digest精确匹配旧归档；active fixture宽字符tape全0 vs全0x10ffff改变credit/rows/material/events。
6. 旧M1回执/单次赋值问题：M2无内部副本；公共输出错误直接阻断形成/反馈（不是仅改回执）；观察/记录、信用拒绝、checkpoint身份、结构参数、真单键H修正通过。

## 4. 边界与停止

- 形成空白槽位置/base固定为候选结构参数（原型两单位）；不是通用分配器或无限形成场；后续需参数化/更大结构证明不等同预装目标。
- 源输出启动依赖：从开始完全抑制源不形成B；本原型证明“无预置第二单位下由源公共输出形成新单位并维持/替代”，不证明无源或空态自发机制起源。
- 固定合法夹具/abstract成本/局部事件；不是自然/全状态/一般不可能定理；active模式与旧U1-R任意材料/物理耦合仍OPEN；D04/来源/Stage9/10未闭合。
- 若独立D/A表明形成仍预置结构/目标、公共输出不真正因果、同机继承不足或归约单次赋值，应记录NEGATIVE关闭候选，不扩参数/加测试追阳性。
