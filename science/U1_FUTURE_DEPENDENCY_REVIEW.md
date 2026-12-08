# U1整体未来有效依赖结构图：源码复核补充

- 角色：C（机器与实验研究）
- 输入HEAD：`2304779ba4ed184770d9ef9db2a2de7f1edbb3b2`
- 分支：`engineering/e1-e2-u1-matrix-contract`
- 冻结执行对象：G14-J `BootstrapPool`，source pin `510d1520f`
- 基础报告：[U1_FUTURE_DEPENDENCY_MAP.md](U1_FUTURE_DEPENDENCY_MAP.md)，输入提交 `249e58d79e217f556573dfbf11811fa1e5beeb45`
- 本补充仅做静态源码复核；未运行机器、未重放历史、未执行反事实、未修改冻结源码。

## 1. 复核结论

既有整体依赖图的四层结构、默认执行顺序、门写/ISA关系、状态律入口、关系保护生命周期和C1–C4充分条件模板，与本次重新读取的冻结源码基本一致。但复核发现两处必须修正的具体解释，以及一项重要的出生后依赖边：

1. **persistent ALLOC仍会经过TraceCombined.observe并追加trace行。** 既有图将CombinedPool拦截的persistent ALLOC描述为“不形成同样的trace记录”，这不符合当前MRO的实际调用顺序。它不进入Pool的真实ALLOC分支、不产生新的ALLOC事件，但TraceCombined外层观察生成器仍会在yield返回后追加一条op=0 trace。该行没有明确的`reused`字段，不能单独区分真实分配与持久复用。
2. **满填/出生使同一配对的active_key保护失活，不会关闭父代对已出生子代的WRITE(child)通道。** Pool的WRITE(child)只检查ptr、reg及u.child是否仍在nodes中，没有要求目标child仍为pending。故只要父节点仍可执行且子节点仍存在，父代可在SEAL/BIRTH后继续写子代92格内存，包括内容带和程序带。默认UID升序调度下，父UID小于其后代UID；如果父代本拍先执行成功WRITE(child)，子代仍在本拍待执行队列中，则子代随后可在同拍ISA阶段读取/执行被改写的内容或程序。这是源码允许的结构通道，不是本轮发现的自然历史见证。
3. **Node.gen是谱系/账本元数据，不是当前冻结执行路径的控制条件。** 它被用于生成后代gen值和写入事件/来源/删除记录，但本路径的ISA、门写、取指、关系准入和调度分支没有按gen选择行为。Node.parent不同：CombinedPool的persistent复用守卫会检查child.parent==uid，因此parent字段在该路径有一个明确的未来控制消费者。

这三点会影响未来有效依赖闭包：不能把“保护失活”误读为“父子间无后续影响”，也不能把观察账本是否记录某指令与该指令是否实际执行混为一谈。

## 2. 逐项源码证据

### 2.1 persistent ALLOC的trace观察路径

冻结源码调用关系：

```text
ValidatedCopyLeases._instr_loop
  -> TraceCombined._instr_loop
     -> CombinedPool._instr_loop
        -> persistent pending-child ALLOC命中：推进PC、reused、active_steps、allocation_attempts
        -> 否则继续下层Pool._instr_loop
     <- TraceCombined.observe恢复执行
        -> 对本次yield追加trace行
```

证据：

- `verify_transfer.py`，blob `3ec7dd8a3b1e8a1a2c1a232169d377eedf9a756a`：第9–10行由TraceCombined将`observe(t,order)`传入super；第11–28行的生成器在yield返回后无条件执行`self.trace.append(...)`（对进入观察器且执行前有效的节点）。
- `combined_trial.py`，blob `abf93054bef8e3d31334ab155f234b06cf3cca4b`：第7行声明CombinedPool继承MutationRevivalPool/DistributedGatePool；第10–18行命中persistent分支时只推进PC并更新reused、active_steps、allocation_attempts，不调用下层Pool ALLOC。
- 因而应区分三个事实：trace有观察行；persistent分支没有新节点分配/ALLOC事件；trace行本身没有明确记录该次是reuse。

修正原报告第11节“trace”项相关表述：LocalFlow直接处理的NEXT/branch/jump确实绕过TraceCombined；但Combined persistent ALLOC并未绕过TraceCombined外层观察生成器。

### 2.2 出生后的父代WRITE(child)通道

证据：

- `pool.py`，blob `3977419428dd35781f2e7ff950044406332961ae`：第161–181行处理WRITE；arg=0时仅检查`u.child in self.nodes`，随后`target=self.nodes[u.child]`并执行`target.mem[u.ptr]=value`。此分支没有`target.live`或`target.parent`条件。
- 同文件第214–231行：SEAL只在子节点存在且92格均非None时把`ch.live=True`、重设born并追加BIRTH；不会清除父节点的`child`指针。
- `validated_copy_leases.py`，blob `af88627b210b18614f7db3022916ddf3ad8ecd57`：active_key要求child存在且`not child.live`；故出生后保护键失效。
- `cyclic_construction.py`，blob `360cb6d367a1fd0acdb299e8a72c2146eb99d62a`：release_on_full只使active_key在满填时返回None；没有清除父节点child指针或禁止后续WRITE(child)。

由此得到精确区分：

| 机制 | 满填/出生后的状态 |
|---|---|
| 同一父子配对的validated/leases直接门写保护 | active_key失效，不再经该配对直接拒绝门写 |
| 父节点的child指针 | SEAL不清除，仍指向该UID |
| 父代WRITE(child) | 只要child仍在nodes且父代能执行，源码仍允许 |
| 子代自身状态律/ISA | 子代live后参与后续状态律；仍在调度队列时可执行 |
| 子代被TTL删除或父代被HALT回收 | 该具体写通道因节点不存在/父代删除而中断；其他关系记录未必清理 |

默认scheduler=uid，ALLOC使用单调nextid，因此在常规未删除谱系中父UID小于子UID。FairPool在tick开始时生成有序节点列表；父节点执行后，子节点仍可在同一列表后段执行。故“父代写子代→子代同拍执行”在调度与指令条件满足时是源码允许的顺序。没有在本轮运行或从历史账本确认这一事件实际发生，不能标成自然FACT。

**科学意义：** L3/C4证明的是固定UID配对的直接保护失活，不是父代对子代的全部未来因果作用失活。出生后跨代影响至少还有一条显式WRITE(child)结构路径，必须纳入后续闭包分析；不能由leases释放推断旧角色功能消失。

### 2.3 Node.gen与Node.parent的控制地位

证据：

- `node.py`，blob `dc48733cd3f333e8dd87a54b44c25225265cb0a3`：Node定义uid、parent、gen、mem、born、live、pc、ptr、reg、child、halt、fault。
- `combined_trial.py`第13–15行：persistent分支检查`child.parent==uid`，parent具有明确控制消费者。
- `pool.py`：ALLOC用`u.gen+1`给新Node赋gen；BIRTH、provenance等记录携带gen；FairPool TTL删除记录gen。当前已审冻结执行路径未见`gen`参与ISA解码、状态律、门目标、关系准入或调度分支。
- `parent_map`在实际ALLOC路径用于派生后代祖先/深度元数据；其读取不决定ALLOC是否成功或后续指令。

故当前精确分类：
- `parent`：有控制性消费者（persistent复用守卫），同时承担谱系描述。
- `gen`：用于派生谱系标签与日志，不是本profile当前规则转移的控制状态。
- `parent_map`：当前路径上的派生谱系元数据；不等于物理生产守卫。

若实验子类把gen或parent_map引入新规则，必须按该子类的真实MRO另行审查，不能推广本结论。

## 3. 修正后的局部依赖关系

```text
父Node.child ───────────────┐
                            ├─ WRITE(child) ──> 子Node.mem[0:92]
父Node.pc/ptr/reg ──────────┘                      │
                                                   ├─ 子Node.live时状态律(0:48)
                                                   └─ 子Node后续ISA取指(48:92)
                                                       └─ 同拍可发生：父UID先执行，子UID后执行

validated + pending child + leases
    └─ active_key ──> 只约束门写命中已租用程序格
          └─ 满填/出生后失活；不删除child指针，不禁用WRITE(child)

TraceCombined.observe
    └─ yield到CombinedPool
          ├─ persistent reuse：无新ALLOC事件，但仍追加trace行
          └─ normal ALLOC：进入Pool分配分支并追加ALLOC事件
```

此图补充而不替代基础报告的整体转移图。

## 4. 未来状态分类的精确修订

|字段/记录|当前G14-J冻结路径分类|依据/限制|
|---|---|---|
|Node.mem[0:92]|未来有效状态|状态律、门写、取指、读写、SEAL；子代出生后仍可被父WRITE(child)修改|
|Node.pc/ptr/reg/child/live/halt/fault/born|未来有效状态|控制、数据端口、关系/资源生命周期|
|Node.parent|未来有效状态（局部）|persistent reuse检查child.parent==uid|
|Node.gen|谱系/账本元数据|无当前转移分支消费者；用于后代标签与记录|
|parent_map|谱系派生元数据|ALLOC时读写，不决定后续物理规则|
|reg_source|未来有效关系来源状态|后续成功程序WRITE的copy_check判定|
|copy_checks + checked|新增未消费后缀/游标未来有效；已消费前缀主要是历史证据|ValidatedCopyLeases只消费checked之后条目|
|validated/leases|未来有效但受active_key守卫约束|满填/出生后同一配对保护失活；记录可残留|
|trace|观察历史记录|当前冻结执行路径不读取；但其行覆盖TraceCombined观察到的指令，包括persistent ALLOC|
|events|事件历史|FairPool覆盖Pool._step，当前Bootstrap路径不执行Pool._step末尾的事件回填循环|
|generic_writes|记录内容为审计；长度传入可覆写_veto_gate|当前G14-J默认_veto_gate恒False；实验Probe覆盖时需另审|
|alloc_band/full_seen/full_snapshots|观察辅助状态|不决定ALLOC、WRITE、SEAL或调度|

## 5. 本轮证据边界与下一步

### FACT（静态源码可直接确认）
- 当前冻结G14-J的persistent ALLOC仍经过TraceCombined观察器；观察行不标明reuse语义。
- Pool WRITE(child)不检查child.live；SEAL不清除父节点child指针。
- release_on_full只使active_key失效，不关闭父代WRITE(child)。
- Node.parent被persistent reuse守卫读取；Node.gen在当前路径不作为控制条件。
- 默认UID调度和单调nextid使常规父UID小于其子UID，源码顺序允许父代本拍先写、子代随后执行。

### NOT ESTABLISHED
- 没有本轮新机器运行或历史账本证据证明自然轨迹中确实发生了出生后的父代WRITE(child)。
- 没有证明每个父节点在子代出生后都仍存活、可执行或有有效程序路径。
- 没有证明父代对子代的写入是某个既有UID43→UID44出生或功能的实际原因。
- 没有穷尽96个源码文件中所有实验子类、动态猴补丁、外部调用者或任意运行时对象变更；本结论限冻结BootstrapPool的已审MRO。
- 没有全状态可达性闭包或全局不可达定理。

### C建议
将出生后父代WRITE(child)作为整体依赖图中的明确边，优先检查既有历史账本是否有对应真实成功写入；若没有，则只登记为源码允许的潜在通道，不新建观察、不重放、不扩窗。下一步如需数学化，应先定义完整状态投影必须保留的节点身份、父child指针、live、PC/ptr/reg、mem、输入/tick、调度、TTL、关系游标和所有可执行写通道；不能只保留validated/leases或92格矩阵。

本补充交付A裁决；C不更新CURRENT/HANDOFF，不调度B/D，不修改冻结基座。
