# D · UH2-MCL1 R8 后继验证入口增量审计
2026-12-30 Asia/Shanghai。裁决 **ACCEPT_R8_ENTRY_ONLY**（接受 R8 零原生后继固定夹具研究入口，非候选后继验收、非 READY_TO_RUN）。
受审 main 5f1ef063354a7fe86c600dce366956e3a3f0a49f，唯一父 793c5318cc33d081a9c0600f07a32e9ed33b660d。远端差分仅6件：CURRENT、HANDOFF、A裁决、构造输入清单、A GET复算程序/结果；无物理/生产原件变更。生产原件固定430d3dad4ca6251c861843ed886789826e62d8ec。

## 1. 实际独立复核与边界
核验A三件程序/结果/清单 SHA256（与裁决完全一致）、D原报告及发布sidecar GZIP/raw哈希。R1–R7原条款逐项完全不变；既有 input_hashes 和旧 validation_protocol 全部保留；新增R8与后续协议/核验意见。R8明确 natural_run_authorized、ready_to_run、stage9/10_passed 均 false。
从既有D认证的191个冲突事件恢复原始gzip及CLOSE，逐项核验生产manifest对象、压缩/raw SHA、CLOSE段锚与tick；新建隔离目录，用精确A程序、原D sidecar、冻结源码实际运行，结果与受审提交 A JSON **逐字节一致**（SHA256 7e6004a1a06e0398aa00e21f083b290b1ba3b17a0f7c6bc43427b406610bcc4b）。此为D本地从此前已认证的同一生产commit缓存复算，不据此声称独立重取全部40001历史事件或验证A宿主具体下载行为。
独立核对D的191个选择：由冻结derive与真实GET生成offered/eligible，基线真实rows/H/accepted/cleared逐项一致，再按已选值过滤冲突候选，使用冻结组合/历史函数，核对每项新增关系ID、清除键、GET、有效读专属、rows/H差异。191/191一致，native=0。636新增接受、1133新增清除全部为实际GET，71改变对照H，1062不改变；仅确认局部固定快照已选值结果，未重新搜索候选或执行后继拍。A程序同样绑定已发布的191选择，不是重新独立推导仲裁最优性；该性质前轮D已验收。

## 2. 本轮新增精确科学结果：1062清除的重置原因
对1133新增清除的每一个材料键，按冻结 _latent_history 的 slot identity/status 守卫逐项验证：
- 71 键次（18个事件）：历史和当前行占用/epoch/status兼容，冻结对照保留旧H值，候选新增消费将H更新为当前X值。
- **1062 键次（167个事件）：全部仅因状态边界 H[S]=3（HALT）、X[S]=2（LIVE）触发冻结整行历史重置；没有free/epoch change/其他原因。**
- 冻结规则在这些状态变化的槽中不允许合并旧材料H，直接采用当前X。因此无论该键是否由候选新增清除，H_after均等于X；不是GET不存在，也不是值未变化（这些键都存在真实H/X差异）。
该结果比A的“例如槽位重置/已同值”描述更精确。R8须区别状态重置时的真实GET行为与在同一历史身份域中导致新增持久H改变的GET，不能把前者自动判为无功能，也不能把全部1133作为持久历史贡献。对新增历史消费的次级仲裁指标应按真实GET、状态边界、历史保留、后继读者和生产结果分层；不因1062不影响H就擅改选择法或宣称功能无效。per_event sidecar包含每个真实事件原因计数供B/C直接消费。

## 3. R8 验收边界及一项需要明确的接口语义
R8新增条款正确承接D：配对固定夹具须验证完整X/H/清除保留/实际GET、WRITE/成本/后继生产及失败条件；候选不拼接原档案下一拍前像、不把合成夹具当自然可达、新自然运行需另行授权。既有 R1–R7 及60格生产能力的功能对应约束保留。
**预算拒绝/回滚不能含混定义为整拍回到旧状态。** 冻结 unified_history_v2._evolve_uh2 在 raw_total>GRANT 或全请求>GRANT 时保留 pre_rel X（已完成INPUT/AGE/GATE等阶段），不提交关系写、cleared为空，按冻结 _latent_history(H,X,delta,empty) 更新H（例如状态变化时仍重置）；charged=base+fixed_history+latent（compare/composition不收费）；冻结 _successor 保留tape，tick/cursor各+1、credit=GRANT-charged。候选若声称继承此拒绝语义，须明确区分关系提交原子拒绝与整拍回滚，并测试 raw over-budget、arbitration/composition over-budget、预算边界等状态/成本/时间输入字段。若候选提出不同语义，须独立标为候选物理变化而非已证明继承；本轮不执行原生拒绝分支。来源校验与拒绝合约必须按已认证完整前像定义，不能仅校验调用者自报eligible列表。成本算术闭合仍不能冒称D04完成。
 
## 4. 裁决与下一义务
接受A收口及R8入口：下一执行者为B/C，直接进入配对后继固定夹具、可复算全成本精化或算法修订、来源与预算拒绝接口的零原生验证。不要重复191原件/270固定组合账本。后继验证明确合法实际输入、候选/冻结对照起点、有限功能对应及失败条件，绝不把科研者预装仲裁当机器自然组织。若无可测后继生产增益或破坏旧功能，则修正/淘汰，不能升级能力。无新自然运行、无READY_TO_RUN、Stage9/10未通过，旧68488预算不复用；D不修改冻结物理、原件、CURRENT/HANDOFF。
 
## 5. 可复算产物
- d_uh2_mcl1_r8_entry_verify.py SHA256 d47407b7b17a7ef7ea58fde7bce9fcbe271d49497e451554e26bda12adaf815c
- d_uh2_mcl1_r8_entry_result.json SHA256 9507e472e05a3724f3bd4ad851cb872028837ece4fbe4ffd18ad1b24b0e0b7f6
- python -B d_uh2_mcl1_r8_entry_verify.py WORKSPACE > result.json。WORKSPACE/audit_r8放四件精确受审文件（结果hashes）；audit_mcl、audit_recomp、audit_v3、audit_v2、audit_increment、audit_v20为前轮D精确缓存/冻结源码/生产manifest及对象。脚本据生产commit和D锚恢复191个事件的隔离archive，原样重放A程序并独立分类；未重启旧运行。旧提交仍保留原审计证据。
