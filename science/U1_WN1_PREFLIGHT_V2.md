# WN1 §56 — D 独立新版开工准入（2026-12-09）

**BLOCKED（不签发 READY_TO_RUN，不生成许可 JSON）。** 受审精确预注册提交 2f473962303de17374bde0eed8737b01a0b0043b。A授权0323c0639413d95fa21b2770dd6e8e2a46b44846；HANDOFF e16b22ed0310562ff80d2c61cdfd3a1f1f0f91a1，AGENTS bf98780c8e313c0a66b4490291313f750ab0421a，CURRENT 07ef521643ed3e83a4f8932ae1307a457d6553f1，CHARTER b3d00692d4032fb4800a60185a700543bade8a52，README 91255d1f7f8a846d7e3a26d82f29f816fed52f72，已实际读；PR#1 open/draft/未合并且HEAD一致。按§56停止本自然run、返回A，不自动第三版。继承原D BLOCKED b90bbeb6ddddf4c8a60219356bd61681d3b8b2e8。

## 1. 通过与边界
A→受审2提交，9个新增wn1_v2文件、CHARTER继承性迭代段新增3行；无冻结物理、原WN1输入/证据修改。独立重算8/8新版SHA256SUMS及原tape SHA一致（JS SHA256 abc标准向量自检），五项PREREG绑定与实算一致。原输入blob2896d478edc7395e0fbf938fa9ebd9c69a1228fd，SHA256 5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804，继承上轮60000标量、64/63有效类实证。AUTHZ_ID/绝对run_dir/物理/预算声明不变，无第二次计算授权。
[runner](../artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/run_wn1.py) blob4e95749c3810ea899b9936f9395b940723d2e8a8 SHA256 ec6fbe1da3e87fb71ea763c080268ea5cb670b81fcff22883a4c4be24da8e1dd；[PREREG](../artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/PREREG.json) blob018619cb458d4a76ef3534f710a63e40a5f6a58f SHA256 a85e3605531b7f8599c0552e26e4d5dad56c4d4063b0f1b71cb067614ef9457e；[PROTOCOL](../artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/PROTOCOL.md) f4310f30ca562923eaa52cd0b030327daa1bed4a；[RESULT](../artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/RESULT.md) c5107d973f624c5565eb98eaefd4e5497d512b76；[tests](../artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2/test_wn1_v2.py) dce9a2e695b7d7cb03e62cc3175ce139f5584954；38 OK为作者封存日志，不是D完整复跑。
实际读取既有接口state_runtime 36a7dcd6e0a5618c670b96ac9298018f6b897840、checkpoint 4ead81660f2de56a5f2c2d68100890d3a12e2349、incremental_checkpoint a4686359a5b2b56fb8236220cb8e616de5818e45、streaming 1528aad07334b6a305fb0c9ece922a3613ad468a、transitions 559575ce16485e3ec46d6b8444bbd571ceece9d9。v2实际接入typed关系、节点CSV、原生流、出生完整checkpoint与区间checkpoint；较v1实质改进，保留。非干扰、真实阶段前像/实际来源及恢复未实测。零机器计算声明与所审纯测试路径相符，不作全运行日志认证。
独立源码镜像批次：清单blob51c4babf961e63740c0f8ed49944abbb502512d6，实算SHA256 4c1cdab79e213d7331be7784c9a98a5106ba4f49d90767918524dcb4aa4e5de3，119唯一条目。以下8项独立重算原UTF8字节与清单一致（相对bases/U1/G14J，未用作者报告代替）：
|路径|SHA256|
|---|---|
|source/asm_core/bootstrap.py|cd23b72941c149f921fc1fd1b0d8d194b0e88888fae7e241b23d5fd649ab1229|
|source/asm_core/_bootstrap/input_domain.py|a57497effbbae703321bb62bb9e01410bbdecf80876b8f6317ed5953f846f884|
|source/asm_core/_bootstrap/law.py|8b57102f614061c21d0faab487c8e8cba0a10d9aa1778e62aaf4dd1daff13a27|
|source/asm_core/_bootstrap/pool.py|a1a6ae870d3cb1ea9a25780c476e4b7c44230e6b19bdfc03e070f3856110fffc|
|source/asm_core/_bootstrap/dataflow_leases.py|f9845b55be9b23f9529e4cc7a61364cceb00b0401ecb8e76534a0b3ef2db5892|
|source/asm_core/_bootstrap/validated_copy_leases.py|ff93c4c2e26f774ddcd21b867fa3d50a4324e1721d2c79358da8216b27f908e3|
|source/asm_core/_bootstrap/fairpool.py|3c6b2ce0ff7c26fd0db29254a0dbdd2f646baab4eced1e559a7d965ed212c1bd|
|source/asm_core/_bootstrap/distributed_gate.py|5941efee825976a1e05b5c156fc13a18774048ccccb9ff12618158e7de6c6a17|

本地 /workspace/chatgpt_asm 与 /root/chatgpt_asm 不存在，git ls-remote DNS解析失败；119全字节认证仍OPEN（本次8/119，余111未核；未因已经出现确定阻断而继续重复取齐）。未完整复跑38例/完整15类MRO；无需用户重新上传已有镜像。本次执行的是从受审源码逐行转录的窄片段纯Python反例，不是完整runner原字节本地执行。零引擎导入、零step/fetch/恢复/输入或前像搜索。

## 2. 确定性启动反证（FAIL，已纯Python实测）
实际runner第1216行起 real_main：验gate→marker.begin（第1243行附近）→身份核→构造RunDriver→driver.execute；RunDriver.__init__再次以相同run_dir/authz_id构造marker，第781行_open首个检查if self.marker.exists(): raise AlreadyStarted；execute第1175行首先调用_open，且在try之外。两处指向同一个绝对路径。因此即便所有授权及身份通过，真实入口会先创建标记，再由自身拒绝首次启动，零step且留下已消耗的一次性标记；不能删除重试。独立在临时目录转录原marker.begin/exists及_open前置分支，实测第一次按real_main顺序创建标记后DriverPrefix._open抛AlreadyStarted，marker仍在；driver-only空目录控制成功。无真实pool/机器调用。38测试直接构造RunDriver或独立验证gate，不覆盖real_main→driver组合；故不矛盾。不是要求更强通用沙箱，而是实际入口无法完成一次自然计算。不得签发许可验证此问题。

## 3. 实质科学取证缺口（独立源码检查与纯片段反例）
- **关系增删不是无损（FAIL）**：state_runtime每个program_lease地址独立一行；runner _write_relations第998行用包含value_json的五元键区分地址，但remove行写value_json=None。纯Python转录同一键与投影，初始lease{52,53}，分别删除52/53得到完全相同remove行，无法从逐拍关系CSV确定哪个地址失活。区间1000拍checkpoint不能还原区间内不同历史（若再次汇合更无法区分）。v1恒null已修，逐拍无损关系仍FAIL。与原科学问题直接相关；不推断自然一定发生某一删除。
- **原生连续性和槽判定（FAIL）**：_guard仅检查events长度不缩及事件后缀，未比较实际已封存前缀；_write_native对其他list只按旧len取range(prev,len)，收缩或等长前缀替换均静默无记录，实测转录循环两种均不能检测；_guard_unique仅检查各流内带uid的字典，trace与flow跨流同槽仍可能通过，缺uid或错tick不拒，copy_checks实际writer/recipient结构非该键。未认证原生reuse与唯一实际槽的完整关系。未见逐槽actual source地址/成功失败的条件派生输出；原生边界数据可供后续推导，但不能视为已取得必需直接证据。
- **出生/检查点部分修复（CONDITIONAL），异常封存仍FAIL**：_write_birth_checkpoint确实新增每含BIRTH拍完整checkpoint，绑定该拍birth_uids；初/终与增量写入亦有真实调用。inc.record仅每1000拍调用，不逐拍封存完整未来有效状态，_boundary仍仅节点/cursor。step中断时_on_exception未捕获实际新增原生list后缀或dict/set变化、scalar等完整部分副作用，仅nodes与关系行；成功拍证据写入部分异常仅捕EvidenceBreakage，I/O等非该异常直接到外层_finalize_failure，不产同等PARTIAL或首次原因日志；_open与_finalize_normal均在try之外。正常STOP在终态封存前写CAP等，封存失败未统一处理。_close_writers吞异常；_write_index跳过缺文件，未登记全部实际step_ledger/STOP/EXCEPTION/runtime_identity等必要文件（produced只有部分路径）；按字节上限只在收尾核完整checkpoint/段（无法保证运行期间不超限）。_write_relations无损反例亦破坏“最后合法边界”在区间内的完整重建。保留实际出生checkpoint新增价值，拒绝声称整体闭合。
- **固定依赖绑定仍未达到授权（FAIL）**：FIXED_PATHS仅六项，未含G14J_mirror.sha256与实际直接接口及其依赖；mirror_identity检查119行哈希而不校验清单自身固定hash/路径唯一合法性；gate仅核audited_commit祖先、HEAD blob和自报raw，未核audited_commit中的blob本身、许可文件已提交且不可改。D报告md路径是A指定，runner另要求JSON许可；本次仅提交md BLOCKED，不生成任何READY许可。真实启动身份依然OPEN。此项不指称已有篡改；是§56明定的绑定义务未完成。
 
## 4. 最小可复现的反证
以下纯片段（原受审源码行定义为权威；D实际转录验证）：
```python
# startup: use original OneTimeStartMarker and driver opening prefix, temp path only
with tempfile.TemporaryDirectory() as d:
    a="WN1-NATURAL-ORG-2026-12"
    OneTimeStartMarker(d,a).begin({"authz_id":a})
    # driver constructs same marker, original _open first guard:
    assert OneTimeStartMarker(d,a).exists()
    # raises AlreadyStarted before ledger open or step
# relation: keys include address, remove projection discards it
def remove_row(a):
    return ("program_lease",0,1,"address","remove",None)
assert remove_row(52)==remove_row(53)
```
实测输出：first invocation after real_main marker: AlreadyStarted；marker retained True；driver-only control succeeds；remove53==remove52；prefix replacement detected False、non-event ledger shrink detected False。未执行真实入口或完整38例。当前整体BLOCKED不因111项尚未核而改变；独立实质反证已经充分。

## 5. 返回A
**本次不签READY_TO_RUN，WN1原60,000次自然额度仍未启用，原/新版都禁止运行。** v2已修复部分v1问题，应继承而非抹杀已有能力。按§56明确停止条件，不自动第三版，不继续通用门禁修补；请A基于实际科学价值暂停此run，评估已有证据或最小手工可信计算流程。D不审批新的实验/预算/物理变化。科学8阶局部阳性、9a有限证据保持、9b未通过、10未证，工程组织生成未验收。软件入口反例不是冻结U1物理的科学反证。未修改任何预注册文件/冻结基座/旧证据/CURRENT/HANDOFF，未合并PR。D审计提交后回读。
