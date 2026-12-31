# M6 数学约束：普通材料内生入口、统一主体版本语义与内部递归规则形成

- 日期：2026-12-31
- 角色：B 数学整理（输入 D M5 反证、M6 候选合同）
- 输入提交：`53f6aa31918ff082554783fbc70b42d1c4128bdf`
- 类型边界：固定 M6 候选律的有限数学判据 + 有限实测；非一般开放演化/自然物理定理，不授权自然运行。

## 1. 内生入口与可达性（对 M6 固定律）

定义完整状态 `S=(W,prov)`，`prov[c]=(tick,seq,kind,writers,value)`。初态 `prov` 全部 `(0,0,INIT,(0,-1,...),m0[c])`，无研究专用种子标签。冻结旧转移 `L(S)` 产生实际 accepted 写集合 `W_acc`；候选在旧提交后更新每个被旧写/状态变化格的版本：若旧 accepted 写将材料值从 HOLE 填为三态 `val∈{0,1,2}`，则该格版本 kind=`OLD_ACCEPTED_FILL`；同值旧写不改变材料；其他写 `OLD_ACCEPTED_WRITE`；非写变化 `OLD_STATE_CHANGE`。每个写者身份编码为固定正整数写入固定长8元组。

识别谓词对位置 `b∈{0,4,...,80}`：
1. `b..b+7` 为完整 P/F 且 `F[2]=sig_a(P),F[3]=sig_b(P),F[0]=1,P[0]∈{0,1}`；
2. 核心六格 `C_b={b+1,b+2,b+3,b+4,b+6,b+7}` 无 `SINGLE_KEY` 且至少一格 kind∈{`OLD_ACCEPTED_FILL`,`M6_FORM`}。

**命题 M6-1（普通全 INIT 进入路径，PROVED/有限构造）**：存在合法普通状态 `S0`，所有 prov 为 INIT，初始识别单元集空；冻结旧步真实 accepted 写将核心一格从 HOLE 填为三态后，post-old 状态满足条件1/2，触发同一个 active transition 内生产/形成/反馈。证明：构造 `make_endogenous_fixture` 给出具体合法状态，旧 relation 实际 accepted 写 `(row1,M+58)←sig_a(P)`，旧原值 HOLE；更新后该格 kind=OLD_ACCEPTED_FILL 且签名完整；扫描在 b=52 识别。∎
**对照（FACT）**：相同普通布局若初始已完整签名但旧写为同值写（非 HOLE 填充）则 kind=OLD_ACCEPTED_WRITE，不满足条件2，trigger=false；故资格来自实际填充加工而非初始内容或专用标签。
**边界**：入口仍依赖研究者配置的普通部分 P/F 与旧 writer 工作；不是从任意全空/任意 INIT 状态自发形成。旧档案 320 前像触发0/320，为有限实测。

## 2. 统一当前快照与主体作用域

**命题 M6-2（旧核心写/生命周期不沿用前像，对候选律）**：
- 候选识别与生产条件全部在 `L(S)` 的 post-old 当前材料与更新后 prov 上计算，不保存 pre-old units；若旧 accepted 写改变核心系数使签名不成立，post-old 无该 source 单元，候选不能以旧系数生产/形成。
- 作用域条件为 post-old `row1.S=1`；若旧 SEAL 等使 row1 S→2/3 或释放，候选整步跳过，最终 inner 状态等于旧后继，材料不被候选修改。

**有限实测（FACT）**：`assign_old_writer(x1,53,1/2)` 旧真实写 accepted/最终保持，source52 post-old 不识别且无 `M6_PRODUCE` base52，只有 `M6_INVALID_SIGNATURE_REJECT`；值0同值写当前 P/签名不变且核心 fill谱系仍在，source52合法生产。旧 SEAL 控制 accepted、S=2、scope=false、trigger=false、events=[]、inner digest 精确 old、材料差[]。**边界**：旧核心同值写到已由另一核心格 fill 资格维持的单元仍识别，因当前材料/签名未变；宿主范围只覆盖row1 S1固定主体，未泛化所有行/主体模型。

## 3. 严格版本域与当前生产证书

**命题 M6-3（最小非法域拒绝，PROVED by validator）**：`M6World.__post_init__`/restore 验证：
- int 类型（非 bool/str）、`0≤tick≤state.base.tick`、`0≤seq≤MAX_SEQ=4096`、`kind∈0..7`、`0≤value≤3` 且 `value==material[c]`；
- INIT 仅 `(0,0,0,(0,-1,...),value)`；非 INIT `writers` 固定8槽、第一码正、正码升序唯一、后续 `-1` 填充、码值 `≤MAX_WRITER_CODE`；`SINGLE` 允许 tick≥0，其余加工 kind 需 `1≤tick≤state.tick` 且 `seq≥1`。
故负 tick、未来 tick、负/越界 seq、未知 kind、空/重复/溢出 writers、越界/不匹配 value 均拒绝；D M5式7类负控与额外 seq越界/写者溢出均在有限实测9/9被拒。∎

**命题 M6-4（当前生产证书，PROVED 对候选律）**：形成/反馈使用的有效产品必须来自**本转移 accepted production**：生产提案在同一 staged material/prov 提交被接受后记录 `accepted_production[base]=(writer_code,output_map,product_cells)`；有效产品条件要求三格 `prov.kind=M6_PRODUCE`、`prov.tick=tick_new`、`prov.writers=(writer_code,-1...)`、`prov.value=material=output_map`，且该 base 在本转移 accepted_production 中。反馈额外要求 `accepted_production[b].output_map` 等于当前 `eval_rule(P,R)`。故仅恢复出的旧/伪造 provenance 不能在没有本拍实际生产时恢复 token/形成。∎
**有限实测（FACT）**：伪造未来 tick provenance 恢复被拒；从合法步1状态单键使 token=0 后下一拍 source52 无本拍 `M6_PRODUCE`，反馈记 `FEEDBACK_SOURCE_INVALID`、attributed=false、token保持0。

**边界**：hash 为无密钥完整状态校验而非恶意宿主认证；strict domain 只拒绝不可能内部值，不证明外部不可伪造有效新状态。写者码固定8槽，>8 写者 fail-closed，非完整贡献集合表示；双写者同值2码有限实测保留。`MAX_SEQ` 为候选固定资源界，达到上界 fail-closed。

## 4. 状态/历史派生组织与内部递归形成

固定扫描21位置、非重叠span11、产品为后3格、空位首个不重叠全HOLE span；规则 `P=(p0,a,b,c)`，运行时 `R=(token mod3,(材料三态和+provenance历史项和) mod3,tick mod3)`；统一解码 `eval_rule(P,R)`（模3线性系数由P内容决定；D M5 729算秩分布9秩3/15秩2/3秩1在本候选保留）。
形成：当拍全部有效产品按base排序，`ysum_j=Σ(i+1)Y_i[j] mod3`、源系数和、producer writer码mix与R得新P；新单元provenance writers绑定所有有效源producer码元组。

**有限实测（FACT）**：
- 两不同合法初态（源base52/P=(1,0,0,0) vs 源base0/P=(1,1,2,0)）：最终单元 `[0,52]` vs `[0,12]`，形成位置/形成P/产品位置不同。
- 单材料扰动：base0初态空白格12置0，形成位置12→16。
- 输入/历史扰动 token0/1/2：R 3种、生产输出3种、形成P 3种。
- 三拍递归链：步1 source52→形成B@0；步2 B@0+source52生产/反馈并形成C@12；步3 B@0+C@12+source52生产/反馈并形成D@24。阻断 B@0 或 source52 改变 C 的 `P_new`；阻断 C@12 改变 D 的 `P_new`；C/D实际进入下一拍accepted生产/反馈。
**边界**：固定对齐/span/系数解码/形成公式仍是研究者固定元法则；递归是有效贡献集合/参数依赖与再形成，不是任意可学习元律/开放演化；独立D可做代数化简；不宣称一般非复制/全状态。

## 5. 成本/观察/反证边界

- 成本项显式；触发步1/2/3成本51/65/78，credit差额等于总成本；默认archive最小credit14610>单拍；非触发档案成本0；成本抽象D04未过。
- 观察非干扰/单键/H/credit/checkpoint实测；单键只改1材料格+1 prov条目 kind SINGLE；核心资格排除 SINGLE。
- 若 D/A 证明入口仍只是预置部分规则 fixture、不满足普通材料内生、旧新统一事务形式/写者资源界/递归形成不足，按 NEGATIVE/边界记录，不扩种子/角色/通道/槽/窗口/27扫描、不自然运行、不外推一般不可能。
